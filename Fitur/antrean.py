"""Tahap 4: antrean checkout pelanggan dengan Queue (Addendum 4).

antrean.py boleh memanggil produk.py, update.py, riwayat.py, dan undo.py, tetapi tidak sebaliknya
(menghindari import melingkar).
"""
from collections import deque

from Fitur.produk import cari_kode_produk, format_rupiah
from Fitur.riwayat import catat_riwayat
from Fitur.undo import kosongkan_undo
from Fitur.update import ubah_stok

KATA_SELESAI = "selesai"


class Queue:
    """Q1: Queue FIFO. Wadah deque agar enqueue dan dequeue O(1)."""

    def __init__(self):
        self._data = deque()

    def enqueue(self, item):
        self._data.append(item)

    def dequeue(self):
        """Keluarkan elemen terdepan; None jika kosong."""
        return self._data.popleft() if self._data else None

    def front(self):
        """Lihat elemen terdepan tanpa mengeluarkannya; None jika kosong."""
        return self._data[0] if self._data else None

    peek = front

    def is_empty(self):
        return len(self._data) == 0

    def size(self):
        return len(self._data)

    def to_list(self):
        """Salinan isi antrean dari depan ke belakang, khusus untuk tampilan."""
        return list(self._data)


# Nomor antrean naik setiap ada pelanggan yang berhasil masuk dan tidak dipakai ulang walau antrean kosong.
_nomor_terakhir = 0


def _nomor_baru():
    global _nomor_terakhir
    _nomor_terakhir += 1
    return _nomor_terakhir


def reset_nomor_antrean():
    """Mengembalikan penomoran ke awal (dipakai pengujian)."""
    global _nomor_terakhir
    _nomor_terakhir = 0


def _minta_item_keranjang(daftar_produk, keranjang):
    """Minta satu item valid. Mengembalikan item, atau None bila operator mengetik 'selesai'."""
    while True:
        kode = input("Kode produk (ketik 'selesai' untuk mengakhiri): ").strip()
        if kode.casefold() == KATA_SELESAI:
            return None
        produk = cari_kode_produk(daftar_produk, kode)
        if produk is None:
            print(f"Produk dengan kode '{kode}' tidak ditemukan.")
            continue
        if any(item["kode_produk"] == produk["kode_produk"] for item in keranjang):
            print(f"Produk {produk['nama']} sudah ada di keranjang.")
            continue
        try:
            jumlah = int(input("Jumlah: ").strip())
        except ValueError:
            jumlah = 0
        if jumlah <= 0:
            print("Jumlah harus berupa angka bulat lebih dari 0.")
            continue
        if jumlah > produk["stok"]:
            print(f"Stok produk {produk['nama']} tidak cukup (tersedia: {produk['stok']}).")
            continue
        return {"kode_produk": produk["kode_produk"], "jumlah": jumlah}


def masuk_antrean(daftar_produk, antrean):
    """Q2: daftarkan pelanggan beserta keranjangnya. True bila berhasil masuk antrean."""
    nama = input("Nama pelanggan: ").strip()
    if not nama:
        print("Nama pelanggan tidak boleh kosong.")
        return False
    keranjang = []
    while True:
        item = _minta_item_keranjang(daftar_produk, keranjang)
        if item is not None:
            keranjang.append(item)
        elif keranjang:
            break
        else:
            print("Keranjang tidak boleh kosong. Tambahkan minimal 1 produk.")
            return False
    pelanggan = {"no_antrean": _nomor_baru(), "nama_pelanggan": nama, "keranjang": keranjang}
    antrean.enqueue(pelanggan)
    print(f"Pelanggan {nama} masuk antrean dengan nomor {pelanggan['no_antrean']}. "
          f"Posisi antrean: {antrean.size()}.")
    return True


def _periksa_keranjang(daftar_produk, keranjang):
    """Putaran 1: periksa semua item tanpa mengubah apa pun.

    Mengembalikan (alasan_gagal, baris_tabel, total); alasan_gagal None bila semua item lolos.
    Harga dan stok dibaca dari data produk saat ini, bukan dari keranjang.
    """
    baris, total = [], 0.0
    for item in keranjang:
        produk = cari_kode_produk(daftar_produk, item["kode_produk"])
        if produk is None:
            return f"produk {item['kode_produk']} sudah tidak ada", baris, total
        if produk["stok"] < item["jumlah"]:
            return (f"stok {produk['nama']} tidak cukup (diminta {item['jumlah']}, "
                    f"tersedia {produk['stok']})"), baris, total
        subtotal = produk["harga"] * item["jumlah"]
        baris.append((produk["nama"], item["jumlah"], produk["harga"], subtotal))
        total += subtotal
    return None, baris, total


def _tampilkan_pesanan(pelanggan, baris, total):
    print(f"Pelanggan terdepan: no. {pelanggan['no_antrean']} {pelanggan['nama_pelanggan']}")
    judul = ["Produk", "Jumlah", "Harga Satuan", "Subtotal"]
    isi = [[nama, str(jumlah), format_rupiah(harga), format_rupiah(sub)] for nama, jumlah, harga, sub in baris]
    lebar = [max(len(judul[i]), *(len(b[i]) for b in isi)) for i in range(len(judul))]
    garis = "+" + "+".join("-" * (x + 2) for x in lebar) + "+"
    print(garis)
    print("|" + "|".join(f" {judul[i]:<{lebar[i]}} " for i in range(len(judul))) + "|")
    print(garis)
    for b in isi:
        print("|" + "|".join(f" {b[i]:<{lebar[i]}} " for i in range(len(judul))) + "|")
    print(garis)
    print(f"Total belanja: {format_rupiah(total)}")


def _minta_konfirmasi():
    while True:
        jawaban = input("Layani pelanggan ini? (y/n): ").strip().casefold()
        if jawaban in ("y", "n"):
            return jawaban == "y"
        print("Jawaban harus y atau n.")


def layani_terdepan(daftar_produk, antrean):
    """Q3: layani pelanggan terdepan. True bila checkout berhasil."""
    if antrean.is_empty():
        print("Tidak ada pelanggan dalam antrean.")
        return False
    pelanggan = antrean.front()  # intip dulu; dequeue hanya setelah y atau saat gagal
    nama, nomor = pelanggan["nama_pelanggan"], pelanggan["no_antrean"]
    alasan, baris, total = _periksa_keranjang(daftar_produk, pelanggan["keranjang"])
    if alasan:
        antrean.dequeue()
        print(f"Pelanggan {nama} (no. {nomor}) tidak dapat dilayani: {alasan}. "
              "Pelanggan dikeluarkan dari antrean.")
        return False
    _tampilkan_pesanan(pelanggan, baris, total)
    if not _minta_konfirmasi():
        print(f"Pelayanan dibatalkan. Pelanggan {nama} tetap berada di urutan terdepan.")
        return False
    # Putaran 2: stok baru dikurangi setelah semua item lolos dan operator menjawab y.
    for item in pelanggan["keranjang"]:
        produk = cari_kode_produk(daftar_produk, item["kode_produk"])
        stok_lama = produk["stok"]
        ubah_stok(daftar_produk, item["kode_produk"], stok_lama - item["jumlah"])  # fungsi inti: tanpa undo/riwayat UBAH_STOK
        catat_riwayat("CHECKOUT", produk, stok_lama, produk["stok"])  # Q4
    antrean.dequeue()
    kosongkan_undo()  # Q5: checkout adalah titik final
    print(f"Checkout berhasil: pelanggan {nama} (no. {nomor}) dilayani. Total {format_rupiah(total)}.")
    return True


def lihat_antrean(antrean):
    """Q6: tampilkan seluruh pelanggan yang menunggu tanpa mengubah antrean."""
    if antrean.is_empty():
        print("Antrean kosong.")
        return
    print(f"Jumlah pelanggan menunggu: {antrean.size()}")
    judul = ["Posisi", "No. Antrean", "Nama Pelanggan", "Jumlah Jenis Produk", "Total Unit"]
    isi = []
    for posisi, p in enumerate(antrean.to_list(), start=1):
        isi.append([str(posisi), str(p["no_antrean"]), p["nama_pelanggan"], str(len(p["keranjang"])),
                    str(sum(item["jumlah"] for item in p["keranjang"]))])
    lebar = [max(len(judul[i]), *(len(b[i]) for b in isi)) for i in range(len(judul))]
    garis = "+" + "+".join("-" * (x + 2) for x in lebar) + "+"
    print(garis)
    print("|" + "|".join(f" {judul[i]:<{lebar[i]}} " for i in range(len(judul))) + "|")
    print(garis)
    for b in isi:
        print("|" + "|".join(f" {b[i]:<{lebar[i]}} " for i in range(len(judul))) + "|")
    print(garis)
    depan = antrean.front()
    print(f"Terdepan: no. {depan['no_antrean']} {depan['nama_pelanggan']}.")
