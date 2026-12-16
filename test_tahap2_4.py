"""Tes struktur Doubly Linked List untuk R3 dan R4 (penelusuran lewat head/next dan tail/prev) - Toko Boria.

Jalankan dari folder root project:
    python -m unittest test_tahap2_4 -v
"""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from Fitur import riwayat as modul_riwayat
from Fitur.riwayat import RiwayatLinkedList


def isi_riwayat(jumlah):
    daftar = RiwayatLinkedList()
    for i in range(1, jumlah + 1):
        daftar.append("UBAH_STOK", {"kode_produk": f"P{i % 2}", "nama": f"N{i}"}, i - 1, i)
    return daftar


class TesRiwayatTerbaruR4(unittest.TestCase):
    def test_terbaru_urutan_terbaru_dulu(self):
        hasil = isi_riwayat(5).terbaru(3)
        self.assertEqual([r["nilai_baru"] for r in hasil], ["5", "4", "3"])

    def test_terbaru_lebih_besar_dari_jumlah_data(self):
        hasil = isi_riwayat(2).terbaru(10)
        self.assertEqual([r["nilai_baru"] for r in hasil], ["2", "1"])

    def test_terbaru_menelusuri_dari_tail_lewat_prev(self):
        """Putus semua pointer next: kalau R4 benar memakai tail+prev, hasil tetap lengkap."""
        daftar = isi_riwayat(5)
        node = daftar.head
        while node is not None:
            sebelumnya, node = node, node.next
            sebelumnya.next = None
        hasil = daftar.terbaru(3)
        self.assertEqual([r["nilai_baru"] for r in hasil], ["5", "4", "3"])

    def test_menu_terbaru_memakai_tail_bukan_to_list(self):
        daftar = isi_riwayat(4)
        keluaran = io.StringIO()
        with patch.object(modul_riwayat, "riwayat", daftar), \
                patch.object(RiwayatLinkedList, "to_list", side_effect=AssertionError("R4 tidak boleh memakai to_list")), \
                patch("builtins.input", side_effect=["2"]), redirect_stdout(keluaran):
            modul_riwayat.tampilkan_riwayat_terbaru()
        self.assertIn("2 riwayat terbaru", keluaran.getvalue())


class TesRiwayatPerProdukR3(unittest.TestCase):
    def test_cari_kode_urutan_lama_ke_baru(self):
        hasil = isi_riwayat(5).cari_kode("P1")
        self.assertEqual([r["nilai_baru"] for r in hasil], ["1", "3", "5"])

    def test_cari_kode_tidak_peka_kapital(self):
        self.assertEqual(len(isi_riwayat(5).cari_kode("p0")), 2)

    def test_cari_kode_menelusuri_dari_head_lewat_next(self):
        """Putus semua pointer prev: R3 yang benar memakai head+next tetap lengkap."""
        daftar = isi_riwayat(5)
        node = daftar.tail
        while node is not None:
            sebelumnya, node = node, node.prev
            sebelumnya.prev = None
        self.assertEqual(len(daftar.cari_kode("P1")), 3)

    def test_cari_kode_tidak_ada(self):
        self.assertEqual(isi_riwayat(3).cari_kode("ZZZ"), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
