"""Model OOP: Tugas (induk), TugasKuliah dan TugasPribadi (turunan)."""
from datetime import date
from typing import Optional


class Tugas:
    """Kelas induk. Atribut dibuat private (_) dan diakses lewat property
    -> ENCAPSULATION."""

    def __init__(self, id: int, judul: str, deskripsi: str = "",
                 deadline: Optional[date] = None, selesai: bool = False):
        self._id = id
        self.judul = judul          # lewat setter, jadi ikut divalidasi
        self.deskripsi = deskripsi
        self.deadline = deadline
        self._selesai = selesai

    # ----- getter / setter -----
    @property
    def id(self) -> int:
        return self._id

    @property
    def judul(self) -> str:
        return self._judul

    @judul.setter
    def judul(self, nilai: str):
        if nilai is None or not nilai.strip():
            raise ValueError("Judul tugas tidak boleh kosong")
        self._judul = nilai.strip()

    @property
    def selesai(self) -> bool:
        return self._selesai

    def tandai_selesai(self, status: bool = True):
        self._selesai = status

    # ----- logika -----
    def sisa_hari(self) -> Optional[int]:
        if self.deadline is None:
            return None
        return (self.deadline - date.today()).days

    def level_urgensi(self) -> str:
        """Akan di-override oleh kelas turunan -> POLYMORPHISM."""
        if self.selesai:
            return "selesai"
        sisa = self.sisa_hari()
        if sisa is None:
            return "normal"
        if sisa < 0:
            return "terlambat"
        return "tinggi" if sisa <= 2 else "normal"

    def jenis(self) -> str:
        return "umum"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "jenis": self.jenis(),
            "judul": self.judul,
            "deskripsi": self.deskripsi,
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "selesai": self.selesai,
            "sisa_hari": self.sisa_hari(),
            "urgensi": self.level_urgensi(),
        }


class TugasKuliah(Tugas):
    """INHERITANCE: mewarisi Tugas, menambah mata_kuliah."""

    def __init__(self, id, judul, deskripsi="", deadline=None,
                 selesai=False, mata_kuliah: str = ""):
        super().__init__(id, judul, deskripsi, deadline, selesai)
        self.mata_kuliah = mata_kuliah

    def jenis(self) -> str:
        return "kuliah"

    def level_urgensi(self) -> str:
        # Tugas kuliah dianggap mendesak jika <= 3 hari
        if self.selesai:
            return "selesai"
        sisa = self.sisa_hari()
        if sisa is None:
            return "normal"
        if sisa < 0:
            return "terlambat"
        if sisa <= 3:
            return "tinggi"
        return "sedang" if sisa <= 7 else "normal"

    def to_dict(self) -> dict:
        data = super().to_dict()
        data["mata_kuliah"] = self.mata_kuliah
        return data


class TugasPribadi(Tugas):
    """Turunan lain dengan aturan urgensi berbeda."""

    def jenis(self) -> str:
        return "pribadi"

    def level_urgensi(self) -> str:
        if self.selesai:
            return "selesai"
        sisa = self.sisa_hari()
        if sisa is None:
            return "normal"
        if sisa < 0:
            return "terlambat"
        return "tinggi" if sisa <= 1 else "normal"
