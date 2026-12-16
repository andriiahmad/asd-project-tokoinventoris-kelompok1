"""Tes kesesuaian dengan Addendum 2 (Riwayat), Addendum 3 (Undo), dan Addendum 4 (Antrean Checkout).

Jalankan dari folder root project:
    python -m unittest test_spesifikasi -v
"""
import io
import re
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from Fitur import antrean as modul_antrean
from Fitur import riwayat as modul_riwayat
from Fitur.antrean import Queue, layani_terdepan, lihat_antrean, masuk_antrean
from Fitur.penghapusan import hapus_barang
from Fitur.produk import tambah_produk
from Fitur.riwayat import (RiwayatLinkedList, tampilkan_riwayat, tampilkan_riwayat_produk,
                           tampilkan_riwayat_terbaru)
from Fitur.undo import kosongkan_undo, lihat_aksi_terakhir, stack_undo, undo_terakhir
from Fitur.update import update_harga, update_stok


def jalankan(fungsi, *args, masukan=()):
    keluaran = io.StringIO()
    with patch("builtins.input", side_effect=list(masukan)), redirect_stdout(keluaran):
        fungsi(*args)
    return keluaran.getvalue()


def tambah(daftar, kode, nama, kategori, harga, stok):
    return jalankan(tambah_produk, daftar, masukan=[kode, nama, kategori, str(harga), str(stok)])


def catatan():
    return modul_riwayat.riwayat.to_list()


def keadaan_awal():
    kosongkan_undo()
    modul_riwayat.riwayat = RiwayatLinkedList()
    modul_antrean.reset_nomor_antrean()


# ------------------------------------------------------------------ Addendum 2
class TesEntitasRiwayat(unittest.TestCase):
    def setUp(self):
        keadaan_awal()
        self.daftar = []

    def test_atribut_wajib_dan_isi_tambah(self):
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 15000, 50)
        r = catatan()[0]
        for kunci in ("no_urut", "aksi", "kode_produk", "nama_produk", "nilai_lama",
                      "nilai_baru", "waktu", "aksi_dibatalkan"):
            self.assertIn(kunci, r)
        self.assertEqual(r["no_urut"], 1)
        self.assertEqual(r["aksi"], "TAMBAH")
        self.assertEqual(r["kode_produk"], "PRD001")
        self.assertEqual(r["nama_produk"], "Minyak Goreng 1L")
        self.assertEqual(r["nilai_lama"], "-")
        self.assertEqual(r["nilai_baru"], "stok=50; harga=15000")
        self.assertEqual(r["aksi_dibatalkan"], "-")
        self.assertRegex(r["waktu"], r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")

    def test_no_urut_naik_otomatis_tanpa_duplikat(self):
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 15000, 50)
        jalankan(update_stok, self.daftar, masukan=["PRD001", "40"])
        jalankan(update_harga, self.daftar, masukan=["PRD001", "16000"])
        self.assertEqual([r["no_urut"] for r in catatan()], [1, 2, 3])

    def test_nilai_ubah_stok_dan_harga_berupa_teks_tanpa_desimal(self):
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 15000, 50)
        jalankan(update_stok, self.daftar, masukan=["PRD001", "40"])
        jalankan(update_harga, self.daftar, masukan=["PRD001", "16000"])
        stok, harga = catatan()[1], catatan()[2]
        self.assertEqual((stok["aksi"], stok["nilai_lama"], stok["nilai_baru"]), ("UBAH_STOK", "50", "40"))
        self.assertEqual((harga["aksi"], harga["nilai_lama"], harga["nilai_baru"]), ("UBAH_HARGA", "15000", "16000"))

    def test_hapus_nilai_lama_ringkasan_nilai_baru_strip(self):
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 16000, 40)
        jalankan(hapus_barang, self.daftar, masukan=["PRD001", "y"])
        r = catatan()[-1]
        self.assertEqual((r["aksi"], r["nilai_lama"], r["nilai_baru"]), ("HAPUS", "stok=40; harga=16000", "-"))

    def test_hapus_dibatalkan_tidak_dicatat(self):
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 16000, 40)
        jalankan(hapus_barang, self.daftar, masukan=["PRD001", "n"])
        self.assertEqual(len(catatan()), 1)


class TesTampilRiwayat(unittest.TestCase):
    def setUp(self):
        keadaan_awal()
        self.daftar = []
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 15000, 50)
        jalankan(update_stok, self.daftar, masukan=["PRD001", "40"])
        jalankan(update_harga, self.daftar, masukan=["PRD001", "16000"])

    def test_r2_kolom_dan_ringkasan(self):
        teks = jalankan(tampilkan_riwayat)
        for kolom in ("No", "Waktu", "Aksi", "Kode", "Nama Produk", "Nilai Lama", "Nilai Baru"):
            self.assertIn(kolom, teks)
        self.assertIn("TAMBAH 1 | UBAH_STOK 1 | UBAH_HARGA 1 | HAPUS 0", teks)
        self.assertIn("UNDO 0", teks)
        self.assertIn("CHECKOUT 0", teks)
        self.assertIn("Total 3", teks)

    def test_r2_kosong(self):
        keadaan_awal()
        self.assertIn("Belum ada riwayat transaksi.", jalankan(tampilkan_riwayat))

    def test_r2_menelusuri_node_tanpa_menyalin_ke_list(self):
        with patch.object(RiwayatLinkedList, "to_list", side_effect=AssertionError("R2 dilarang menyalin riwayat")):
            teks = jalankan(tampilkan_riwayat)
        self.assertIn("Total 3", teks)

    def test_r3_ditemukan_exact_dan_pesan_jumlah(self):
        teks = jalankan(tampilkan_riwayat_produk, masukan=["PRD001"])
        self.assertIn("Menampilkan 3 riwayat untuk produk PRD001.", teks)

    def test_r3_tidak_ditemukan(self):
        teks = jalankan(tampilkan_riwayat_produk, masukan=["ZZZ"])
        self.assertIn("Tidak ada riwayat untuk produk dengan kode 'ZZZ'.", teks)

    def test_r3_kode_kosong(self):
        self.assertIn("tidak boleh kosong", jalankan(tampilkan_riwayat_produk, masukan=["  "]))

    def test_r3_produk_sudah_dihapus_tetap_bisa_dicari(self):
        jalankan(hapus_barang, self.daftar, masukan=["PRD001", "y"])
        teks = jalankan(tampilkan_riwayat_produk, masukan=["PRD001"])
        self.assertIn("Menampilkan 4 riwayat untuk produk PRD001.", teks)
        self.assertIn("Minyak Goreng 1L", teks)

    def test_r4_terbaru_dan_pesan(self):
        teks = jalankan(tampilkan_riwayat_terbaru, masukan=["2"])
        self.assertIn("Menampilkan 2 riwayat terbaru.", teks)
        self.assertLess(teks.index("UBAH_HARGA"), teks.index("UBAH_STOK"))

    def test_r4_n_melebihi_jumlah_tampil_semua(self):
        self.assertIn("Menampilkan 3 riwayat terbaru.", jalankan(tampilkan_riwayat_terbaru, masukan=["99"]))

    def test_r4_validasi_n(self):
        for salah in ("0", "-2", "abc", "1.5"):
            teks = jalankan(tampilkan_riwayat_terbaru, masukan=[salah])
            self.assertIn("N harus berupa angka bulat lebih dari 0.", teks)

    def test_r4_kosong(self):
        keadaan_awal()
        self.assertIn("Belum ada riwayat transaksi.", jalankan(tampilkan_riwayat_terbaru, masukan=["3"]))


# ------------------------------------------------------------------ Addendum 3
class TesUndoMencatatRiwayat(unittest.TestCase):
    def setUp(self):
        keadaan_awal()
        self.daftar = []

    def _terakhir(self):
        return catatan()[-1]

    def test_undo_hapus(self):
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 17000, 40)
        jalankan(hapus_barang, self.daftar, masukan=["PRD001", "y"])
        jalankan(undo_terakhir, self.daftar)
        r = self._terakhir()
        self.assertEqual((r["aksi"], r["aksi_dibatalkan"]), ("UNDO", "HAPUS"))
        self.assertEqual((r["nilai_lama"], r["nilai_baru"]), ("-", "stok=40; harga=17000"))

    def test_undo_ubah_harga(self):
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 15000, 50)
        jalankan(update_harga, self.daftar, masukan=["PRD001", "17000"])
        jalankan(undo_terakhir, self.daftar)
        r = self._terakhir()
        self.assertEqual((r["aksi"], r["aksi_dibatalkan"]), ("UNDO", "UBAH_HARGA"))
        self.assertEqual((r["nilai_lama"], r["nilai_baru"]), ("17000", "15000"))

    def test_undo_ubah_stok(self):
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 15000, 50)
        jalankan(update_stok, self.daftar, masukan=["PRD001", "40"])
        jalankan(undo_terakhir, self.daftar)
        r = self._terakhir()
        self.assertEqual((r["aksi"], r["aksi_dibatalkan"]), ("UNDO", "UBAH_STOK"))
        self.assertEqual((r["nilai_lama"], r["nilai_baru"]), ("40", "50"))

    def test_undo_tambah(self):
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 15000, 50)
        jalankan(undo_terakhir, self.daftar)
        r = self._terakhir()
        self.assertEqual((r["aksi"], r["aksi_dibatalkan"]), ("UNDO", "TAMBAH"))
        self.assertEqual((r["nilai_lama"], r["nilai_baru"]), ("stok=50; harga=15000", "-"))

    def test_riwayat_menampilkan_undo_dengan_aksi_dibatalkan(self):
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 15000, 50)
        jalankan(hapus_barang, self.daftar, masukan=["PRD001", "y"])
        jalankan(undo_terakhir, self.daftar)
        self.assertIn("UNDO (HAPUS)", jalankan(tampilkan_riwayat))
        self.assertIn("UNDO (HAPUS)", jalankan(tampilkan_riwayat_terbaru, masukan=["1"]))
        self.assertIn("UNDO (HAPUS)", jalankan(tampilkan_riwayat_produk, masukan=["PRD001"]))

    def test_undo_gagal_tidak_dicatat_dan_catatan_lama_utuh(self):
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 15000, 50)
        jalankan(undo_terakhir, self.daftar)
        sebelum = [dict(r) for r in catatan()]
        jalankan(undo_terakhir, self.daftar)  # stack kosong
        self.assertEqual(catatan(), sebelum)
        self.assertEqual([r["no_urut"] for r in catatan()], [1, 2])


class TesUjiWajibTahap3(unittest.TestCase):
    def setUp(self):
        keadaan_awal()
        self.daftar = []

    def kode(self):
        return [p["kode_produk"] for p in self.daftar]

    def test_a_tiga_aksi_lalu_undo_tiga_kali(self):
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 15000, 50)
        kosongkan_undo()
        jalankan(update_stok, self.daftar, masukan=["PRD001", "40"])
        jalankan(update_harga, self.daftar, masukan=["PRD001", "17000"])
        jalankan(update_stok, self.daftar, masukan=["PRD001", "10"])
        urutan = []
        for _ in range(3):
            urutan.append(stack_undo.peek()["aksi"])
            jalankan(undo_terakhir, self.daftar)
        self.assertEqual(urutan, ["UBAH_STOK", "UBAH_HARGA", "UBAH_STOK"])
        self.assertEqual((self.daftar[0]["stok"], self.daftar[0]["harga"]), (50, 15000.0))

    def test_b_hapus_bukan_terakhir_lalu_undo_kembali_ke_posisi(self):
        for k in ("A", "B", "C"):
            tambah(self.daftar, k, f"Produk {k}", "Umum", 1000, 5)
        jalankan(hapus_barang, self.daftar, masukan=["B", "y"])
        self.assertEqual(self.kode(), ["A", "C"])
        jalankan(undo_terakhir, self.daftar)
        self.assertEqual(self.kode(), ["A", "B", "C"])

    def test_c_tambah_hapus_tambah_lagi_undo_dua_kali(self):
        tambah(self.daftar, "X", "Produk X", "Umum", 1000, 5)
        jalankan(hapus_barang, self.daftar, masukan=["X", "y"])
        tambah(self.daftar, "X", "Produk X", "Umum", 1000, 5)
        jalankan(undo_terakhir, self.daftar)
        jalankan(undo_terakhir, self.daftar)
        self.assertEqual(self.kode(), ["X"])

    def test_d_stack_kosong_tidak_crash_dan_tidak_ada_catatan_undo(self):
        self.assertIn("Tidak ada aksi yang bisa dibatalkan.", jalankan(undo_terakhir, self.daftar))
        self.assertIn("Tidak ada aksi yang bisa dibatalkan.", jalankan(lihat_aksi_terakhir))
        self.assertEqual([r for r in catatan() if r["aksi"] == "UNDO"], [])

    def test_contoh_alur_lengkap_addendum_3(self):
        ukuran = []
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 15000, 50); ukuran.append(stack_undo.size())
        jalankan(update_stok, self.daftar, masukan=["PRD001", "40"]); ukuran.append(stack_undo.size())
        jalankan(update_harga, self.daftar, masukan=["PRD001", "17000"]); ukuran.append(stack_undo.size())
        jalankan(hapus_barang, self.daftar, masukan=["PRD001", "y"]); ukuran.append(stack_undo.size())
        for _ in range(5):
            jalankan(undo_terakhir, self.daftar); ukuran.append(stack_undo.size())
        self.assertEqual(ukuran, [1, 2, 3, 4, 3, 2, 1, 0, 0])
        self.assertEqual(self.daftar, [])
        self.assertEqual([(r["aksi"], r["aksi_dibatalkan"]) for r in catatan()],
                         [("TAMBAH", "-"), ("UBAH_STOK", "-"), ("UBAH_HARGA", "-"), ("HAPUS", "-"),
                          ("UNDO", "HAPUS"), ("UNDO", "UBAH_HARGA"), ("UNDO", "UBAH_STOK"), ("UNDO", "TAMBAH")])


# ------------------------------------------------------------------ Addendum 4
class DasarAntrean(unittest.TestCase):
    def setUp(self):
        keadaan_awal()
        self.daftar = []
        tambah(self.daftar, "PRD001", "Minyak Goreng 1L", "Sembako", 15000, 50)
        tambah(self.daftar, "PRD002", "Gula Pasir 1kg", "Sembako", 14000, 30)
        kosongkan_undo()
        modul_riwayat.riwayat = RiwayatLinkedList()
        self.antrean = Queue()

    def masuk(self, *masukan):
        return jalankan(masuk_antrean, self.daftar, self.antrean, masukan=masukan)

    def layani(self, *masukan):
        return jalankan(layani_terdepan, self.daftar, self.antrean, masukan=masukan)

    def stok(self, kode):
        return next(p["stok"] for p in self.daftar if p["kode_produk"] == kode)

    def checkout(self):
        return [r for r in catatan() if r["aksi"] == "CHECKOUT"]


class TesQueueQ1(unittest.TestCase):
    def test_operasi_dan_antrean_kosong_aman(self):
        q = Queue()
        self.assertTrue(q.is_empty())
        self.assertIsNone(q.dequeue())
        self.assertIsNone(q.front())
        q.enqueue("a"); q.enqueue("b")
        self.assertEqual((q.front(), q.size()), ("a", 2))
        salinan = q.to_list()
        salinan.append("x")
        self.assertEqual(q.to_list(), ["a", "b"])
        self.assertEqual([q.dequeue(), q.dequeue()], ["a", "b"])


class TesMasukAntreanQ2(DasarAntrean):
    def test_sukses_pesan_nomor_posisi_dan_isi_elemen(self):
        teks = self.masuk("Rina", "PRD001", "2", "PRD002", "1", "selesai")
        self.assertIn("Pelanggan Rina masuk antrean dengan nomor 1. Posisi antrean: 1.", teks)
        teks = self.masuk("Sari", "PRD001", "5", "selesai")
        self.assertIn("Pelanggan Sari masuk antrean dengan nomor 2. Posisi antrean: 2.", teks)
        self.assertEqual(self.antrean.to_list()[0], {
            "no_antrean": 1, "nama_pelanggan": "Rina",
            "keranjang": [{"kode_produk": "PRD001", "jumlah": 2}, {"kode_produk": "PRD002", "jumlah": 1}]})

    def test_nama_kosong(self):
        self.assertIn("Nama pelanggan tidak boleh kosong.", self.masuk("  "))
        self.assertTrue(self.antrean.is_empty())

    def test_kode_tidak_ditemukan_item_diulang(self):
        teks = self.masuk("Tono", "XXX", "PRD002", "3", "selesai")
        self.assertIn("Produk dengan kode 'XXX' tidak ditemukan.", teks)
        self.assertEqual(self.antrean.front()["keranjang"], [{"kode_produk": "PRD002", "jumlah": 3}])

    def test_jumlah_tidak_valid(self):
        for salah in ("0", "-1", "abc", "1.5"):
            teks = self.masuk("Tono", "PRD002", salah, "PRD002", "3", "selesai")
            self.assertIn("Jumlah harus berupa angka bulat lebih dari 0.", teks)
            self.antrean.dequeue()

    def test_stok_tidak_cukup(self):
        teks = self.masuk("Tono", "PRD002", "40", "selesai")
        self.assertIn("Stok produk Gula Pasir 1kg tidak cukup (tersedia: 30).", teks)

    def test_produk_ganda_dalam_keranjang(self):
        teks = self.masuk("Tono", "PRD001", "1", "PRD001", "2", "selesai")
        self.assertIn("Produk Minyak Goreng 1L sudah ada di keranjang.", teks)
        self.assertEqual(self.antrean.front()["keranjang"], [{"kode_produk": "PRD001", "jumlah": 1}])

    def test_keranjang_kosong_tidak_masuk_dan_nomor_tidak_terpakai(self):
        teks = self.masuk("Tono", "selesai")
        self.assertIn("Keranjang tidak boleh kosong. Tambahkan minimal 1 produk.", teks)
        self.assertTrue(self.antrean.is_empty())
        self.assertIn("dengan nomor 1.", self.masuk("Tono", "PRD002", "3", "selesai"))

    def test_nomor_tidak_dipakai_ulang_walau_antrean_kosong(self):
        self.masuk("Rina", "PRD001", "1", "selesai")
        self.antrean.dequeue()
        self.assertIn("dengan nomor 2.", self.masuk("Sari", "PRD001", "1", "selesai"))


class TesLayaniQ3(DasarAntrean):
    def isi_tiga(self):
        self.masuk("A", "PRD001", "2", "PRD002", "1", "selesai")
        self.masuk("B", "PRD001", "5", "selesai")
        self.masuk("C", "PRD002", "3", "selesai")

    def test_a_fifo_stok_dan_total_memakai_harga_saat_dilayani(self):
        self.isi_tiga()
        jalankan(update_harga, self.daftar, masukan=["PRD001", "16000"])
        kosongkan_undo()
        teks_a = self.layani("y")
        self.assertIn("Checkout berhasil: pelanggan A (no. 1) dilayani. Total Rp 46.000", teks_a)
        self.layani("y"); self.layani("y")
        self.assertEqual((self.stok("PRD001"), self.stok("PRD002")), (50 - 2 - 5, 30 - 1 - 3))
        self.assertEqual([r["kode_produk"] for r in self.checkout()], ["PRD001", "PRD002", "PRD001", "PRD002"])

    def test_tampilan_sebelum_konfirmasi(self):
        self.isi_tiga()
        teks = self.layani("n")
        for isi in ("no. 1", "A", "Minyak Goreng 1L", "Gula Pasir 1kg", "15.000", "14.000", "44.000"):
            self.assertIn(isi, teks)

    def test_b_validasi_ulang_semua_atau_tidak_sama_sekali(self):
        self.masuk("Rina", "PRD001", "2", "PRD002", "10", "selesai")
        jalankan(update_stok, self.daftar, masukan=["PRD002", "5"])
        stok_x = self.stok("PRD001")
        teks = self.layani()
        self.assertIn("Pelanggan Rina (no. 1) tidak dapat dilayani: stok Gula Pasir 1kg tidak cukup "
                      "(diminta 10, tersedia 5). Pelanggan dikeluarkan dari antrean.", teks)
        self.assertEqual(self.stok("PRD001"), stok_x)
        self.assertEqual(self.checkout(), [])
        self.assertTrue(self.antrean.is_empty())

    def test_produk_sudah_tidak_ada(self):
        self.masuk("Rina", "PRD001", "2", "PRD002", "1", "selesai")
        jalankan(hapus_barang, self.daftar, masukan=["PRD002", "y"])
        teks = self.layani()
        self.assertIn("tidak dapat dilayani: produk PRD002 sudah tidak ada. Pelanggan dikeluarkan dari antrean.", teks)
        self.assertEqual(self.stok("PRD001"), 50)

    def test_c_jawab_n_pelanggan_tetap_terdepan(self):
        self.isi_tiga()
        teks = self.layani("n")
        self.assertIn("Pelayanan dibatalkan. Pelanggan A tetap berada di urutan terdepan.", teks)
        self.assertEqual((self.antrean.size(), self.antrean.front()["nama_pelanggan"]), (3, "A"))
        self.assertEqual((self.stok("PRD001"), self.stok("PRD002")), (50, 30))

    def test_jawaban_selain_y_n_diminta_ulang(self):
        self.isi_tiga()
        self.layani("x", "", "y")
        self.assertEqual(self.antrean.size(), 2)

    def test_d_checkout_mengosongkan_undo_dan_stok_tidak_melompat(self):
        self.masuk("Rina", "PRD001", "3", "selesai")
        jalankan(update_stok, self.daftar, masukan=["PRD001", "50"])
        self.assertEqual(stack_undo.size(), 1)
        self.layani("y")
        self.assertEqual(self.stok("PRD001"), 47)
        self.assertIn("Tidak ada aksi yang bisa dibatalkan.", jalankan(undo_terakhir, self.daftar))
        self.assertEqual(self.stok("PRD001"), 47)

    def test_q5_undo_tidak_dikosongkan_bila_batal_atau_gagal(self):
        self.masuk("Rina", "PRD001", "3", "selesai")
        jalankan(update_stok, self.daftar, masukan=["PRD002", "20"])
        self.layani("n")
        self.assertEqual(stack_undo.size(), 1)
        jalankan(update_stok, self.daftar, masukan=["PRD001", "1"])
        self.layani()  # gagal: stok kurang
        self.assertEqual(stack_undo.size(), 2)

    def test_q3_tidak_merekam_undo_dan_tidak_mencatat_ubah_stok(self):
        self.masuk("Rina", "PRD001", "3", "selesai")
        self.layani("y")
        self.assertTrue(stack_undo.is_empty())
        self.assertEqual([r["aksi"] for r in catatan()], ["CHECKOUT"])

    def test_q4_isi_catatan_checkout(self):
        self.masuk("Rina", "PRD001", "2", "PRD002", "1", "selesai")
        self.layani("y")
        satu, dua = self.checkout()
        self.assertEqual((satu["kode_produk"], satu["nama_produk"], satu["nilai_lama"], satu["nilai_baru"]),
                         ("PRD001", "Minyak Goreng 1L", "50", "48"))
        self.assertEqual((dua["kode_produk"], dua["nilai_lama"], dua["nilai_baru"]), ("PRD002", "30", "29"))
        self.assertEqual(satu["aksi_dibatalkan"], "-")
        self.assertIn("CHECKOUT 2", jalankan(tampilkan_riwayat))

    def test_e_antrean_kosong_tidak_crash_tanpa_catatan_baru(self):
        self.assertIn("Tidak ada pelanggan dalam antrean.", self.layani())
        self.assertIn("Antrean kosong.", jalankan(lihat_antrean, self.antrean))
        self.assertEqual(catatan(), [])

    def test_contoh_alur_lengkap_addendum_4(self):
        masuk_rina = self.masuk("Rina", "PRD001", "2", "PRD002", "1", "selesai")
        self.assertIn("nomor 1. Posisi antrean: 1.", masuk_rina)
        self.assertIn("nomor 2. Posisi antrean: 2.", self.masuk("Sari", "PRD001", "5", "selesai"))
        self.masuk("Tono", "PRD002", "40", "selesai")  # ditolak, nomor tidak terpakai
        self.assertIn("nomor 3. Posisi antrean: 3.", self.masuk("Tono", "PRD002", "3", "selesai"))
        self.assertIn("Total Rp 44.000", self.layani("y"))
        self.assertEqual((self.stok("PRD001"), self.stok("PRD002")), (48, 29))
        jalankan(update_stok, self.daftar, masukan=["PRD001", "4"])
        self.assertEqual(stack_undo.size(), 1)
        self.assertIn("tidak dapat dilayani: stok Minyak Goreng 1L tidak cukup (diminta 5, tersedia 4)", self.layani())
        self.assertEqual((stack_undo.size(), self.stok("PRD001")), (1, 4))
        self.assertIn("Total Rp 42.000", self.layani("y"))
        self.assertEqual(self.stok("PRD002"), 26)
        self.assertTrue(stack_undo.is_empty())
        self.assertIn("Tidak ada aksi yang bisa dibatalkan.", jalankan(undo_terakhir, self.daftar))
        self.assertEqual(self.stok("PRD001"), 4)
        self.assertIn("Tidak ada pelanggan dalam antrean.", self.layani())
        self.assertEqual([r["aksi"] for r in catatan()], ["CHECKOUT", "CHECKOUT", "UBAH_STOK", "CHECKOUT"])


class TesLihatAntreanQ6(DasarAntrean):
    def test_tabel_dan_terdepan_tanpa_mengubah_antrean(self):
        self.masuk("Rina", "PRD001", "2", "PRD002", "1", "selesai")
        self.masuk("Sari", "PRD001", "5", "selesai")
        sebelum = self.antrean.to_list()
        teks = jalankan(lihat_antrean, self.antrean)
        self.assertIn("Jumlah pelanggan menunggu: 2", teks)
        for kolom in ("Posisi", "No. Antrean", "Nama Pelanggan", "Jumlah Jenis Produk", "Total Unit"):
            self.assertIn(kolom, teks)
        self.assertRegex(teks, r"\| 1\s+\| 1\s+\| Rina\s+\| 2\s+\| 3\s+\|")
        self.assertRegex(teks, r"\| 2\s+\| 2\s+\| Sari\s+\| 1\s+\| 5\s+\|")
        self.assertIn("Terdepan: no. 1 Rina.", teks)
        self.assertEqual(self.antrean.to_list(), sebelum)

    def test_kosong(self):
        self.assertIn("Antrean kosong.", jalankan(lihat_antrean, self.antrean))


if __name__ == "__main__":
    unittest.main(verbosity=2)
