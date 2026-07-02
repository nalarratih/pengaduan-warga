# Sistem Informasi Pengaduan Warga Berbasis Struktur Data di Lingkungan Kepling

Web app: Python (Flask) + MySQL + HTML/CSS/JS.
Struktur data yang diimplementasikan manual: **Queue**, **Stack**, **Hash Table**, **Linked List** (lihat `struktur_data.py`).

## 1. Siapkan Database (XAMPP)

1. Buka **XAMPP Control Panel**, start **Apache** dan **MySQL**.
2. Buka `http://localhost/phpmyadmin`.
3. Klik tab **SQL**, copy-paste isi file `schema.sql`, lalu klik **Go**.
   (Ini otomatis bikin database `db_pengaduan_warga` beserta tabelnya.)

## 2. Siapkan Python

Pastikan Python 3.10+ sudah terinstall. Buka terminal/PowerShell di folder project ini:

```bash
pip install -r requirements.txt
```

## 3. Cek Konfigurasi

Buka `config.py`. Default-nya udah sesuai setting standar XAMPP
(`user: root`, `password: ""`). Kalau MySQL kamu pakai password custom,
ubah di situ.

## 4. Jalankan Aplikasi

```bash
python app.py
```

Buka browser ke: **http://127.0.0.1:5000**

## 5. Login Admin/Kepling

- URL: `http://127.0.0.1:5000/login`
- Username: `admin`
- Password: `admin123`

(Akun ini otomatis dibuat pertama kali `app.py` dijalankan, kalau tabel `users` masih kosong.)

## Struktur Folder

```
pengaduan-warga/
├── app.py                 # Routing Flask utama
├── struktur_data.py        # Implementasi Queue, Stack, Hash Table, Linked List
├── config.py               # Konfigurasi koneksi database
├── schema.sql               # Skema database MySQL
├── requirements.txt
├── templates/               # File HTML (Jinja2)
└── static/
    ├── css/style.css
    └── js/main.js
```

## Alur Struktur Data

| Struktur Data | Dipakai untuk | File |
|---|---|---|
| Queue (FIFO) | Antrian pengaduan status "menunggu" di halaman Dashboard | `struktur_data.py` -> `Queue` |
| Stack (LIFO) | Riwayat pengaduan "selesai", terbaru di atas | `struktur_data.py` -> `Stack` |
| Hash Table | Pencarian cepat by ID Pengaduan / NIK (fitur "Lacak" & "Cari Data") | `struktur_data.py` -> `HashTable` |
| Linked List | Rantai tanggapan/tindak lanjut per pengaduan (halaman Detail) | `struktur_data.py` -> `LinkedListTanggapan` |

## Troubleshooting

- **Error `Access denied for user 'root'@'localhost'`** -> cek `password` di `config.py` sesuai MySQL kamu.
- **Error `Unknown database 'db_pengaduan_warga'`** -> jalankan `schema.sql` dulu di phpMyAdmin.
- **Port 5000 bentrok** -> ganti `app.run(debug=True)` jadi `app.run(debug=True, port=5001)` di `app.py`.
