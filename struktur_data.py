# struktur_data.py
# ======================================================================
# Implementasi manual 4 struktur data untuk Sistem Informasi Pengaduan
# Warga. Sengaja dibuat dari nol (bukan pakai list/dict Python langsung)
# supaya konsep akademisnya (Struktur Diskret / Struktur Data) tetap
# kelihatan, walaupun datanya sendiri persisten di MySQL.
#
# Pemetaan pemakaian:
#   1. Queue (Antrian)      -> pengaduan berstatus "menunggu" (FIFO)
#   2. Stack (Tumpukan)     -> riwayat pengaduan "selesai" (LIFO)
#   3. Hash Table           -> index pencarian cepat by ID / NIK  O(1)
#   4. Linked List          -> rantai tanggapan/tindak lanjut per pengaduan
# ======================================================================


# ----------------------------------------------------------------------
# 1. QUEUE (Antrian) -> FIFO, dipakai untuk antrian pengaduan baru
# ----------------------------------------------------------------------
class NodeQueue:
    def __init__(self, data):
        self.data = data
        self.next = None


class Queue:
    """Antrian FIFO berbasis linked list sendiri (bukan list bawaan)."""

    def __init__(self):
        self.head = None   # elemen paling depan (yang paling lama nunggu)
        self.tail = None   # elemen paling belakang (yang paling baru masuk)
        self._size = 0

    def enqueue(self, data):
        """Masukin data baru ke belakang antrian."""
        node = NodeQueue(data)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self._size += 1

    def dequeue(self):
        """Ambil & keluarkan data paling depan (paling lama nunggu)."""
        if self.head is None:
            return None
        node = self.head
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self._size -= 1
        return node.data

    def peek(self):
        return self.head.data if self.head else None

    def is_empty(self):
        return self.head is None

    def size(self):
        return self._size

    def to_list(self):
        """Urutan dari depan (paling lama) ke belakang (paling baru)."""
        hasil = []
        cur = self.head
        while cur:
            hasil.append(cur.data)
            cur = cur.next
        return hasil


# ----------------------------------------------------------------------
# 2. STACK (Tumpukan) -> LIFO, dipakai untuk riwayat pengaduan selesai
# ----------------------------------------------------------------------
class NodeStack:
    def __init__(self, data):
        self.data = data
        self.next = None


class Stack:
    """Tumpukan LIFO berbasis linked list sendiri."""

    def __init__(self):
        self.top = None
        self._size = 0

    def push(self, data):
        node = NodeStack(data)
        node.next = self.top
        self.top = node
        self._size += 1

    def pop(self):
        if self.top is None:
            return None
        node = self.top
        self.top = self.top.next
        self._size -= 1
        return node.data

    def peek(self):
        return self.top.data if self.top else None

    def is_empty(self):
        return self.top is None

    def size(self):
        return self._size

    def to_list(self):
        """Urutan dari paling atas (terbaru selesai) ke paling bawah."""
        hasil = []
        cur = self.top
        while cur:
            hasil.append(cur.data)
            cur = cur.next
        return hasil


# ----------------------------------------------------------------------
# 3. HASH TABLE -> pencarian cepat O(1) by ID Pengaduan / NIK Warga
# ----------------------------------------------------------------------
class _NodeHash:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.next = None  # buat separate chaining kalau tabrakan (collision)


class HashTable:
    """
    Hash table sederhana pakai separate chaining.
    key  -> biasanya ID Pengaduan atau NIK (string/int)
    value -> data pengaduan (dict)
    """

    def __init__(self, kapasitas=64):
        self.kapasitas = kapasitas
        self.tabel = [None] * kapasitas
        self._size = 0

    def _hash(self, key):
        # fungsi hash sederhana: jumlah kode karakter, di-modulo kapasitas
        return sum(ord(c) for c in str(key)) % self.kapasitas

    def put(self, key, value):
        idx = self._hash(key)
        node = self.tabel[idx]
        # kalau key udah ada, update value-nya
        while node:
            if node.key == key:
                node.value = value
                return
            node = node.next
        # kalau belum ada, tambahin node baru di depan chain
        node_baru = _NodeHash(key, value)
        node_baru.next = self.tabel[idx]
        self.tabel[idx] = node_baru
        self._size += 1

    def get(self, key):
        idx = self._hash(key)
        node = self.tabel[idx]
        while node:
            if node.key == key:
                return node.value
            node = node.next
        return None

    def contains(self, key):
        return self.get(key) is not None

    def size(self):
        return self._size

    def semua_value(self):
        hasil = []
        for bucket in self.tabel:
            node = bucket
            while node:
                hasil.append(node.value)
                node = node.next
        return hasil


# ----------------------------------------------------------------------
# 4. LINKED LIST -> rantai tanggapan/tindak lanjut per 1 pengaduan
# ----------------------------------------------------------------------
class NodeTanggapan:
    def __init__(self, data):
        self.data = data   # dict: {id, isi_tanggapan, oleh, tanggal}
        self.next = None


class LinkedListTanggapan:
    """
    Linked list singly buat nampung riwayat tanggapan/tindak lanjut
    dari 1 pengaduan. Tanggapan pertama = head, tanggapan berikutnya
    nyambung terus sebagai rantai (mencerminkan kolom next_id di DB).
    """

    def __init__(self):
        self.head = None
        self._size = 0

    def tambah(self, data):
        """Tambah tanggapan baru di akhir rantai."""
        node = NodeTanggapan(data)
        if self.head is None:
            self.head = node
        else:
            cur = self.head
            while cur.next:
                cur = cur.next
            cur.next = node
        self._size += 1

    def size(self):
        return self._size

    def to_list(self):
        """Urutan dari tanggapan pertama sampai terakhir."""
        hasil = []
        cur = self.head
        while cur:
            hasil.append(cur.data)
            cur = cur.next
        return hasil
