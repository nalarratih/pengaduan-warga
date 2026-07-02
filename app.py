# app.py
# ======================================================================
# Sistem Informasi Pengaduan Warga Berbasis Struktur Data
# Backend: Flask (Python) + MySQL
# ======================================================================

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from datetime import datetime

from config import DB_CONFIG, SECRET_KEY
from struktur_data import Queue, Stack, HashTable, LinkedListTanggapan

app = Flask(__name__)
app.secret_key = SECRET_KEY


# ----------------------------------------------------------------------
# Koneksi Database
# ----------------------------------------------------------------------
def get_db():
    return mysql.connector.connect(**DB_CONFIG)


def pastikan_admin_default():
    """Bikin akun admin default kalau tabel users masih kosong."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users")
    total = cur.fetchone()[0]
    if total == 0:
        cur.execute(
            "INSERT INTO users (username, password, nama_lengkap, role) VALUES (%s, %s, %s, %s)",
            ("admin", generate_password_hash("admin123"), "Administrator", "admin"),
        )
        conn.commit()
    cur.close()
    conn.close()


# ----------------------------------------------------------------------
# Helper: bangun struktur data dari data yang ada di MySQL
# ----------------------------------------------------------------------
def bangun_queue_menunggu():
    """Ambil semua pengaduan status='menunggu', urut dari yang paling lama masuk -> Queue (FIFO)."""
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM pengaduan WHERE status = 'menunggu' ORDER BY tanggal_masuk ASC")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    q = Queue()
    for row in rows:
        q.enqueue(row)
    return q


def bangun_stack_selesai():
    """Ambil semua pengaduan status='selesai', push urut dari paling lama -> yang terbaru ada di atas (top) Stack."""
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM pengaduan WHERE status = 'selesai' ORDER BY tanggal_selesai ASC")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    s = Stack()
    for row in rows:
        s.push(row)
    return s


def bangun_hash_table_pengaduan():
    """Index semua pengaduan ke Hash Table dengan 2 key: by ID dan by NIK."""
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM pengaduan")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    ht = HashTable()
    for row in rows:
        ht.put(f"id-{row['id']}", row)
        ht.put(f"nik-{row['nik']}", row)
    return ht


def bangun_linked_list_tanggapan(pengaduan_id):
    """Susun rantai tanggapan sebuah pengaduan jadi Linked List, urut berdasarkan next_id."""
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM tanggapan WHERE pengaduan_id = %s ORDER BY tanggal ASC", (pengaduan_id,))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    ll = LinkedListTanggapan()
    for row in rows:
        ll.tambah(row)
    return ll


# ----------------------------------------------------------------------
# Decorator sederhana buat proteksi halaman admin
# ----------------------------------------------------------------------
def login_required(f):
    from functools import wraps

    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan login dulu.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


# ----------------------------------------------------------------------
# ROUTES: WARGA (publik, tanpa login)
# ----------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/kirim-pengaduan", methods=["POST"])
def kirim_pengaduan():
    nik = request.form["nik"].strip()
    nama_warga = request.form["nama_warga"].strip()
    no_hp = request.form.get("no_hp", "").strip()
    alamat = request.form["alamat"].strip()
    rt_rw = request.form["rt_rw"].strip()
    kategori = request.form["kategori"]
    judul = request.form["judul"].strip()
    isi_pengaduan = request.form["isi_pengaduan"].strip()

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO pengaduan (nik, nama_warga, no_hp, alamat, rt_rw, kategori, judul, isi_pengaduan)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
        (nik, nama_warga, no_hp, alamat, rt_rw, kategori, judul, isi_pengaduan),
    )
    conn.commit()
    id_baru = cur.lastrowid
    cur.close()
    conn.close()

    return render_template("berhasil.html", id_pengaduan=id_baru)


@app.route("/lacak", methods=["GET", "POST"])
def lacak():
    """Warga cari status pengaduan pakai ID atau NIK -> pakai Hash Table O(1)."""
    hasil = None
    if request.method == "POST":
        kata_kunci = request.form["kata_kunci"].strip()
        ht = bangun_hash_table_pengaduan()
        # coba dicari sebagai ID dulu, kalau ga ada coba sebagai NIK
        hasil = ht.get(f"id-{kata_kunci}") or ht.get(f"nik-{kata_kunci}")
        if not hasil:
            flash("Data pengaduan tidak ditemukan. Cek kembali ID atau NIK kamu.", "warning")
    return render_template("lacak.html", hasil=hasil)


# ----------------------------------------------------------------------
# ROUTES: AUTH (Admin/Kepling)
# ----------------------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["nama_lengkap"] = user["nama_lengkap"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))
        else:
            flash("Username atau password salah.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


# ----------------------------------------------------------------------
# ROUTES: ADMIN / KEPLING (butuh login)
# ----------------------------------------------------------------------
@app.route("/dashboard")
@login_required
def dashboard():
    """Nampilin antrian pengaduan (Queue - FIFO) yang belum diproses."""
    q = bangun_queue_menunggu()
    antrian = q.to_list()

    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM pengaduan WHERE status = 'diproses' ORDER BY tanggal_diproses ASC")
    sedang_diproses = cur.fetchall()
    cur.execute("SELECT COUNT(*) AS total FROM pengaduan WHERE status = 'selesai'")
    total_selesai = cur.fetchone()["total"]
    cur.close()
    conn.close()

    return render_template(
        "dashboard.html",
        antrian=antrian,
        sedang_diproses=sedang_diproses,
        total_selesai=total_selesai,
        total_antrian=q.size(),
    )


@app.route("/proses/<int:id_pengaduan>", methods=["POST"])
@login_required
def proses_pengaduan(id_pengaduan):
    """Ambil 1 pengaduan paling depan antrian (dequeue) -> ubah status jadi 'diproses'."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "UPDATE pengaduan SET status = 'diproses', tanggal_diproses = %s WHERE id = %s AND status = 'menunggu'",
        (datetime.now(), id_pengaduan),
    )
    conn.commit()
    cur.close()
    conn.close()
    flash(f"Pengaduan #{id_pengaduan} mulai diproses.", "success")
    return redirect(url_for("dashboard"))


@app.route("/selesaikan/<int:id_pengaduan>", methods=["POST"])
@login_required
def selesaikan_pengaduan(id_pengaduan):
    """Tandai pengaduan selesai -> otomatis 'push' ke Stack riwayat (LIFO)."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "UPDATE pengaduan SET status = 'selesai', tanggal_selesai = %s WHERE id = %s",
        (datetime.now(), id_pengaduan),
    )
    conn.commit()
    cur.close()
    conn.close()
    flash(f"Pengaduan #{id_pengaduan} ditandai selesai.", "success")
    return redirect(url_for("dashboard"))


@app.route("/riwayat")
@login_required
def riwayat():
    """Nampilin riwayat pengaduan selesai pakai Stack (LIFO) - terbaru di paling atas."""
    s = bangun_stack_selesai()
    data_riwayat = s.to_list()  # udah otomatis urut LIFO dari to_list()
    return render_template("riwayat.html", riwayat=data_riwayat)


@app.route("/pengaduan/<int:id_pengaduan>")
@login_required
def detail_pengaduan(id_pengaduan):
    """Detail 1 pengaduan + rantai tanggapan (Linked List)."""
    ht = bangun_hash_table_pengaduan()
    data = ht.get(f"id-{id_pengaduan}")
    if not data:
        flash("Pengaduan tidak ditemukan.", "warning")
        return redirect(url_for("dashboard"))

    ll = bangun_linked_list_tanggapan(id_pengaduan)
    rantai_tanggapan = ll.to_list()

    return render_template("detail.html", p=data, tanggapan=rantai_tanggapan)


@app.route("/pengaduan/<int:id_pengaduan>/tanggapi", methods=["POST"])
@login_required
def tambah_tanggapan(id_pengaduan):
    """Tambah node baru ke ujung Linked List tanggapan (via kolom next_id)."""
    isi = request.form["isi_tanggapan"].strip()
    oleh = session.get("nama_lengkap", "Admin")

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    # cari node terakhir dari rantai tanggapan pengaduan ini (next_id IS NULL)
    cur.execute(
        "SELECT id FROM tanggapan WHERE pengaduan_id = %s AND next_id IS NULL ORDER BY tanggal DESC LIMIT 1",
        (id_pengaduan,),
    )
    node_terakhir = cur.fetchone()

    cur.execute(
        "INSERT INTO tanggapan (pengaduan_id, isi_tanggapan, oleh) VALUES (%s, %s, %s)",
        (id_pengaduan, isi, oleh),
    )
    id_node_baru = cur.lastrowid

    if node_terakhir:
        # sambungkan node lama -> node baru (next_id)
        cur.execute("UPDATE tanggapan SET next_id = %s WHERE id = %s", (id_node_baru, node_terakhir["id"]))
    else:
        # ini node pertama -> jadi head dari linked list pengaduan ini
        cur.execute("UPDATE pengaduan SET head_tanggapan_id = %s WHERE id = %s", (id_node_baru, id_pengaduan))

    conn.commit()
    cur.close()
    conn.close()

    flash("Tanggapan berhasil ditambahkan.", "success")
    return redirect(url_for("detail_pengaduan", id_pengaduan=id_pengaduan))


@app.route("/cari-admin", methods=["GET", "POST"])
@login_required
def cari_admin():
    """Pencarian cepat by ID / NIK pakai Hash Table, khusus admin."""
    hasil = None
    kata_kunci = ""
    if request.method == "POST":
        kata_kunci = request.form["kata_kunci"].strip()
        ht = bangun_hash_table_pengaduan()
        hasil = ht.get(f"id-{kata_kunci}") or ht.get(f"nik-{kata_kunci}")
        if not hasil:
            flash("Data tidak ditemukan di Hash Table.", "warning")
    return render_template("cari_admin.html", hasil=hasil, kata_kunci=kata_kunci)


if __name__ == "__main__":
    pastikan_admin_default()
    app.run(debug=True)
