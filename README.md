# Virtual Painter

Virtual Painter adalah sebuah aplikasi menggambar interaktif berbasis Python yang memanfaatkan **OpenCV** dan **MediaPipe Hand Tracking**. Dengan aplikasi ini, Anda dapat menggambar langsung di udara menggunakan gerakan jari di depan webcam tanpa memerlukan mouse ataupun hardware tambahan lainnya.

---

## 🌟 Fitur Utama

- **Real-Time Webcam Feed**: Menangkap dan memproses umpan kamera secara real-time dengan efek cermin (horizontal flip) untuk pengalaman kontrol yang alami.
- **Hand Landmark Detection**: Pendeteksian sendi dan posisi tangan presisi tinggi menggunakan model AI MediaPipe Hands.
- **Transparent Drawing Canvas Overlay**: Canvas menggambar digabungkan secara transparan di atas kamera sehingga coretan kuas terlihat menyatu secara natural.
- **Gesture Control**:
  - **Mode Menggambar (Drawing Mode)**: Rentangkan **Jari Telunjuk** saja untuk mulai menggambar coretan kuas di layar.
  - **Mode Memilih Menu (Selection Mode)**: Rentangkan **Jari Telunjuk + Jari Tengah** untuk menavigasi menu toolbar di bagian atas layar guna mengubah warna, memilih penghapus (eraser), atau menghapus seluruh layar.
- **Interactive Top Toolbar**:
  - **Warna Merah (RED)**
  - **Warna Hijau (GREEN)**
  - **Warna Biru (BLUE)**
  - **Warna Hitam (BLACK)**
  - **Penghapus (ERASER)**: Menghapus coretan kuas secara presisi.
  - **Hapus Canvas (CLEAR)**: Menghapus seluruh canvas seketika.
- **Status Dashboard**: Panel informasi semi-transparan di bagian bawah yang menampilkan mode aktif saat ini, warna kuas yang terpilih, dan ukuran brush size.
- **Dukungan Keyboard Shortcuts**:
  - `+` atau `=` : Memperbesar ukuran kuas (brush size).
  - `-` atau `_` : Memperkecil ukuran kuas (brush size).
  - `C` atau `c` : Menghapus seluruh canvas.
  - `S` atau `s` : Menyimpan gambar hasil coretan ke folder `drawings/` (dalam bentuk gambar bersih berlatar belakang putih).
  - `ESC` : Keluar dari aplikasi.

---

## 📁 Struktur Project

Struktur folder project Virtual Painter dirancang minimalis dan modular:

```text
virtual-painter/
├── main.py              # Mengatur loop webcam, input keyboard, dan integrasi modul
├── hand_detector.py     # Mengatur deteksi tangan dan kalkulasi gestur jari MediaPipe
├── drawing.py           # Mengatur canvas gambar, toolbar UI, status panel, blending, dan penyimpanan file
├── requirements.txt     # Daftar dependency library Python
├── README.md            # Panduan dokumentasi project (file ini)
├── .gitignore           # File konfigurasi Git ignore
└── drawings/            # Folder tujuan penyimpanan hasil lukisan
```

---

## 🛠️ Instalasi & Cara Menjalankan

Ikuti langkah-langkah berikut untuk menjalankan project Virtual Painter di komputer Anda:

### 1. Prasyarat
Pastikan komputer Anda sudah terpasang **Python** (versi 3.8 - 3.11 direkomendasikan) dan memiliki webcam yang berfungsi baik.

### 2. Kloning / Unduh Repositori
Masuk ke direktori project Anda:
```bash
cd virtual-painter
```

### 3. Pasang Dependency
Gunakan file `requirements.txt` untuk memasang pustaka OpenCV, MediaPipe, dan NumPy:
```bash
pip install -r requirements.txt
```

### 4. Jalankan Aplikasi
Jalankan file utama python untuk memulai:
```bash
python main.py
```

---

## 🎨 Panduan Penggunaan & Gestur

1. **Memilih Alat/Warna (Mode Menu)**:
   - Angkat **Jari Telunjuk** dan **Jari Tengah** secara bersamaan.
   - Posisikan kursor lingkaran kuning di antara kedua jari ke atas menu toolbar (pada area Red, Green, Blue, Black, Eraser, atau Clear).
   - Menu yang Anda arahkan akan langsung terpilih dengan highlight border berwarna kuning/cyan di sekeliling tombol.

2. **Mulai Menggambar (Mode Menggambar)**:
   - Angkat **hanya Jari Telunjuk** (turunkan atau kepalkan jari-jari lainnya).
   - Gerakkan jari telunjuk Anda di area menggambar (di bawah toolbar). Kuas akan otomatis menggambar mengikuti ujung jari Anda.

3. **Menghapus Coretan**:
   - Masuk ke Mode Menu (dua jari terangkat) lalu hover/arahkan jari Anda ke tombol **ERASER** pada toolbar.
   - Kembali ke Mode Menggambar (hanya telunjuk terangkat), lalu gerakkan jari telunjuk Anda di atas garis gambar yang ingin dihapus.

4. **Menyesuaikan Ukuran Kuas**:
   - Sambil menggambar atau memilih, Anda dapat menekan tombol `+` pada keyboard untuk memperbesar brush size, atau tombol `-` untuk memperkecilnya.

5. **Menyimpan Gambar**:
   - Tekan tombol `S` pada keyboard Anda.
   - Aplikasi akan menggabungkan lukisan Anda ke dalam kanvas bersih berwarna putih dan menyimpannya di dalam folder `drawings/` dengan format file `drawing_YYYYMMDD_HHMMSS.png`.
