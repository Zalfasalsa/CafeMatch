CafeMatch Pontianak (Flask + SQLite)

Menjalankan (Windows PowerShell):
  python -m venv venv
  venv\Scripts\activate
  pip install -r requirements.txt
  python app.py
Lalu buka http://127.0.0.1:5000

File cafematch.db dibuat otomatis saat pertama jalan. Untuk reset data, hentikan server lalu hapus cafematch.db.
Daftar kafe ada di database.py (SEED_CAFES). Data fasilitas, harga, jam, dan titik peta adalah perkiraan.

Foto kafe: taruh file gambar di static/cafes/ (lihat static/cafes/README.txt untuk daftar nama file tiap kafe).
