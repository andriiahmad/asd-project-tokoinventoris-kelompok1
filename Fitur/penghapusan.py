from Fitur.produk import cari_kode_produk
from Fitur.undo import rekam_undo
from Fitur.riwayat import catat_riwayat


def hapus_produk(daftar_produk, kode_produk):
    produk = cari_kode_produk(daftar_produk, kode_produk)
    if produk is None:
        return None
    posisi = daftar_produk.index(produk)
    del daftar_produk[posisi]
    return produk, posisi


def hapus_barang(daftar_produk):
    kode = input("Masukkan kode produk yang akan dihapus: ").strip()
    if not kode:
        print("Kode produk tidak boleh kosong.")
        return
    produk = cari_kode_produk(daftar_produk, kode)
    if produk is None:
        print(f"Produk dengan kode '{kode}' tidak ditemukan.")
        return
    print(f"Produk yang akan dihapus: {produk['nama']} ({produk['kode_produk']})")
    konfirmasi = input("Yakin ingin menghapus? (y/n): ").strip().casefold()
    if konfirmasi != "y":
        print("Penghapusan dibatalkan.")
        return
    _, posisi = hapus_produk(daftar_produk, kode)
    rekam_undo("HAPUS", produk["kode_produk"], produk.copy(), posisi)
    catat_riwayat("HAPUS", produk, produk["nama"], "-")
    print(f"Produk {produk['nama']} berhasil dihapus dari sistem.")
