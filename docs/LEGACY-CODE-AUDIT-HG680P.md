# Audit Kode PixelsBot Lama — Target HG680P

Tanggal audit: 2026-12-25  
Repository: `Ag2sap/pixelsbot`  
Branch yang diperiksa: `main`

## Ringkasan

Kode saat ini adalah bot desktop berbasis PyAutoGUI. Ia mencari template PNG pada layar, lalu mengirim klik dan tombol untuk menjalankan siklus farming. Arsitektur ini tidak cocok dipindahkan langsung ke HG680P Armbian karena capture, input, dependensi, dan alur kerjanya tercampur.

**Keputusan:** pertahankan repository dan aset template lama sebagai referensi; bangun aplikasi modern secara modular. Tahap pertama implementasi tetap observe-only dan tidak mengirim input game.

## Temuan kode

### `player.py`
- Mengimpor `pyautogui` untuk capture/pencarian template dan input mouse/keyboard.
- Memuat konfigurasi melalui `python-dotenv` dari `config.txt`.
- Menggunakan `locateCenterOnScreen` dan `locateAllOnScreen` dengan OpenCV confidence.
- Menggabungkan deteksi, navigasi avatar, klik, jeda, dan farming dalam satu class.
- Mengasumsikan template tersedia pada path relatif `./sample/`.
- Beberapa operasi mengasumsikan target selalu ditemukan; misalnya pemindahan mouse ke posisi chat dapat menerima posisi kosong.
- Fungsi `wait` memakai rentang acak, sedangkan koordinat klik juga digeser secara acak. Mekanisme randomisasi klik tidak akan dipindahkan ke versi modern.

### `pixelsbot.py` dan `fertilize.py`
- Menjalankan loop tanpa batas dan memanggil aksi game langsung.
- Menangkap exception secara umum lalu menghentikan loop tanpa mekanisme status atau pemulihan yang jelas.
- Tidak menyediakan mode observasi, dry-run, dashboard, penyimpanan riwayat, atau tombol stop terpisah.

### Dependensi
`requirements.txt` berisi:
- `PyAutoGUI`
- `opencv-python`
- `Pillow`
- `python-dotenv`
- `keyboard`
- `pypiwin32` dan `pywin32`

Dua paket Windows tersebut tidak boleh menjadi dependensi Linux. PyAutoGUI juga tidak akan menjadi fondasi arsitektur baru; capture dan input dipisahkan. Untuk observer, gunakan capture X11 yang ringan dan OpenCV CPU-only.

## Temuan aset template

Folder `sample.default/` memiliki template umum seperti avatar, chat, dry, empty, fertilize, scissor, warp, dan water. Subfolder tanaman mencakup carrot, popberry, butterberry, grainbow, dan gold.

Aset tersebut berguna sebagai referensi awal, tetapi belum boleh dianggap siap dipakai pada HG680P:
- Belum diverifikasi terhadap screenshot aktual game pada perangkat target.
- Belum diketahui kecocokan skala, resolusi, area tampilan, dan versi UI game.
- Beberapa nama tahap pertumbuhan berbeda antarjenis tanaman.
- Template avatar dan elemen UI dapat berubah ketika skala atau tata letak game berubah.

Template lama harus melalui validasi visual dan pengujian false-positive/false-negative sebelum dimasukkan ke profil modern.

## CI dan kualitas proyek

Workflow GitHub Actions lama memasang seluruh `requirements.txt`, menjalankan flake8, dan pytest pada Python 3.9–3.11. Karena requirements memuat paket Windows, workflow ini perlu disesuaikan ketika fondasi Linux modern dibuat. Belum ada bukti dari audit ini bahwa test suite lama mencakup perilaku farming secara memadai.

## Keputusan arsitektur

1. Jangan menjalankan `pixelsbot.py` atau `fertilize.py` pada HG680P.
2. Jangan porting class `Player` sebagai satu unit.
3. Pisahkan capture, vision, profile, planner, storage, dan dashboard.
4. Gunakan Python 3 dan virtualenv khusus proyek.
5. Mulai dengan observer: screenshot, deteksi, confidence, koordinat, log SQLite, dan dashboard lokal.
6. Nonaktifkan seluruh input mouse/keyboard pada fase observer dan dry-run.
7. Jangan mengubah kernel, driver, Xorg, Openbox, LauncherTV, Kodi, audio, display, atau safe-area HG680P.

## Status Tahap 0

- [x] Inventarisasi file inti dan dependensi.
- [x] Audit alur deteksi dan input.
- [x] Inventarisasi folder template.
- [x] Periksa workflow CI.
- [x] Tentukan strategi reuse vs rebuild.
- [ ] Validasi aturan penggunaan game sebelum mempertimbangkan input adapter.
- [ ] Implementasi observer pada branch pengembangan terpisah.
