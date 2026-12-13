from collections import deque

from Fitur.produk import cari_kode_produk
from Fitur.undo import kosongkan_undo
from Fitur.update import ubah_stok
from Fitur.riwayat import catat_riwayat


class Queue:
    """Queue antrean restok menggunakan deque agar enqueue dan dequeue O(1)."""

    def __init__(self):
        self._data = deque()

    def enqueue(self, item):
        self._data.append(item)

    def dequeue(self):
        if self.is_empty():
            return None
        return self._data.popleft()

    def front(self):
        if self.is_empty():
            return None
        return self._data[0]

    def peek(self):
        return self.front()

    def is_empty(self):
        return len(self._data) == 0

    def size(self):
        return len(self._data)

    def to_list(self):
        return list(self._data)


def masuk_antrean(daftar_produk, antrean):
    """Q1: Masukkan permintaan penambahan stok ke antrean."""
    kode = input("Kode produk yang akan masuk antrean: ").strip()
    produk = cari_kode_produk(daftar_produk, kode)
    if produk is None:
        print(f"Produk dengan kode '{kode}' tidak ditemukan.")
        return False

    try:
        jumlah = int(input("Jumlah stok yang diminta: ").strip())
        if jumlah <= 0:
            print("Jumlah stok harus lebih dari 0.")
            return False
    except ValueError:
        print("Jumlah stok harus berupa bilangan bulat.")
        return False

    permintaan = {
        "kode_produk": produk["kode_produk"],
        "nama_produk": produk["nama"],
        "stok_awal": produk["stok"],
        "jumlah_tambah": jumlah,
    }
    antrean.enqueue(permintaan)
    print(
        f"Permintaan produk {produk['nama']} ({produk['kode_produk']}) "
        f"sebanyak {jumlah} berhasil masuk antrean."
    )
    return True


def lihat_antrean(antrean):
    """Q2: Tampilkan seluruh permintaan antrean dengan urutan paling lama."""
    if antrean.is_empty():
        print("Antrean restok kosong.")
        return

    judul = ["No", "Kode", "Nama Produk", "Stok Saat Ini", "Jumlah Tambah"]
    baris = []
    for nomor, item in enumerate(antrean.to_list(), start=1):
        baris.append([
            str(nomor),
            item["kode_produk"],
            item["nama_produk"],
            str(item["stok_awal"]),
            str(item["jumlah_tambah"]),
        ])
    lebar = [max(len(judul[i]), *(len(data[i]) for data in baris)) for i in range(len(judul))]
    garis = "+" + "+".join("-" * (nilai + 2) for nilai in lebar) + "+"

    print(garis)
    print("|" + "|".join(f" {judul[i]:<{lebar[i]}} " for i in range(len(judul))) + "|")
    print(garis)
    for data in baris:
        print("|" + "|".join(f" {data[i]:<{lebar[i]}} " for i in range(len(judul))) + "|")
    print(garis)


def layani_antrean(daftar_produk, antrean):
    """Q3-Q5: konfirmasi, layani dengan ubah_stok, lalu batalkan undo lama."""
    permintaan = antrean.front()
    if permintaan is None:
        print("Tidak ada permintaan restok dalam antrean.")
        return False

    print(
        "Permintaan terdepan: "
        f"{permintaan['nama_produk']} ({permintaan['kode_produk']}), "
        f"tambah {permintaan['jumlah_tambah']} dari stok {permintaan['stok_awal']}."
    )
    konfirmasi = input("Layani permintaan ini? (y/n): ").strip().casefold()
    if konfirmasi != "y":
        print("Permintaan dibatalkan dan tetap berada dalam antrean.")
        return False

    produk = cari_kode_produk(daftar_produk, permintaan["kode_produk"])
    if produk is None:
        antrean.dequeue()
        print("Permintaan tidak dapat dilayani karena produk sudah tidak ada.")
        return False

    stok_baru = produk["stok"] + permintaan["jumlah_tambah"]
    hasil = ubah_stok(daftar_produk, permintaan["kode_produk"], stok_baru)
    if hasil is None:
        antrean.dequeue()
        print("Permintaan tidak dapat dilayani.")
        return False

    antrean.dequeue()
    kosongkan_undo()
    produk, stok_lama = hasil
    catat_riwayat(
        "LAYANI_RESTOK",
        {"kode_produk": produk["kode_produk"], "nama": produk["nama"]},
        stok_lama,
        produk["stok"],
    )
    print(
        f"Permintaan berhasil dilayani: stok {produk['nama']} "
        f"berubah dari {stok_lama} menjadi {produk['stok']}."
    )
    return True

