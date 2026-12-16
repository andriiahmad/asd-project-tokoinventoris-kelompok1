"""Tes LIFO untuk Tahap 3 (Undo dengan Stack) - Toko Boria.

Jalankan dari folder root project:
    python -m unittest test_lifo -v
(taruh file ini di root project, sejajar dengan main.py)
"""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from Fitur import riwayat as modul_riwayat
from Fitur import undo as modul_undo
from Fitur.penghapusan import hapus_barang
from Fitur.produk import tambah_produk
from Fitur.riwayat import RiwayatLinkedList
from Fitur.undo import Stack, kosongkan_undo, lihat_aksi_terakhir, stack_undo, undo_terakhir
from Fitur.update import update_harga, update_stok


def jalankan(fungsi, *args, masukan=()):
    """Jalankan fungsi dengan input terprogram; kembalikan teks yang dicetak."""
    keluaran = io.StringIO()
    with patch("builtins.input", side_effect=list(masukan)), redirect_stdout(keluaran):
        fungsi(*args)
    return keluaran.getvalue()


def tambah(daftar, kode, nama, kategori, harga, stok):
    return jalankan(tambah_produk, daftar, masukan=[kode, nama, kategori, str(harga), str(stok)])


class TesStackDasar(unittest.TestCase):
    def test_pop_urutan_terbalik(self):
        s = Stack()
        for x in (1, 2, 3):
            s.push(x)
        self.assertEqual([s.pop(), s.pop(), s.pop()], [3, 2, 1])

    def test_peek_tidak_mengeluarkan(self):
        s = Stack()
        s.push("a")
        s.push("b")
        self.assertEqual(s.peek(), "b")
        self.assertEqual(s.peek(), "b")
        self.assertEqual(s.size(), 2)

    def test_kosong(self):
        s = Stack()
        self.assertTrue(s.is_empty())
        self.assertIsNone(s.pop())
        self.assertIsNone(s.peek())
        self.assertEqual(s.size(), 0)

    def test_push_setelah_pop_tetap_lifo(self):
        s = Stack()
        s.push(1)
        s.push(2)
        self.assertEqual(s.pop(), 2)
        s.push(3)
        self.assertEqual([s.pop(), s.pop()], [3, 1])


class TesUndoLIFO(unittest.TestCase):
    def setUp(self):
        kosongkan_undo()
        modul_riwayat.riwayat = RiwayatLinkedList()
        self.daftar = []

    def isi_enam_aksi(self):
        tambah(self.daftar, "P001", "Kopi Susu", "Minuman", 15000, 5)
        tambah(self.daftar, "P002", "Teh Tarik", "Minuman", 12000, 10)
        tambah(self.daftar, "P003", "Roti Bakar", "Makanan", 10000, 8)
        jalankan(update_stok, self.daftar, masukan=["P001", "20"])
        jalankan(update_harga, self.daftar, masukan=["P001", "18000"])
        jalankan(hapus_barang, self.daftar, masukan=["P002", "y"])

    def kode(self):
        return [p["kode_produk"] for p in self.daftar]

    def test_enam_aksi_terekam_dan_teratas_hapus(self):
        self.isi_enam_aksi()
        self.assertEqual(stack_undo.size(), 6)
        self.assertEqual(stack_undo.peek()["aksi"], "HAPUS")
        teks = jalankan(lihat_aksi_terakhir)
        self.assertIn("Aksi yang bisa dibatalkan: 6", teks)
        self.assertIn("HAPUS produk P002", teks)

    def test_undo_berurutan_terbalik_dan_state_pulih(self):
        self.isi_enam_aksi()
        self.assertEqual(self.kode(), ["P001", "P003"])

        # 1) HAPUS dibatalkan: P002 kembali ke posisi tengah
        jalankan(undo_terakhir, self.daftar)
        self.assertEqual(self.kode(), ["P001", "P002", "P003"])
        self.assertEqual(self.daftar[0]["harga"], 18000.0)

        # 2) UBAH_HARGA dibatalkan
        jalankan(undo_terakhir, self.daftar)
        self.assertEqual(self.daftar[0]["harga"], 15000.0)
        self.assertEqual(self.daftar[0]["stok"], 20)

        # 3) UBAH_STOK dibatalkan
        jalankan(undo_terakhir, self.daftar)
        self.assertEqual(self.daftar[0]["stok"], 5)

        # 4-6) tiga TAMBAH dibatalkan, terbalik: P003, P002, P001
        jalankan(undo_terakhir, self.daftar)
        self.assertEqual(self.kode(), ["P001", "P002"])
        jalankan(undo_terakhir, self.daftar)
        self.assertEqual(self.kode(), ["P001"])
        jalankan(undo_terakhir, self.daftar)
        self.assertEqual(self.kode(), [])
        self.assertTrue(stack_undo.is_empty())

    def test_undo_tidak_menambah_entri_ke_stack(self):
        self.isi_enam_aksi()
        sebelum = stack_undo.size()
        jalankan(undo_terakhir, self.daftar)
        self.assertEqual(stack_undo.size(), sebelum - 1)

    def test_undo_dicatat_ke_riwayat_sebagai_UNDO(self):
        self.isi_enam_aksi()
        for _ in range(3):
            jalankan(undo_terakhir, self.daftar)
        aksi = [r["aksi"] for r in modul_riwayat.riwayat.to_list()]
        self.assertEqual(aksi.count("UNDO"), 3)
        self.assertEqual(aksi[-3:], ["UNDO", "UNDO", "UNDO"])
        self.assertEqual(len(aksi), 9)  # riwayat lama tidak hilang

    def test_undo_saat_kosong_aman(self):
        teks = jalankan(undo_terakhir, self.daftar)
        self.assertIn("Tidak ada aksi yang bisa dibatalkan.", teks)
        teks = jalankan(lihat_aksi_terakhir)
        self.assertIn("Tidak ada aksi yang bisa dibatalkan.", teks)
        self.assertEqual(modul_riwayat.riwayat.size(), 0)

    def test_undo_berlebih_setelah_habis_tidak_error(self):
        tambah(self.daftar, "P001", "Kopi Susu", "Minuman", 15000, 5)
        jalankan(undo_terakhir, self.daftar)
        teks = jalankan(undo_terakhir, self.daftar)
        self.assertIn("Tidak ada aksi yang bisa dibatalkan.", teks)
        self.assertEqual(self.daftar, [])

    def test_aksi_gagal_atau_dibatalkan_tidak_direkam(self):
        tambah(self.daftar, "P001", "Kopi Susu", "Minuman", 15000, 5)
        awal = stack_undo.size()
        jalankan(update_stok, self.daftar, masukan=["P999", "5"])            # kode tidak ada
        jalankan(update_stok, self.daftar, masukan=["P001", "abc"])          # input salah
        jalankan(update_harga, self.daftar, masukan=["P001", "0"])           # harga tidak valid
        jalankan(hapus_barang, self.daftar, masukan=["P001", "n"])           # konfirmasi ditolak
        self.assertEqual(stack_undo.size(), awal)
        self.assertEqual(self.kode(), ["P001"])

    def test_lifo_bukan_fifo_ubah_lalu_tambah(self):
        # Kasus di skrip: kalau Queue, produk dihapus dulu dan data tidak konsisten.
        tambah(self.daftar, "P001", "Kopi Susu", "Minuman", 15000, 5)
        jalankan(update_harga, self.daftar, masukan=["P001", "18000"])
        jalankan(undo_terakhir, self.daftar)
        self.assertEqual(self.kode(), ["P001"])             # produk masih ada
        self.assertEqual(self.daftar[0]["harga"], 15000.0)  # harga yang dibatalkan dulu


if __name__ == "__main__":
    unittest.main(verbosity=2)
