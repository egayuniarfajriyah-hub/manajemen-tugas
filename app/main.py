"""REST API Manajemen Tugas Mahasiswa (FastAPI)."""
from datetime import date
from typing import Dict, Literal, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.models import Tugas, TugasKuliah, TugasPribadi

app = FastAPI(title="API Manajemen Tugas Mahasiswa", version="1.0.0")


# ---------- Skema request (validasi tipe data) ----------
class TugasIn(BaseModel):
    judul: str
    deskripsi: str = ""
    deadline: Optional[date] = None
    jenis: Literal["kuliah", "pribadi"] = "kuliah"
    mata_kuliah: str = ""


class TugasUpdate(BaseModel):
    judul: Optional[str] = None
    deskripsi: Optional[str] = None
    deadline: Optional[date] = None
    selesai: Optional[bool] = None
    mata_kuliah: Optional[str] = None


# ---------- Penyimpanan data (dictionary di memori) ----------
class TugasRepository:
    def __init__(self):
        self._data: Dict[int, Tugas] = {}
        self._next_id = 1

    def tambah(self, data: TugasIn) -> Tugas:
        if data.jenis == "kuliah":
            tugas = TugasKuliah(self._next_id, data.judul, data.deskripsi,
                                data.deadline, mata_kuliah=data.mata_kuliah)
        else:
            tugas = TugasPribadi(self._next_id, data.judul, data.deskripsi,
                                 data.deadline)
        self._data[self._next_id] = tugas
        self._next_id += 1
        return tugas

    def semua(self) -> list:
        return list(self._data.values())

    def ambil(self, id: int) -> Tugas:
        if id not in self._data:
            raise HTTPException(status_code=404,
                                detail=f"Tugas dengan id {id} tidak ditemukan")
        return self._data[id]

    def hapus(self, id: int):
        self.ambil(id)  # memicu 404 jika tidak ada
        del self._data[id]


repo = TugasRepository()


# ---------- Error handler global ----------
@app.exception_handler(RequestValidationError)
async def validasi_handler(request: Request, exc: RequestValidationError):
    """Ubah error validasi default (422) menjadi 400 Bad Request."""
    pesan = [f"{'.'.join(str(x) for x in e['loc'][1:])}: {e['msg']}"
             for e in exc.errors()]
    return JSONResponse(status_code=400,
                        content={"detail": "Input tidak valid", "errors": pesan})


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(Exception)
async def error_umum_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500,
                        content={"detail": "Terjadi kesalahan pada server"})


# ---------- Endpoint ----------
@app.get("/")
def root():
    return {"pesan": "API Manajemen Tugas aktif. Buka /docs untuk mencoba."}


@app.get("/tugas")
def daftar_tugas(selesai: Optional[bool] = None):
    hasil = []
    for t in repo.semua():
        if selesai is None or t.selesai == selesai:
            hasil.append(t.to_dict())
    return hasil


@app.get("/tugas/{id}")
def detail_tugas(id: int):
    return repo.ambil(id).to_dict()


@app.post("/tugas", status_code=201)
def buat_tugas(data: TugasIn):
    try:
        return repo.tambah(data).to_dict()
    except ValueError as e:  # mis. judul hanya spasi
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/tugas/{id}")
def ubah_tugas(id: int, data: TugasUpdate):
    tugas = repo.ambil(id)
    try:
        if data.judul is not None:
            tugas.judul = data.judul
        if data.deskripsi is not None:
            tugas.deskripsi = data.deskripsi
        if data.deadline is not None:
            tugas.deadline = data.deadline
        if data.selesai is not None:
            tugas.tandai_selesai(data.selesai)
        if data.mata_kuliah is not None and isinstance(tugas, TugasKuliah):
            tugas.mata_kuliah = data.mata_kuliah
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return tugas.to_dict()


@app.delete("/tugas/{id}")
def hapus_tugas(id: int):
    repo.hapus(id)
    return {"pesan": f"Tugas {id} berhasil dihapus"}


@app.get("/statistik")
def statistik():
    total, selesai, terlambat = 0, 0, 0
    per_jenis = {}
    for t in repo.semua():
        total += 1
        if t.selesai:
            selesai += 1
        elif t.level_urgensi() == "terlambat":
            terlambat += 1
        per_jenis[t.jenis()] = per_jenis.get(t.jenis(), 0) + 1
    return {"total": total, "selesai": selesai,
            "belum_selesai": total - selesai,
            "terlambat": terlambat, "per_jenis": per_jenis}
