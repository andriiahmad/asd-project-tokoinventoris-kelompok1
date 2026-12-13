class RiwayatNode:
    """Node Doubly Linked List yang menyimpan satu aksi riwayat."""

    def __init__(self, aksi, produk, nilai_lama, nilai_baru):
        self.data = {
            "aksi": aksi,
            "produk": produk.copy() if isinstance(produk, dict) else produk,
            "nilai_lama": nilai_lama,
            "nilai_baru": nilai_baru,
        }
        self.prev = None
        self.next = None


class RiwayatLinkedList:
    """Doubly Linked List dengan pointer head dan tail."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def append(self, aksi, produk, nilai_lama, nilai_baru):
        node = RiwayatNode(aksi, produk, nilai_lama, nilai_baru)
        if self.tail is None:
            self.head = node
            self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        self._size += 1
        return node

    def to_list(self):
        hasil = []
        node = self.head
        while node is not None:
            hasil.append(node.data.copy())
            node = node.next
        return hasil

    def size(self):
        return self._size


riwayat = RiwayatLinkedList()


def catat_riwayat(aksi, produk, nilai_lama, nilai_baru):
    """R1: Catat satu aksi ke Doubly Linked List riwayat."""
    return riwayat.append(aksi, produk, nilai_lama, nilai_baru)


def _tabel_riwayat(baris):
    if not baris:
        print("Belum ada riwayat.")
        return

    judul = ["No", "Aksi", "Kode", "Nama", "Nilai Lama", "Nilai Baru"]
    data = []
    for nomor, item in enumerate(baris, start=1):
        produk = item["produk"]
        if isinstance(produk, dict):
            kode = produk.get("kode_produk", "-")
            nama = produk.get("nama", "-")
        elif isinstance(produk, str):
            kode = produk
            nama = "-"
        else:
            kode = "-"
            nama = "-"
        data.append([
            str(nomor),
            str(item["aksi"]),
            str(kode),
            str(nama),
            str(item["nilai_lama"]),
            str(item["nilai_baru"]),
        ])

    lebar = [max(len(judul[i]), *(len(row[i]) for row in data)) for i in range(len(judul))]
    garis = "+" + "+".join("-" * (nilai + 2) for nilai in lebar) + "+"
    print(garis)
    print("|" + "|".join(f" {judul[i]:<{lebar[i]}} " for i in range(len(judul))) + "|")
    print(garis)
    for row in data:
        print("|" + "|".join(f" {row[i]:<{lebar[i]}} " for i in range(len(judul))) + "|")
    print(garis)


def tampilkan_riwayat():
    """R2: Tampilkan seluruh riwayat beserta ringkasan jumlah per aksi."""
    semua = riwayat.to_list()
    if not semua:
        print("Belum ada riwayat.")
        return

    _tabel_riwayat(semua)
    ringkasan = {}
    for item in semua:
        aksi = item["aksi"]
        ringkasan[aksi] = ringkasan.get(aksi, 0) + 1
    print("Ringkasan per aksi:")
    for aksi, jumlah in ringkasan.items():
        print(f"- {aksi}: {jumlah}")


def tampilkan_riwayat_produk():
    """R3: Cari dan tampilkan riwayat untuk satu kode produk."""
    kode = input("Masukkan kode produk: ").strip()
    if not kode:
        print("Kode produk tidak boleh kosong.")
        return

    ditemukan = []
    for item in riwayat.to_list():
        produk = item["produk"]
        kode_produk = produk.get("kode_produk") if isinstance(produk, dict) else produk
        if isinstance(kode_produk, str) and kode_produk.casefold() == kode.casefold():
            ditemukan.append(item)

    if not ditemukan:
        print(f"Riwayat untuk produk '{kode}' tidak ditemukan.")
        return
    print(f"Ditemukan {len(ditemukan)} riwayat untuk produk '{kode}'.")
    _tabel_riwayat(ditemukan)


def tampilkan_riwayat_terbaru():
    """R4: Tampilkan N catatan terbaru, dimulai dari yang paling baru."""
    try:
        jumlah = int(input("Jumlah riwayat terbaru (N): ").strip())
        if jumlah <= 0:
            print("N harus lebih dari 0.")
            return
    except ValueError:
        print("N harus berupa bilangan bulat.")
        return

    semua = riwayat.to_list()
    if not semua:
        print("Belum ada riwayat.")
        return
    terbaru = list(reversed(semua[-jumlah:]))
    print(f"{min(jumlah, len(semua))} riwayat terbaru:")
    _tabel_riwayat(terbaru)


# Alias agar nama fitur mudah dipanggil dari modul lain atau pengujian.
tampilkan_seluruh_riwayat = tampilkan_riwayat
riwayat_per_produk = tampilkan_riwayat_produk
tampilkan_riwayat_per_produk = tampilkan_riwayat_produk
tampilkan_n_terbaru = tampilkan_riwayat_terbaru
