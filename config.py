# config.py
# Ubah bagian ini sesuai setting MySQL/XAMPP di laptop kamu.
# Default XAMPP: host=localhost, user=root, password="" (kosong), port=3306

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",          # isi kalau MySQL kamu pakai password
    "database": "db_pengaduan_warga",
    "port": 3306,
}

SECRET_KEY = "ganti-dengan-kunci-rahasia-kamu-sendiri"
