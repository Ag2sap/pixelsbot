# PixelsBot Modern — Tujuan dan Rencana Implementasi HG680P

> Dokumen ini adalah arah pengembangan fork ini. Implementasi harus mengikuti kondisi Linux pada HG680P, bukan asumsi Windows dari proyek asal.

## 1. Tujuan proyek

Memodernisasi PixelsBot menjadi aplikasi Linux yang ringan dan modular, dengan HG680P (Armbian, Amlogic S905X) sebagai mesin target.

Target fungsional:
- Mendukung alur **personal farm** dan **public farm** melalui profil yang terpisah.
- Mengenali kondisi lahan/tanaman dari tampilan game menggunakan computer vision ringan.
- Menyediakan dashboard lokal untuk melihat status, hasil pengamatan, dan rekomendasi tindakan.
- Dibangun bertahap: mulai dari observasi dan dry-run, lalu evaluasi tindakan yang diizinkan sebelum mengaktifkan otomasi.
- Menjaga agar aplikasi dapat dijalankan, dihentikan, dan dipelihara secara mandiri tanpa mengganggu sistem HG680P.

## 2. Mesin dan batasan platform

Target utama:
- Perangkat: HG680P / platform Amlogic S905X.
- OS: Armbian Linux (basis Ubuntu Noble).
- Desktop/display: X11; konfigurasi runtime yang pernah digunakan: `DISPLAY=:0`, `XAUTHORITY=/home/roxy/.Xauthority`, `XDG_RUNTIME_DIR=/run/user/1000`.
- Tampilan uji: RCA `Composite-1`, 720×576i. Deteksi layar dan area game harus dikalibrasi saat runtime; jangan menganggap resolusi ini selalu aktif.

Batasan wajib:
- **Jangan mengubah** kernel, driver, Xorg, Openbox, LauncherTV, Kodi, audio, konfigurasi display, atau safe-area HG680P sebagai bagian dari proyek ini.
- Jangan memasang dependensi berat seperti PyTorch atau YOLO pada tahap awal.
- Jangan memakai atau mengubah shared virtualenv milik aplikasi lain. Buat virtualenv khusus proyek.
- Hindari root service, helper dengan sudo luas, dan daemon permanen. Jalankan sebagai user biasa; deployment service hanya jika diminta dan disetujui secara eksplisit.
- Semua lokasi penyimpanan dan cache proyek harus berada di direktori proyek atau direktori data khusus yang disepakati.

## 3. Arsitektur sasaran

Desain modular, local-first, CPU-friendly:

- **Capture** — mengambil screenshot melalui MSS pada sesi X11 aktif; mendukung pemilihan monitor dan region.
- **Vision** — OpenCV template matching untuk mendeteksi keadaan plot/tanaman. Template dan confidence threshold dapat dikonfigurasi.
- **Farm profiles** — konfigurasi terpisah untuk `personal` dan `public`; setiap profil dapat menentukan area, peta, dan aturan yang sudah diverifikasi.
- **Planner** — menerjemahkan hasil deteksi menjadi status dan rekomendasi, bukan langsung mengeksekusi input.
- **Storage** — SQLite untuk riwayat observasi, hasil deteksi, dan status sesi.
- **Dashboard** — Flask lokal, default hanya bind ke `127.0.0.1`; menampilkan status, profil aktif, resolusi, hasil scan, dan riwayat.
- **Input adapter (fase lanjutan)** — tetap nonaktif pada fase awal. Jika kelak diaktifkan, gunakan adapter X11 yang terpisah dan dapat dinonaktifkan; tidak boleh mengirim input tanpa persetujuan konfigurasi yang jelas.

Struktur direktori yang disarankan:

```text
app/
  vision/       # capture dan deteksi
  farming/      # profil dan planner
  control/      # adapter input, nonaktif secara default
  storage/      # SQLite
  dashboard/    # antarmuka lokal
config/
  settings.example.yaml
  personal.yaml
  public.yaml
assets/
  templates/
data/
tests/
docs/
```

## 4. Cakupan personal farm dan public farm

### Personal farm
- Mengamati lahan milik akun/pemain yang menjalankan aplikasi.
- Menyimpan konfigurasi area dan template secara terpisah.
- Menyediakan ringkasan plot kosong, tanaman tumbuh, siap panen, kering, atau kondisi lain yang benar-benar terdeteksi.

### Public farm
- Profil terpisah dari personal farm; jangan memakai koordinat atau asumsi lahan personal.
- Hanya mengamati dan menyarankan tindakan pada plot yang memang tersedia dan boleh digunakan oleh pemain.
- Jangan mengasumsikan plot publik selalu kosong, dapat diakses, atau boleh diproses otomatis.
- Perlu verifikasi manual terhadap aturan game dan perilaku public farm sebelum fitur tindakan dipertimbangkan.

## 5. Tahapan implementasi

### Tahap 0 — Audit dan baseline
- Audit kode fork dan dependensi proyek asal.
- Identifikasi bagian yang terikat Windows, API lama, atau asumsi resolusi tetap.
- Dokumentasikan versi Python, sesi X11, resolusi, dan batas CPU/RAM HG680P.
- Jangan mengubah sistem operasi atau konfigurasi desktop.

### Tahap 1 — Observer (prioritas pertama)
- Siapkan Python virtualenv khusus proyek.
- Implementasikan capture screenshot dan pemilihan region.
- Implementasikan template matching CPU-only.
- Sediakan profil personal/public, dashboard lokal, dan penyimpanan SQLite.
- Jalankan dalam mode **observe-only**: tidak ada klik, keyboard, gerakan karakter, atau aksi game otomatis.

### Tahap 2 — Kalibrasi dan validasi
- Kumpulkan screenshot contoh dari personal farm dan public farm secara terpisah.
- Buat template dari screenshot yang benar-benar diberikan/diambil pada perangkat target.
- Uji false positive/false negative, confidence threshold, dan stabilitas pada 720×576i.
- Validasi rekomendasi planner secara manual sebelum menambah kemampuan lain.

### Tahap 3 — Perencanaan tindakan terbatas
- Tinjau ketentuan Pixels.xyz dan batas otomasi yang diizinkan.
- Definisikan tindakan yang diizinkan, prasyarat, batas area, cooldown, dan mekanisme stop.
- Implementasikan dry-run terlebih dahulu agar rencana tindakan dapat ditinjau tanpa mengirim input.

### Tahap 4 — Input adapter (hanya setelah persetujuan)
- Pisahkan input adapter dari vision dan planner.
- X11 input hanya boleh diaktifkan secara eksplisit oleh pengguna.
- Sediakan tombol stop dan fail-safe; hentikan proses jika window, resolusi, atau target tidak cocok.
- Jangan mengimplementasikan randomisasi klik, penyamaran otomasi, atau teknik untuk menghindari deteksi/penegakan aturan game.
- Jangan mengaktifkan otomasi public farm sebelum akses dan aturan penggunaan plot dipastikan.

### Tahap 5 — Optimasi dan deployment
- Ukur CPU, RAM, latensi capture, dan kestabilan sesi panjang di HG680P.
- Optimalkan frekuensi scan dan ukuran region berdasarkan hasil pengukuran.
- Jalankan sebagai proses user biasa. Autostart atau systemd user service hanya setelah diminta dan disetujui.

## 6. Kriteria penerimaan

- Aplikasi berjalan di Armbian HG680P dengan virtualenv mandiri.
- Tidak mengubah komponen sistem HG680P yang dikecualikan pada bagian 2.
- Dashboard hanya dapat diakses lokal secara default.
- Profil personal dan public tidak saling mencampur konfigurasi.
- Hasil deteksi menyertakan confidence dan koordinat/region agar dapat diperiksa.
- Riwayat observasi tersimpan dan dapat dibaca kembali.
- Observe-only dan dry-run tidak mengirim input ke game.
- Tes unit untuk planner, konfigurasi, dan penyimpanan lulus.
- Penggunaan CPU/RAM diukur pada perangkat target sebelum fitur lanjutan diterima.

## 7. Keputusan desain dan non-goals

- Prioritas adalah kompatibilitas Linux HG680P dan kestabilan, bukan mengejar fitur bot Windows lama satu per satu.
- Tidak mengasumsikan endpoint/API internal Pixels.xyz tersedia atau boleh digunakan.
- Tidak melakukan reverse engineering untuk melewati proteksi, anti-cheat, atau mekanisme pembatasan platform.
- Tidak menjanjikan farming tanpa batas atau operasi unattended.
- Tidak menyertakan kredensial, token, cookie, atau data akun di repository.
- Tidak melakukan perubahan pada sistem HG680P tanpa persetujuan eksplisit.

## 8. Status awal

- [x] Target mesin ditetapkan: HG680P / Armbian Linux.
- [x] Cakupan ditetapkan: personal farm dan public farm.
- [x] Arsitektur awal dan tahapan kerja ditetapkan.
- [ ] Audit kode fork dan dependensi.
- [ ] Implementasi observer.
- [ ] Pengumpulan screenshot dan kalibrasi template.
- [ ] Validasi performa pada HG680P.
- [ ] Tinjauan aturan game dan keputusan mengenai input adapter.

**Prioritas berikutnya:** selesaikan Tahap 0, kemudian implementasikan Tahap 1. Jangan mulai dengan otomasi klik.
