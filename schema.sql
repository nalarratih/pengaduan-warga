-- schema.sql
-- Skema database untuk Sistem Informasi Pengaduan Warga
-- Jalankan file ini di phpMyAdmin (XAMPP) atau lewat: mysql -u root -p < schema.sql

CREATE DATABASE IF NOT EXISTS db_pengaduan_warga;
USE db_pengaduan_warga;

-- Tabel Admin / Kepling (yang bisa login)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,   -- disimpan dalam bentuk hash
    nama_lengkap VARCHAR(100) NOT NULL,
    role VARCHAR(20) DEFAULT 'kepling',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabel Pengaduan (data utama)
CREATE TABLE IF NOT EXISTS pengaduan (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nik VARCHAR(20) NOT NULL,
    nama_warga VARCHAR(100) NOT NULL,
    no_hp VARCHAR(20),
    alamat VARCHAR(255) NOT NULL,
    rt_rw VARCHAR(20) NOT NULL,
    kategori VARCHAR(50) NOT NULL,       -- Infrastruktur, Kebersihan, Keamanan, Sosial, Lainnya
    judul VARCHAR(150) NOT NULL,
    isi_pengaduan TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'menunggu',  -- menunggu | diproses | selesai
    head_tanggapan_id INT DEFAULT NULL,     -- pointer ke node pertama linked list tanggapan
    tanggal_masuk TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    tanggal_diproses TIMESTAMP NULL,
    tanggal_selesai TIMESTAMP NULL
);

-- Tabel Tanggapan (linked list tindak lanjut per pengaduan)
-- next_id merepresentasikan pointer "next" pada linked list
CREATE TABLE IF NOT EXISTS tanggapan (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pengaduan_id INT NOT NULL,
    isi_tanggapan TEXT NOT NULL,
    oleh VARCHAR(100) NOT NULL,
    tanggal TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    next_id INT DEFAULT NULL,
    FOREIGN KEY (pengaduan_id) REFERENCES pengaduan(id) ON DELETE CASCADE
);

-- Akun admin default -> username: admin | password: admin123
-- (hash di-generate otomatis pertama kali app.py dijalankan kalau tabel users kosong)
