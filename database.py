"""Database SQLite untuk CafeMatch Pontianak."""
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cafematch.db")
ASPECTS = ["nugas", "wifi", "colokan", "sepi", "foto", "kopi", "harga"]
FACILITIES = ["colokan", "ac", "outdoor", "smoking", "parkir", "mushola", "buka24", "live_music", "family"]

# Kolom: nama, kecamatan, lat, lng, harga_min, harga_max, buka, tutup, wifi_mbps,
#        colokan, ac, outdoor, smoking, parkir, mushola, buka24, live_music, family, deskripsi, alamat
# Nama kafe disamakan dengan foto di folder cafes/. Fasilitas, harga, jam, dan titik peta adalah PERKIRAAN.
# Baris bertanda "BELUM DIVERIFIKASI" hanya berisi nilai netral: ganti dengan data sebenarnya.
NETRAL = "Data fasilitas, harga, dan jam buka belum diverifikasi."
SEED_CAFES = [
  # --- data awal (nama disesuaikan dengan foto) ---
  ['Canopy Center Coffee House', 'Pontianak Selatan', -0.0510, 109.3370, 18000, 45000, '09:00', '22:00', 30, 1, 1, 0, 0, 1, 1, 0, 0, 1, 'Kedai kopi berdesain unik dengan elemen kayu, menyatu dengan hostel Canopy Center. Nyaman untuk membuka laptop.', 'Jl. Purnama 2 No. 20'],
  ['Warkop Winny', 'Pontianak Selatan', -0.0335, 109.3360, 12000, 35000, '10:00', '00:00', 25, 1, 0, 1, 1, 1, 1, 0, 0, 1, 'Warkop di Jl. Gajah Mada yang ramai anak muda saat malam dan dikenal dengan WiFi gratisnya.', 'Jl. Gajah Mada No. 159'],
  ['Kopi Tiam', 'Pontianak Selatan', -0.0580, 109.3420, 15000, 40000, '08:00', '23:00', 20, 1, 1, 0, 1, 1, 1, 0, 0, 1, 'Kedai kopi bergaya tiam di Jl. Setia Budi untuk ngobrol santai.', 'Jl. Setia Budi No. 217'],
  ['Kopi Kenangan', 'Pontianak Kota', -0.0250, 109.3380, 10000, 28000, '09:00', '22:00', 35, 1, 0, 0, 1, 1, 1, 0, 0, 1, 'Harga bersahabat, WiFi lancar, dan tidak terlalu ramai. Americano panasnya jadi andalan.', None],
  ['Warkop Asiang', 'Pontianak Kota', -0.0240, 109.3330, 8000, 20000, '05:30', '23:00', 10, 0, 0, 1, 1, 1, 0, 0, 0, 1, 'Warkop legendaris Pontianak, ramai sejak pagi dengan kopi tradisional murah.', 'Jl. Merapi No. 193'],
  ['Elsana Coffee & Eatery', 'Pontianak Kota', -0.0290, 109.3400, 18000, 45000, '09:00', '23:00', 30, 1, 1, 0, 0, 1, 1, 0, 0, 1, 'Coffee & eatery dengan beberapa outlet di Pontianak, menyajikan kopi dan menu makan.', None],
  ['Nordu Coffee', 'Pontianak Timur', -0.0310, 109.3560, 15000, 40000, '00:00', '23:59', 30, 1, 1, 1, 1, 1, 1, 1, 0, 1, 'Spesialis kopi susu dengan varian unik. Buka 24 jam, favorit mahasiswa dan pekerja lepas.', None],
  ['Weng Coffee', 'Pontianak Tenggara', -0.0640, 109.3600, 8000, 25000, '06:00', '00:00', 15, 0, 0, 1, 1, 1, 1, 0, 0, 1, 'Warkop modern yang tetap mempertahankan sentuhan tradisional Pontianak.', 'Jl. Reformasi'],
  ['Toko Diantara Kopi', 'Pontianak Kota', -0.0270, 109.3300, 15000, 40000, '09:00', '23:00', 30, 1, 1, 1, 0, 1, 1, 0, 0, 1, 'Kafe luas dengan area indoor dan outdoor, menu kopi dan non-kopi lengkap.', None],
  # --- kafe dari foto, fakta dari artikel media (Kabar Pontianak, Berita, Kumparan); kecamatan Tenggara diperkirakan dari nama jalan ---
  ['GOFFEE', 'Pontianak Selatan', -0.0505, 109.3335, 15000, 40000, '07:00', '00:00', 20, 0, 0, 0, 0, 1, 0, 0, 1, 1, 'Nyaman untuk keluarga maupun teman, ada live music di area halaman. Dekorasi berganti mengikuti tema musim.', 'Jl. S. Parman No. 21, Benua Melayu Darat'],
  ['5cm Coffee & Eatery Untan', 'Pontianak Tenggara', -0.0600, 109.3560, 15000, 40000, '00:00', '23:59', 25, 1, 0, 1, 0, 1, 0, 1, 0, 1, 'Buka 24 jam di area seluas 5.000 m2 dekat kampus, dengan tiga cara pesan: kasir, self order, dan table order.', 'Kawasan Taman Catur, dekat Untan dan Polnep'],
  ['CW Coffee', 'Pontianak Tenggara', -0.0600, 109.3560, 12000, 35000, '00:00', '23:59', 40, 1, 1, 0, 0, 1, 0, 1, 0, 1, 'Outlet Tanjung Sari buka 24 jam dengan WiFi berkecepatan tinggi, ruang luas, dan harga terjangkau.', 'Jl. Tanjung Sari No. 102a'],
  ['Tumbuh Coffee', 'Pontianak Tenggara', -0.0600, 109.3560, 15000, 40000, '00:00', '23:59', 25, 1, 0, 1, 0, 1, 0, 1, 0, 1, 'Buka 24 jam dengan pilihan ruang indoor dan outdoor serta interior yang nyaman.', 'Jl. Sepakat 2'],
  # --- BELUM DIVERIFIKASI: hanya nama dari foto, selebihnya nilai netral ---
  ['1981 Cafe', 'Pontianak', -0.0263, 109.3425, 15000, 40000, '09:00', '22:00', 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, NETRAL, None],
  ['Cattu Cafe', 'Pontianak', -0.0263, 109.3425, 15000, 40000, '09:00', '22:00', 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, NETRAL, None],
  ['Haruna Cafe', 'Pontianak', -0.0263, 109.3425, 15000, 40000, '09:00', '22:00', 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, NETRAL, None],
  ['Lokale Cafe', 'Pontianak', -0.0263, 109.3425, 15000, 40000, '09:00', '22:00', 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, NETRAL, None],
  ['Mero Cafe', 'Pontianak', -0.0263, 109.3425, 15000, 40000, '09:00', '22:00', 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, NETRAL, None],
  ['PF6 Cafe', 'Pontianak', -0.0263, 109.3425, 15000, 40000, '09:00', '22:00', 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, NETRAL, None],
  ['Tanabar Cafe', 'Pontianak', -0.0263, 109.3425, 15000, 40000, '09:00', '22:00', 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, NETRAL, None],
  ['Tropic Cafe', 'Pontianak', -0.0263, 109.3425, 15000, 40000, '09:00', '22:00', 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, NETRAL, None],
]

# Skor awal per aspek (1-5): nugas, wifi, colokan, sepi, foto, kopi, harga. Perkiraan, akan
# bercampur dengan rating pengunjung asli seiring bertambahnya ulasan. Urutannya sama dengan SEED_CAFES.
NET = [3.5, 3.5, 3.5, 3.5, 3.5, 3.5, 3.5]
SEED_PROFILES = [
  [4.0, 4.0, 4.2, 3.5, 4.5, 4.3, 3.8],  # Canopy
  [2.8, 3.8, 3.0, 2.2, 2.5, 3.8, 4.7],  # Warkop Winny
  [3.5, 3.5, 3.5, 3.0, 3.5, 4.2, 4.2],  # Kopi Tiam
  [4.3, 4.5, 4.0, 4.2, 2.8, 3.9, 4.7],  # Kopi Kenangan
  [1.8, 2.0, 1.8, 2.0, 2.2, 4.7, 4.9],  # Warkop Asiang
  [3.9, 4.0, 4.0, 3.4, 4.0, 4.2, 3.9],  # Elsana
  [4.2, 4.0, 4.0, 3.0, 4.3, 4.2, 4.0],  # Nordu
  [2.8, 3.0, 2.5, 2.5, 3.0, 4.4, 4.8],  # Weng
  [3.8, 3.8, 3.8, 4.0, 4.2, 4.2, 3.2],  # Diantara
  [3.0, 3.5, 3.4, 2.6, 4.2, 4.0, 3.2],  # GOFFEE
  [4.2, 3.8, 3.8, 3.0, 3.6, 3.8, 4.0],  # 5cm
  [4.3, 4.6, 4.0, 3.6, 3.2, 3.8, 4.2],  # CW Coffee
  [4.0, 3.6, 3.6, 3.8, 4.2, 4.2, 3.6],  # Tumbuh
  NET, NET, NET, NET, NET, NET, NET, NET,  # 8 kafe belum diverifikasi
]
assert len(SEED_CAFES) == len(SEED_PROFILES)

SCHEMA = """
CREATE TABLE IF NOT EXISTS menus (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  cafe_id INTEGER NOT NULL REFERENCES cafes(id) ON DELETE CASCADE,
  category TEXT NOT NULL DEFAULT 'Menu', name TEXT NOT NULL, price INTEGER
);
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL, prefs TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS cafes (
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, kecamatan TEXT NOT NULL, address TEXT,
  lat REAL, lng REAL, price_min INTEGER, price_max INTEGER, open_time TEXT, close_time TEXT, wifi_mbps INTEGER,
  colokan INTEGER, ac INTEGER, outdoor INTEGER, smoking INTEGER, parkir INTEGER, mushola INTEGER,
  buka24 INTEGER, live_music INTEGER, family INTEGER, description TEXT,
  a_nugas REAL, a_wifi REAL, a_colokan REAL, a_sepi REAL, a_foto REAL, a_kopi REAL, a_harga REAL
);
CREATE TABLE IF NOT EXISTS reviews (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  cafe_id INTEGER NOT NULL REFERENCES cafes(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  rating INTEGER NOT NULL, nugas INTEGER, wifi INTEGER, colokan INTEGER, sepi INTEGER,
  foto INTEGER, kopi INTEGER, harga INTEGER, comment TEXT DEFAULT '',
  created_at TEXT DEFAULT (date('now')), UNIQUE (cafe_id, user_id)
);
CREATE TABLE IF NOT EXISTS favorites (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  cafe_id INTEGER NOT NULL REFERENCES cafes(id) ON DELETE CASCADE,
  PRIMARY KEY (user_id, cafe_id)
);
"""


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """    from menu_data import MENU
    conn.execute("DELETE FROM menus")  # disinkronkan ulang tiap server start
    for cafe_name, items in MENU.items():
        row = conn.execute("SELECT id FROM cafes WHERE name=?", (cafe_name,)).fetchone()
        for cat, name, price in items if row else []:
            conn.execute("INSERT INTO menus (cafe_id,category,name,price) VALUES (?,?,?,?)", (row["id"], cat, name, price))
    conn.commit()"""
    conn = get_db()
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM cafes").fetchone()[0] == 0:
        for row, prof in zip(SEED_CAFES, SEED_PROFILES):
            conn.execute(
                "INSERT INTO cafes (name,kecamatan,lat,lng,price_min,price_max,open_time,close_time,wifi_mbps,"
                "colokan,ac,outdoor,smoking,parkir,mushola,buka24,live_music,family,description,address,"
                "a_nugas,a_wifi,a_colokan,a_sepi,a_foto,a_kopi,a_harga) VALUES (" + ",".join("?" * 27) + ")",
                (*row, *prof),
            )
        conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("Database siap:", DB_PATH)