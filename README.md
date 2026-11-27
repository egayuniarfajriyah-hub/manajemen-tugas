# API Manajemen Tugas Mahasiswa

## Identitas
- Nama  : (Ega Yuniar Fajriyah)
- NPM   : (2371020128)
- Kelas : (7E)

## Tautan
- Repositori GitHub : (https://github.com/egayuniarfajriyah-hub/manajemen-tugas)
- Video Tutorial    : (https://drive.google.com/drive/folders/1WLde5Fm5MkP3WVEX6NP7-62K0AaxJx28?usp=drive_link)

## Deskripsi
Backend REST API untuk mencatat tugas kuliah/pribadi. Dibuat dengan Python + FastAPI, data dipertukarkan dalam JSON.

## Fitur
- CRUD tugas (`/tugas`)
- Filter berdasarkan status selesai (`/tugas?selesai=false`)
- Level urgensi otomatis berdasarkan deadline
- Statistik tugas (`/statistik`)

## Konsep yang diterapkan
- **Encapsulation**: atribut private + property/setter pada `Tugas`
- **Inheritance**: `TugasKuliah` dan `TugasPribadi` mewarisi `Tugas`
- **Polymorphism**: `level_urgensi()` punya aturan berbeda per kelas
- **Struktur data**: dictionary (penyimpanan), list (daftar hasil)
- **Error handling**: 400 (input tidak valid), 404 (tidak ditemukan), 500 (error server)

## Menjalankan tanpa Docker
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Menjalankan dengan Docker
```bash
docker build -t manajemen-tugas .
docker run -p 8000:8000 manajemen-tugas
```
Buka http://localhost:8000/docs

## Endpoint
| Method | Path | Fungsi |
|---|---|---|
| GET | /tugas | Daftar tugas |
| GET | /tugas/{id} | Detail tugas (404 jika tidak ada) |
| POST | /tugas | Tambah tugas (400 jika input salah) |
| PUT | /tugas/{id} | Ubah tugas |
| DELETE | /tugas/{id} | Hapus tugas |
| GET | /statistik | Ringkasan tugas |
