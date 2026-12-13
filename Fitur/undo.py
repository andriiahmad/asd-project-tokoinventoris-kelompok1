class Stack:
    def __init__(self):
        self._data = []

    def push(self, item):
        self._data.append(item)

    def pop(self):
        """Ambil item teratas; None jika kosong."""
        return self._data.pop() if self._data else None

    def peek(self):
        """Lihat item teratas tanpa mengeluarkan; None jika kosong."""
        return self._data[-1] if self._data else None

    def is_empty(self):
        return not self._data

    def size(self):
        return len(self._data)


# Satu stack undo untuk seluruh program. Modul lain hanya memakai lima operasi Stack.
stack_undo = Stack()


def rekam_undo(aksi, kode_produk, data_pulih, posisi=None):
    """Rekam satu aksi yang berhasil; dipanggil dari F1, F4, F5, F6."""
    entri = {"aksi": aksi, "kode_produk": kode_produk, "data_pulih": data_pulih}
    if posisi is not None:
        entri["posisi"] = posisi
    stack_undo.push(entri)


def kosongkan_undo():
    """Kosongkan stack undo (dipakai checkout Tahap 4)."""
    while not stack_undo.is_empty():
        stack_undo.pop()


def undo_terakhir(daftar_produk):
    """U3: batalkan aksi teratas. Pakai fungsi inti, bukan F1/F4/F5/F6, supaya tidak merekam entri baru."""
    # Import di dalam fungsi: produk.py sudah meng-import undo.py (hindari import melingkar).
    from Fitur.penghapusan import hapus_produk
    from Fitur.produk import format_rupiah
    from Fitur.update import ubah_harga, ubah_stok

    if stack_undo.is_empty():
        print("Tidak ada aksi yang bisa dibatalkan.")
        return
    entri = stack_undo.pop()
    aksi, kode, pulih = entri["aksi"], entri["kode_produk"], entri["data_pulih"]
    from Fitur.riwayat import catat_riwayat
    if aksi == "TAMBAH":
        produk, _ = hapus_produk(daftar_produk, kode)
        print(f"Undo berhasil: penambahan produk {produk['nama']} dibatalkan.")
        catat_riwayat("UNDO", {"kode_produk": kode, "nama": produk["nama"]}, produk["nama"], "-")
    elif aksi == "UBAH_STOK":
        produk, stok_sekarang = ubah_stok(daftar_produk, kode, pulih)
        print(f"Undo berhasil: stok produk {produk['nama']} dikembalikan dari {stok_sekarang} menjadi {pulih}.")
        catat_riwayat("UNDO", {"kode_produk": kode, "nama": produk["nama"]}, stok_sekarang, pulih)
    elif aksi == "UBAH_HARGA":
        produk, harga_sekarang = ubah_harga(daftar_produk, kode, pulih)
        print(f"Undo berhasil: harga produk {produk['nama']} dikembalikan dari "
              f"{format_rupiah(harga_sekarang)} menjadi {format_rupiah(pulih)}.")
        catat_riwayat("UNDO", {"kode_produk": kode, "nama": produk["nama"]}, harga_sekarang, pulih)
    elif aksi == "HAPUS":
        daftar_produk.insert(entri["posisi"], pulih)  # kembali ke posisi semula
        print(f"Undo berhasil: produk {pulih['nama']} dikembalikan ke daftar.")
        catat_riwayat("UNDO", pulih, "-", pulih["nama"])


def lihat_aksi_terakhir():
    """U5: tampilkan jumlah dan aksi teratas tanpa membatalkannya (pakai peek)."""
    from Fitur.produk import format_rupiah

    if stack_undo.is_empty():
        print("Tidak ada aksi yang bisa dibatalkan.")
        return
    entri = stack_undo.peek()
    aksi, kode, pulih = entri["aksi"], entri["kode_produk"], entri["data_pulih"]
    detail = ""
    if aksi == "UBAH_STOK":
        detail = f" (stok lama: {pulih})"
    elif aksi == "UBAH_HARGA":
        detail = f" (harga lama: {format_rupiah(pulih)})"
    elif aksi == "HAPUS":
        detail = f" (nama: {pulih['nama']})"
    print(f"Aksi yang bisa dibatalkan: {stack_undo.size()}")
    print(f"Aksi terakhir: {aksi} produk {kode}{detail}")
