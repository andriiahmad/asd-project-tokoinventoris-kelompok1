"""Tahap 2: riwayat transaksi dengan Doubly Linked List (Addendum 2), ditambah UNDO (Addendum 3) dan CHECKOUT (Addendum 4)."""
from datetime import datetime

FORMAT_WAKTU = "%Y-%m-%d %H:%M:%S"
JENIS_AKSI = ("TAMBAH", "UBAH_STOK", "UBAH_HARGA", "HAPUS", "UNDO", "CHECKOUT")
PESAN_KOSONG = "Belum ada riwayat transaksi."


def teks_nilai(nilai):
    """Ubah nilai ke teks; angka pecahan yang bulat tampil tanpa desimal (15000.0 menjadi '15000')."""
    if isinstance(nilai, float) and nilai.is_integer():
        return str(int(nilai))
    return str(nilai)


def ringkasan_produk(produk):
    """Ringkasan produk untuk kolom nilai, mis. 'stok=50; harga=15000'."""
    return f"stok={teks_nilai(produk['stok'])}; harga={teks_nilai(produk['harga'])}"


class RiwayatNode:
    """Node Doubly Linked List yang menyimpan satu catatan riwayat (satu dict)."""

    def __init__(self, no_urut, aksi, produk, nilai_lama, nilai_baru, aksi_dibatalkan="-"):
        self.data = {
            "no_urut": no_urut,
            "aksi": aksi,
            "kode_produk": produk["kode_produk"],
            "nama_produk": produk["nama"],  # disalin: produk bisa dihapus, riwayat harus tetap terbaca
            "nilai_lama": teks_nilai(nilai_lama),
            "nilai_baru": teks_nilai(nilai_baru),
            "waktu": datetime.now().strftime(FORMAT_WAKTU),
            "aksi_dibatalkan": aksi_dibatalkan,
        }
        self.prev = None
        self.next = None


class RiwayatLinkedList:
    """Doubly Linked List dengan pointer head dan tail."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def append(self, aksi, produk, nilai_lama, nilai_baru, aksi_dibatalkan="-"):
        """R1: sambungkan node baru di tail (O(1)); no_urut naik otomatis."""
        node = RiwayatNode(self._size + 1, aksi, produk, nilai_lama, nilai_baru, aksi_dibatalkan)
        if self.tail is None:
            self.head = node
            self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        self._size += 1
        return node

    def iter_dari_head(self):
        """Telusuri dari head lewat next, dari yang paling lama (tanpa menyalin riwayat ke list)."""
        node = self.head
        while node is not None:
            yield node.data.copy()
            node = node.next

    def iter_dari_tail(self, batas=None):
        """Telusuri dari tail lewat prev, dari yang paling baru; berhenti setelah `batas` node."""
        node = self.tail
        jumlah = 0
        while node is not None and (batas is None or jumlah < batas):
            yield node.data.copy()
            node = node.prev
            jumlah += 1

    def to_list(self):
        return list(self.iter_dari_head())

    def cari_kode(self, kode):
        """R3: catatan satu produk, ditelusuri dari head."""
        kunci = kode.casefold()
        return [d for d in self.iter_dari_head() if d["kode_produk"].casefold() == kunci]

    def terbaru(self, n):
        """R4: N catatan terbaru; mulai dari tail dan mundur lewat prev sebanyak N node."""
        return list(self.iter_dari_tail(n))

    def size(self):
        return self._size


riwayat = RiwayatLinkedList()


def catat_riwayat(aksi, produk, nilai_lama, nilai_baru, aksi_dibatalkan="-"):
    """R1: satu-satunya pintu pencatatan riwayat; dipanggil F1, F4, F5, F6, Undo, dan Checkout."""
    return riwayat.append(aksi, produk, nilai_lama, nilai_baru, aksi_dibatalkan)


def _nama_aksi(catatan):
    if catatan["aksi"] == "UNDO" and catatan["aksi_dibatalkan"] != "-":
        return f"UNDO ({catatan['aksi_dibatalkan']})"
    return catatan["aksi"]


def _cetak_tabel(buat_iterator):
    """Cetak tabel riwayat. buat_iterator() dipanggil dua kali (hitung lebar kolom, lalu cetak)."""
    judul = ["No", "Waktu", "Aksi", "Kode", "Nama Produk", "Nilai Lama", "Nilai Baru"]

    def baris(c):
        return [str(c["no_urut"]), c["waktu"], _nama_aksi(c), c["kode_produk"], c["nama_produk"],
                c["nilai_lama"], c["nilai_baru"]]

    lebar = [len(j) for j in judul]
    for c in buat_iterator():
        for i, sel in enumerate(baris(c)):
            lebar[i] = max(lebar[i], len(sel))
    garis = "+" + "+".join("-" * (x + 2) for x in lebar) + "+"
    print(garis)
    print("|" + "|".join(f" {judul[i]:<{lebar[i]}} " for i in range(len(judul))) + "|")
    print(garis)
    for c in buat_iterator():
        sel = baris(c)
        print("|" + "|".join(f" {sel[i]:<{lebar[i]}} " for i in range(len(judul))) + "|")
    print(garis)


def tampilkan_riwayat():
    """R2: seluruh riwayat dari yang paling lama, beserta ringkasan jumlah per aksi."""
    if riwayat.size() == 0:
        print(PESAN_KOSONG)
        return
    _cetak_tabel(riwayat.iter_dari_head)
    jumlah = {aksi: 0 for aksi in JENIS_AKSI}
    total = 0
    for c in riwayat.iter_dari_head():
        jumlah[c["aksi"]] = jumlah.get(c["aksi"], 0) + 1
        total += 1
    print("Ringkasan: " + " | ".join(f"{aksi} {n}" for aksi, n in jumlah.items()) + f" | Total {total}")


def tampilkan_riwayat_produk():
    """R3: seluruh riwayat satu produk berdasarkan kode (produk yang sudah dihapus tetap bisa dicari)."""
    kode = input("Masukkan kode produk: ").strip()
    if not kode:
        print("Kode produk tidak boleh kosong.")
        return

    def cocok():
        kunci = kode.casefold()
        return (c for c in riwayat.iter_dari_head() if c["kode_produk"].casefold() == kunci)

    jumlah = sum(1 for _ in cocok())
    if jumlah == 0:
        print(f"Tidak ada riwayat untuk produk dengan kode '{kode}'.")
        return
    print(f"Menampilkan {jumlah} riwayat untuk produk {kode}.")
    _cetak_tabel(cocok)


def tampilkan_riwayat_terbaru():
    """R4: N catatan terbaru, terbaru lebih dulu; dimulai dari tail lewat prev."""
    try:
        n = int(input("Jumlah riwayat terbaru (N): ").strip())
    except ValueError:
        n = 0
    if n <= 0:
        print("N harus berupa angka bulat lebih dari 0.")
        return
    if riwayat.size() == 0:
        print(PESAN_KOSONG)
        return
    print(f"Menampilkan {min(n, riwayat.size())} riwayat terbaru.")
    _cetak_tabel(lambda: riwayat.iter_dari_tail(n))


# Alias agar nama fitur mudah dipanggil dari modul lain atau pengujian.
tampilkan_seluruh_riwayat = tampilkan_riwayat
riwayat_per_produk = tampilkan_riwayat_produk
tampilkan_riwayat_per_produk = tampilkan_riwayat_produk
tampilkan_n_terbaru = tampilkan_riwayat_terbaru
