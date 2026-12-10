# Pembaruan Laporan Teknis Celoteh — Versi 4

**Tanggal:** 10 Desember 2026  
**Basis sebelumnya:** `docs/laporan/Laporan_Celoteh (1).pdf` (Versi 3, 8 Desember 2026)  
**Catatan format:** Berkas `Laporan_Celoteh (1).pdf` adalah PDF hasil render Chromium tanpa berkas sumber HTML/DOCX di repositori, sehingga seluruh pembaruan progres dicatat di dokumen ini agar siap digabungkan ke naskah laporan sebelum ekspor PDF ulang.

---

## Pembaruan Bagian 1: Ringkasan

Dibanding Versi 3, ukuran kode pada `celoteh.py` dan folder `modul/` (termasuk `modul/narator.py` yang tidak aktif) menjadi **2.657 baris** dengan **124 fungsi** (termasuk fungsi bersarang).

**Yang berubah sejak Versi 3:**

- **Tata letak `wide` 2 kolom:** halaman cerita dan flashcard dipecah menjadi 2 kolom desktop `[1.6, 1]` (panggung gambar + narator di kiri, kontrol suara/mikrofon/umpan balik di kanan), disertai blok kredit pembuat di beranda (`halaman_beranda()`).
- **Narator video 1:1:** klip `1280×720` dipotong persegi di tengah oleh `aset/narator/narator-video.js` ke canvas `360×360` dan ditampilkan `180×180` di bawah panel gambar. Tinggi komponen speaker dan mikrofon dinaikkan dari `230` ke `275` px agar bilah progres tidak memunculkan scrollbar.
- **Alur flashcard (Hewan & Buah):** narator dan gelembung dipindahkan ke bawah panel kartu; tahap `kenal` otomatis berlanjut ke `ucap` setelah audio selesai dengan tombol lewati `"Aku siap menjawab"`; kata besar (`.kata-besar`) disembunyikan di awal tahap `ucap` dan baru muncul bila anak salah menjawab (`percobaan > 0`).
- **Hapus duplikat pesan hasil:** `kartu_balasan()` dihapus pada tahap `hasil` (cerita maupun flashcard); pesan umpan balik hanya tampil di gelembung narator dengan warna status (`.gelembung.benar/hampir/salah/kunci/ulang`).
- **Backsound & pengaturan audio:** 5 trek MP3 terpangkas di `static/backsound/`, pemutar persisten di `window.__celotehBgm` dengan *ducking* 35% saat narator berbicara dan auto-mute saat mikrofon aktif, serta menu pop-up **`🔊 Audio`** di kanan atas untuk volume backsound, volume narator, dan pilihan suara (`Piper`, `Gadis`, `Ardi`, `Google TTS`).
- **Pengujian:** 49 uji unit bertambah menjadi **52 uji unit (52 lulus)** lewat `python pengujian/uji_sistem.py`.

---

## Pembaruan Bagian 4: Korpus dan Struktur Berkas

Tambahan berkas baru sejak Versi 3:

| Berkas | Isi |
|---|---|
| `modul/backsound.py` | Menentukan lagu latar per tahap (`utama` / `hitung_mundur`) dan memanggil komponen `pemutar_backsound`. |
| `aset/backsound-pemutar/` | Komponen HTML/CSS/JS pemutar backsound & SFX persisten (`window.__celotehBgm`) dengan auto-mute mikrofon. |
| `static/backsound/` | Lima berkas MP3 terpangkas (`utama.mp3` 45 dtk, `hitung_mundur.mp3` 10 dtk, `mulai.mp3` 3,2 dtk, `berhasil.mp3` 2,4 dtk, `gagal.mp3` 2,1 dtk). |
| `docs/penjelasan-fitur.md` | Dokumentasi seluruh fitur beserta penggalan kode aktual dari setiap modul. |

---

## Pembaruan Bagian 7: Penilaian Kartu Kata (Hewan dan Buah)

1. Tahap **Kenal** (`tahap_kenal`): kartu berada di atas narator; gelembung narator menampilkan `kartu["kalimat"]` agar selaras dengan audio TTS; selesai bicara langsung memanggil `ke_ucap(); st.rerun()` (anak juga bisa menekan `"Aku siap menjawab"`).
2. Tahap **Ucap** (`tahap_ucap`): teks kata (`.kata-besar`) disembunyikan selama `percobaan == 0` agar anak menebak dari gambar/suara, dan dimunculkan setelah jawaban salah (`percobaan > 0`).

---

## Pembaruan Bagian 8: Suara, Mikrofon, Narator, dan Backsound

- **8.1 Pilihan Suara (`PILIHAN_SUARA`):** `modul/konfigurasi.py` menetapkan `SUARA_BAWAAN = "piper"` dengan opsi `"piper"`, `"id-ID-GadisNeural"`, `"id-ID-ArdiNeural"`, dan `"gtts"`. `buat_suara()` mencoba mesin terpilih terlebih dahulu lalu fallback berurutan hingga `pyttsx3`.
- **8.2 Komponen Backsound (`pemutar_backsound`):** berkomunikasi dengan `speaker.js` dan `mikrofon.js` melalui `CustomEvent("celoteh-audio")`. Ketika mikrofon masuk proses rekam, backsound dan SFX di-mute otomatis; ketika narator memutar suara, volume backsound turun menjadi `35%`. (Catatan: mode `Mikrofon klasik` `st.audio_input` tidak mengirim event JS tersebut.)
- **Menu `🔊 Audio` (`menu_volume`):** ditempatkan di kanan atas halaman melalui `st.popover("🔊 Audio")` sementara `header[data-testid="stHeader"]` diubah menjadi transparan agar tombol buka sidebar guru tetap terjangkau.

---

## Pembaruan Bagian 10: Daftar Berkas yang Berubah

| Berkas | Baris (v4) | Perubahan Utama |
|---|---|---|
| `celoteh.py` | 70 | `layout="wide"`, panggil `menu_volume()` dan `pasang_backsound()`. |
| `modul/backsound.py` | 55 | Modul baru: `mode_backsound()`, `pasang_backsound()`. |
| `modul/halaman.py` | 420 | Kredit beranda, split 2 kolom, narator `180×180`, status warna gelembung, hapus `kartu_balasan()`, alur flashcard baru. |
| `modul/komponen.py` | 111 | Tambah `menu_volume()`, hapus `kartu_balasan()`. |
| `modul/konfigurasi.py` | 60 | Tambah `PILIHAN_SUARA`, `SUARA_BAWAAN`, `VOL_BACKSOUND`, `VOL_NARATOR`. |
| `modul/narator_video.py` | 70 | `RASIO = 1.0`, lebar baku `180` (selaras center-crop 1:1 di JS). |
| `modul/mikrofon.py` | 122 | Naikkan `TINGGI = 275`. |
| `modul/speaker.py` | 91 | Naikkan `TINGGI = 275`, tambah argumen `volume`. |
| `modul/status.py` | 248 | Tambah state audio & suara, serta `picu_sfx()`. |
| `modul/tts.py` | 185 | Urutan mesin dinamis sesuai `atur_suara` dan teruskan `atur_vol_narator`. |

---

## Pembaruan Bagian 11.1 & 11.5: Umpan Balik dan Status Pengujian

- **Umpan balik tanpa duplikasi:** pada `tahap_hasil` dan `tahap_hasil_kartu`, pesan keberhasilan/kunci hanya muncul sekali di gelembung narator berwarna status; `kartu_banding()` tetap ditampilkan di kolom kontrol.
- **Hasil uji terbaru (`python pengujian/uji_sistem.py`):** **52 dari 52 uji lulus** (bertambah 3 uji baru: `uji_ui_flashcard_dan_tanpa_duplikat`, `uji_backsound_dan_volume`, dan `uji_pilihan_suara_narator`). Metrik NLP pada Set A pengembangan (`F1 = 1,000`), Set A uji (`F1 = 0,992`), Set B bersih (`F1 = 1,000`), dan Set B berderau (`F1 = 0,895`) tetap sama.
- **Belum diuji langsung:** pemutaran backsound/ducking/auto-mute di browser aktif (AppTest hanya memverifikasi Python/state), suara daring `Ardi`/`Gadis`/`gTTS` langsung ke internet pada v4 (diuji via mock), dan responsivitas tata letak di layar ponsel sempit.
