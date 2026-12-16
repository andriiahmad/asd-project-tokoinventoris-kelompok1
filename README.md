Toko Inventoris 

Proyek semester Algoritma dan Struktur Data, **Tema 1 / Tahap 1 (Array & Struct)**. Aplikasi ini membantu operator toko mengelola produk melalui Command Line Interface (CLI) Python menggunakan **Array of Struct** yang direpresentasikan sebagai satu `list of dict`. Tidak ada database atau penyimpanan file: data akan hilang saat aplikasi berhenti.

## Anggota kelompok dan pembagian tugas

| Anggota | NIM | Tanggung jawab |
|---|---|---|
| Andri Ahmad Iksan Ramadhani | 25083000012 | Anggota 1 — F1 Tambah Produk dan F2 Tampilkan Produk |
| Excel Bilqissiano | 25083000016 | Anggota 2 — F3 Cari Produk dan F6 Hapus Produk |
| Wijaya Eka Saputra | 25083000019 | Anggota 3 — F4 Update Stok, F5 Update Harga, integrasi CLI |

## Cara menjalankan

Persyaratan: **Python 3.8+** dan Git untuk mengunduh repository (tidak memerlukan `pip install`).

```bash
git clone https://github.com/andriiahmad/asd-project-tokoinventoris-kelompok1.git
cd asd-project-tokoinventoris-kelompok1
python main.py
```

Di Windows dapat memakai `py main.py` jika perintah `python` tidak tersedia. Jika repository sudah pernah di-clone, gunakan `git pull origin main` di folder proyek untuk memperbarui kode.

## Fitur Tahap 1

| Menu | Fitur | Deskripsi |
|---|---|---|
| 1 | F1 — Tambah Produk | Input `kode_produk`, `nama`, `kategori`, `harga`, `stok`. Kode unik dan wajib diinput operator. Validasi semua input. |
| 2 | F2 — Tampilkan Semua Produk | Tabel dengan kolom **No, Kode, Nama, Kategori, Harga, Stok**; pesan khusus jika data kosong. |
| 3 | F3 — Cari Produk | Pilih mode **kode** (exact match) atau **nama** (partial match); tampilkan detail dan jumlah hasil. |
| 4 | F4 — Update Stok | Ganti nilai stok produk berdasarkan kode; stok bilangan bulat dan tidak negatif. |
| 5 | F5 — Update Harga | Ganti harga produk berdasarkan kode; harga numerik lebih dari nol. |
| 6 | F6 — Hapus Produk | Cari berdasarkan kode, tampilkan nama, minta konfirmasi `y/n` sebelum menghapus. |
| 7 | R2 — Tampilkan Seluruh Riwayat | Tabel No, Waktu, Aksi, Kode, Nama Produk, Nilai Lama, Nilai Baru (lama ke baru) dan ringkasan jumlah per aksi, termasuk UNDO dan CHECKOUT. |
| 8 | R3 — Riwayat per Produk | Menelusuri riwayat dari head berdasarkan kode produk (produk yang sudah dihapus tetap bisa dicari); pesan bila tidak ada. |
| 9 | R4 — Riwayat Terbaru | Memvalidasi N (bilangan bulat lebih dari 0) dan menampilkan N catatan terbaru, dimulai dari tail lewat prev. |
| 10 | U3 — Undo Aksi Terakhir | Membatalkan aksi teratas pada Stack (LIFO): tambah, ubah stok, ubah harga, atau hapus. Pesan khusus jika Stack kosong. |
| 11 | U5 — Lihat Aksi Terakhir | Menampilkan jumlah aksi yang bisa dibatalkan dan aksi teratas tanpa membatalkannya (peek). |
| 12 | Q2 — Masuk Antrean Checkout | Input nama pelanggan dan item keranjang (kode produk dan jumlah, ketik `selesai` untuk mengakhiri). Validasi nama, kode, jumlah, stok, produk ganda, dan keranjang kosong; `no_antrean` naik otomatis. |
| 13 | Q3-Q5 — Layani Pelanggan Terdepan | Memeriksa semua item (harga dan stok terkini), meminta konfirmasi y/n, mengurangi stok, mencatat riwayat CHECKOUT per jenis produk, lalu mengosongkan Stack undo. Jawaban n membiarkan pelanggan tetap di depan. |
| 14 | Q6 — Lihat Antrean Checkout | Tabel Posisi, No. Antrean, Nama Pelanggan, Jumlah Jenis Produk, Total Unit, dan pelanggan terdepan. |
| 0 | Keluar | Mengakhiri aplikasi. |

### Struktur data

Setiap produk memiliki **lima nama atribut wajib** sebagaimana ditulis di brief halaman 5:

```python
produk = {
    "kode_produk": "PRD001",  # str, unik dan tidak kosong; format kode bebas
    "nama": "Minyak Goreng 1L",  # str, tidak kosong
    "kategori": "Sembako",    # str, tidak kosong
    "harga": 15000.0,         # float, > 0
    "stok": 50,              # int, >= 0
}

daftar_produk = [produk]     # list of dict
```

Kode produk **diinput manual**, bukan dibuat otomatis. Produk baru disimpan ke `daftar_produk` saat aplikasi dijalankan. Ketika program ditutup, data tidak tersimpan. Harga ditampilkan dalam rupiah, misalnya `Rp 15.000,00`; saat input harga, ketik angka saja, misalnya `15000` atau `15000.5`.

## Struktur file

```text
asd-project-tokoinventoris-kelompok1/
├── main.py
├── Fitur/
│   ├── produk.py                 # F1, F2, format tabel
│   ├── pencarian.py              # F3
│   ├── update.py                 # F4, F5
│   ├── penghapusan.py            # F6
│   ├── riwayat.py                # Doubly Linked List R1-R4 dan menu 7-9
│   ├── undo.py                   # Stack undo dan menu 10-11
│   └── antrean.py                # Queue Q1-Q6 (antrean checkout) dan menu 12-14
├── .gitignore
└── README.md
```

## Verifikasi manual

Jalankan `python main.py` (atau `python3 main.py` di Debian/Linux), lalu coba menu 1 sampai 6, lanjut menu 10 dan 11 (Undo), menu 12 sampai 14 (antrean checkout), dan terakhir 0 (keluar). Pastikan validasi input, pencarian kode/nama, pembaruan stok dan harga, konfirmasi penghapusan, serta pesan saat Stack atau antrean kosong bekerja sesuai brief. Saat menambah produk (menu 1), tekan `Ctrl+C` untuk membatalkan input tanpa menyimpan apa pun.

## Catatan untuk checkpoint UTS

- Nama repository saat ini: `asd-project-tokoinventoris-kelompok1`, mengikuti pola `asd-project-[tema]-[nama kelompok]`.
- Semua anggota harus berstatus collaborator dan memiliki commit dari akun GitHub masing-masing. Verifikasi melalui pengaturan repository dan daftar kontribusi.
- Riwayat commit asli harus menunjukkan progres bertahap; jangan memalsukan atau mengubah tanggal commit.
- Cakupan saat ini: enam fitur Array of Struct (F1-F6), Riwayat dengan Doubly Linked List (R1-R4), Undo dengan Stack (U1-U5), dan antrean checkout dengan Queue (Q1-Q6). Tree dan Sorting tidak dikerjakan (Addendum 4).
- Setiap checkout yang berhasil (menu 13) sengaja mengosongkan Stack undo, sehingga aksi sebelumnya tidak bisa dibatalkan lagi (titik final transaksi).
