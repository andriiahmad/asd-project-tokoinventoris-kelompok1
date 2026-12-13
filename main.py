import os
import sys

from Fitur.antrean import Queue, layani_antrean, lihat_antrean, masuk_antrean
from Fitur.pencarian import cari_barang
from Fitur.penghapusan import hapus_barang
from Fitur.produk import tambah_produk, tampilkan_produk
from Fitur.riwayat import (
    tampilkan_riwayat,
    tampilkan_riwayat_per_produk,
    tampilkan_riwayat_terbaru,
)
from Fitur.undo import lihat_aksi_terakhir, undo_terakhir
from Fitur.update import update_harga, update_stok

# Seluruh produk disimpan dalam satu list; tidak ada database/file penyimpanan.
daftar_produk = []
antrean_produk = Queue()

MENU = [
    ("1", "Tambah Produk"),
    ("2", "Tampilkan Semua Produk"),
    ("3", "Cari Produk"),
    ("4", "Update Stok Produk"),
    ("5", "Update Harga Produk"),
    ("6", "Hapus Produk"),
    ("7", "Tampilkan Seluruh Riwayat"),
    ("8", "Riwayat per Produk"),
    ("9", "Riwayat Terbaru"),
    ("10", "Undo Aksi Terakhir"),
    ("11", "Lihat Aksi Terakhir"),
    ("12", "Masuk Antrean Restok"),
    ("13", "Lihat Antrean Restok"),
    ("14", "Layani Antrean Restok"),
    ("0", "Keluar"),
]


def bersihkan_terminal():
    if sys.stdout.isatty() and (os.name == "nt" or os.environ.get("TERM")):
        os.system("cls" if os.name == "nt" else "clear")


def main():
    while True:
        print("\n=== TOKO BORIA — SISTEM MANAJEMEN INVENTORI ===")
        for nomor, nama in MENU:
            print(f"[{nomor}] {nama}")
        pilihan = input("Pilih menu: ").strip()
        bersihkan_terminal()
        if pilihan == "0":
            print("Terima kasih telah menggunakan sistem inventori.")
            break
        elif pilihan == "1":
            tambah_produk(daftar_produk)
        elif pilihan == "2":
            tampilkan_produk(daftar_produk)
        elif pilihan == "3":
            cari_barang(daftar_produk)
        elif pilihan == "4":
            update_stok(daftar_produk)
        elif pilihan == "5":
            update_harga(daftar_produk)
        elif pilihan == "6":
            hapus_barang(daftar_produk)
        elif pilihan == "7":
            tampilkan_riwayat()
        elif pilihan == "8":
            tampilkan_riwayat_per_produk()
        elif pilihan == "9":
            tampilkan_riwayat_terbaru()
        elif pilihan == "10":
            undo_terakhir(daftar_produk)
        elif pilihan == "11":
            lihat_aksi_terakhir()
        elif pilihan == "12":
            masuk_antrean(daftar_produk, antrean_produk)
        elif pilihan == "13":
            lihat_antrean(antrean_produk)
        elif pilihan == "14":
            layani_antrean(daftar_produk, antrean_produk)
        else:
            print("Pilihan tidak tersedia. Pilih nomor menu yang ada.")
        input("\nTekan Enter untuk kembali ke menu...")


if __name__ == "__main__":
    main()
