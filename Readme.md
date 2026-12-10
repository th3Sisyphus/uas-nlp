<div align="center">

# Celoteh

**Kuis interaktif berbasis suara untuk anak usia dini (4–6 tahun).** Narator video chibi membacakan dongeng Nusantara dan kartu kata, anak menjawab dengan suara, jawaban dinilai dengan NLP yang toleran lalu dibalas dengan suara.

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.66%2B-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4%2B-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

[Preview](#tentang-projek) · [Arsitektur / Alur Kerja](#cara-kerja-penilaian-jawaban) · [Instalasi](#instalasi--setup) · [Penggunaan](#cara-penggunaan)

</div>

---

## Tentang Projek

Anak usia dini belajar bahasa paling baik lewat cerita dan pengulangan lisan, tetapi kebanyakan aplikasi kuis anak menuntut jawaban yang persis sama (*exact match*) sehingga menolak ucapan wajar seperti "boaya" atau "kancil melompat ke punggungnya buaya". **Celoteh** memecahkan masalah itu: anak menjawab dengan suaranya sendiri, jawaban ditranskripsi otomatis (ASR), lalu dinilai dengan **TF-IDF dan cosine similarity** yang toleran terhadap salah eja, kata pengisi, dan variasi kalimat, kemudian dibalas dengan suara narator (TTS).

- **Tujuan utama:** membuat latihan bahasa Indonesia untuk anak terasa seperti bercakap dengan narator, bukan mengerjakan ujian.
- **Pendekatan:** praproses teks (normalisasi, penanda negasi, stopword, stemming, koreksi ejaan) → vektor TF-IDF (kata + n-gram huruf) → cosine similarity → ambang lulus → umpan balik bertingkat (pujian, petunjuk, kunci jawaban).
- **Konteks:** Tugas Pemrograman Akhir NLP (TI6073/IT9423), Tugas A, UKDW.

## Fitur Utama

- **Tiga menu tema & tata letak wide**: Cerita Rakyat (31 cerita, difilter per wilayah dan dicari judulnya), Hewan (33 kartu), Buah (32 kartu) dengan tata letak `wide` 2 kolom di desktop (panggung gambar + narator di kiri, kontrol di kanan) serta kredit pembuat di beranda.
- **Narator video 1:1**: klip MP4 berlatar hijau yang di-crop 1:1 (`360×360` di canvas, tampil `180×180`) dengan chroma-key di peramban, enam pose (`melambai`, `bicara`, `mendengar`, `benar`, `menyemangati`, `bingung`), selalu berada di bawah panel gambar dengan gelembung bicara berwarna status sebagai satu-satunya teks umpan balik (tanpa kartu ganda).
- **Suara narator & pilihan suara**: `Piper` luring (`id_ID-news_tts-medium`) sebagai bawaan, plus pilihan suara `Gadis (id-ID-GadisNeural)`, `Ardi (id-ID-ArdiNeural)`, dan `Google TTS` melalui menu pop-up `🔊 Audio`, dengan cadangan otomatis `pyttsx3` (luring).
- **Backsound & efek suara**: lima trek terpangkas (`utama`, `hitung_mundur`, `mulai`, `berhasil`, `gagal`) lewat pemutar persisten, mengecil otomatis (`ducking` 35%) saat narator berbicara, dan **auto-mute otomatis saat mikrofon aktif**.
- **Mikrofon anak khusus**: komponen satu tombol dengan empat status (`siap`, `mendengarkan`, `memproses`, `nonaktif`), deteksi hening di sisi peramban, dengan `st.audio_input` bawaan Streamlit sebagai cadangan.
- **Mode kartu kata (flashcard)**: tahap kenal otomatis lanjut ke tahap ucap setelah suara selesai (plus tombol lewati `"Aku siap menjawab"`), teks kata disembunyikan di awal tahap ucap dan muncul kembali saat jawaban salah; setelah beberapa gangguan suara berturut-turut berpindah otomatis ke mode ketuk gambar.
- **Jawaban lisan**: rekaman peramban ditranskripsi Google Speech Recognition (`n-best` + keyakinan).
- **Penilaian NLP toleran**: menerima "boaya" atau "seneng", menolak "bukan batu".
- **Umpan balik ramah anak**: pujian, petunjuk bertingkat, kunci jawaban dibacakan pada percobaan ketiga.
- **Penanganan gangguan suara**: rekaman hening, terpotong, tidak jelas, atau internet putus dibalas pesan ramah tanpa mengurangi kesempatan anak.
- **Menu audio & panel guru**: pop-up **`🔊 Audio`** di kanan atas (volume backsound, volume narator, pilihan suara narator) serta sidebar **"Untuk guru dan orang tua"** (batas lulus, detail NLP, mode ketik tanpa mikrofon, narator pelan, mikrofon klasik) dan tabel hasil di akhir cerita.
- **Docker**: image siap pakai dengan `Dockerfile` + `docker-compose.yml`, termasuk healthcheck.
- **Skrip demo terpisah**: `tts_demo.py`, `asr_demo.py`, `uji_narator.py`.

## Tech Stack & Model

| Komponen | Rincian |
|---|---|
| Bahasa | Python 3.11+ (image Docker memakai 3.12) |
| Framework UI | Streamlit 1.66+ |
| NLP | scikit-learn (TF-IDF, cosine similarity), NumPy |
| TTS | Piper (luring), edge-tts, gTTS, pyttsx3; dicoba berurutan sampai ada yang berhasil |
| ASR | SpeechRecognition (Google Web Speech, `id-ID`) |
| Metode penilaian | TF-IDF (kata + n-gram huruf) → cosine similarity → ambang 0,75 |
| Format data | JSON (`korpus/`) |
| Manajemen paket | uv (`pyproject.toml`, `uv.lock`) atau pip (`requirements.txt`) |
| Deployment | Docker, docker-compose |
| Data | 31 cerita rakyat, 33 kartu hewan, 32 kartu buah, leksikon (normalisasi, stopword, kata pengisi, kata dasar) |

Ambang dan bobot penyetelan (di `modul/konfigurasi.py`): `AMBANG_LULUS=0.75`, `BOBOT_KATA=0.60`, `RASIO_HAMPIR=0.75`, `BATAS_EJAAN=0.80`.

## Struktur Folder

```
uas-nlp/
├── celoteh.py                 titik masuk aplikasi (streamlit run)
├── tts_demo.py                demo TTS: edge-tts, gTTS, pyttsx3, cache, pra-render
├── asr_demo.py                demo ASR: mikrofon atau berkas WAV
├── uji_narator.py             pratinjau video narator per pose
├── pyproject.toml / uv.lock   dependensi untuk uv
├── Dockerfile                 image aplikasi (python:3.12-slim + espeak-ng, ffmpeg, curl)
├── docker-compose.yml         menjalankan image (docker compose up --build)
├── requirements.txt           pustaka aplikasi
├── modul/                     seluruh logika aplikasi
│   ├── konfigurasi.py         lokasi berkas, suara TTS, ambang, batas waktu
│   ├── korpus.py              memuat korpus cerita/flashcard + leksikon
│   ├── daftar.py              saringan wilayah/judul + pembagian halaman
│   ├── nlp.py                 praproses, TF-IDF, cosine similarity
│   ├── flashcard.py           sesi kartu kata, pencocokan ucapan, pengecoh
│   ├── tts.py                 suara narator (Piper → edge-tts → gTTS → pyttsx3), cache
│   ├── speaker.py             komponen pemutar suara (volume + sinkronisasi ducking)
│   ├── backsound.py           pemutar backsound persisten per tahap & pemicu SFX
│   ├── asr.py                 pemeriksaan rekaman, Google ASR, pesan gangguan
│   ├── mikrofon.py            komponen mikrofon anak
│   ├── kuis.py                pujian, petunjuk bertingkat, kunci jawaban
│   ├── ilustrasi.py           gambar adegan cerita (SVG)
│   ├── narator_video.py       komponen narator video (pose → klip MP4)
│   ├── narator.py             narator chibi SVG lama (tidak dipakai)
│   ├── status.py              status permainan di st.session_state
│   ├── komponen.py            CSS, kartu umpan balik, papan stiker, panel guru
│   └── halaman.py             halaman beranda, daftar, cerita, kartu, tamat
├── korpus/
│   ├── cerita/                31 berkas JSON, satu per cerita rakyat
│   ├── flashcard/
│   │   ├── hewan.json         33 kartu kata hewan
│   │   └── buah.json          32 kartu kata buah
│   └── leksikon.json          stopword, kata pengisi, normalisasi, kata dasar
├── scripts/
│   └── unduh_suara_piper.py   unduh model suara Piper ke aset/suara-lokal/
├── aset/
│   ├── tampilan.css           gaya tampilan
│   ├── backsound-pemutar/     HTML/CSS/JS pemutar backsound & auto-mute mikrofon
│   ├── mikrofon/              HTML/CSS/JS komponen mikrofon anak
│   ├── speaker/               HTML/CSS/JS komponen pemutar suara
│   ├── narator/               klip MP4 narator per pose + pratinjau
│   ├── suara-lokal/           model Piper (.onnx), diunduh lewat skrip, tidak ikut git
│   ├── gambar/                (rencana) gambar flashcard
│   └── model3d/               (rencana) berkas .glb animasi 3D
├── static/                    klip MP4 narator & MP3 backsound (/app/static/...)
│   └── backsound/             trek terpangkas (utama, mulai, hitung_mundur, gagal, berhasil)
├── pengujian/
│   ├── uji_sistem.py          evaluasi NLP + uji unit
│   ├── pratinjau_mikrofon.py  halaman uji komponen mikrofon
│   └── pratinjau_speaker.py   halaman uji komponen speaker
├── docs/                      riset, keputusan teknis, sketsa UI, aturan, laporan, penjelasan fitur
│   ├── penjelasan-fitur.md    penjelasan tiap fitur lengkap dengan penggalan kode
│   └── laporan/pembaruan-laporan-v4.md  ringkasan pembaruan laporan versi 4
├── .streamlit/config.toml     tema terang + static serving video narator
├── ReadMe.txt                 berkas teks untuk pengumpulan
└── Readme.md
```

Kode hanya di `celoteh.py` (titik masuk) dan `modul/` (ditulis sebagai fungsi, tanpa class). Data di `korpus/`; menambah cerita/kartu tidak perlu mengubah kode.

## Instalasi & Setup

**Kebutuhan:** Python 3.11+, koneksi internet (untuk edge-tts/gTTS dan Google ASR), mikrofon, dan peramban Chrome/Edge/Firefox.

### Opsi A — dengan `uv` (disarankan)

Pastikan [`uv`](https://docs.astral.sh/uv/) sudah terpasang, lalu sinkronkan environment dan unduh model suara Piper:

```bash
uv sync
uv run python scripts/unduh_suara_piper.py
```

Perintah umum dengan `uv`:

```bash
uv run streamlit run celoteh.py              # jalankan aplikasi
uv run python pengujian/uji_sistem.py       # jalankan uji unit & evaluasi NLP
uv add <nama-paket>                         # tambah dependensi baru
```

### Opsi B — langsung dengan Python (`pip`)

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
python scripts/unduh_suara_piper.py
```

> **Model suara luring (Piper):** jalankan `uv run python scripts/unduh_suara_piper.py` (atau `python scripts/unduh_suara_piper.py`) sekali sebelum memakai aplikasi pertama kali untuk mengunduh model suara `id_ID-news_tts-medium` (~60 MB) ke `aset/suara-lokal/`.

### Opsi C — dengan Docker

Tidak perlu memasang Python atau pustaka manual; `espeak-ng` dan `ffmpeg` sudah disiapkan di `Dockerfile`.

```bash
docker compose up --build

# berhenti
docker compose down
```

Tanpa Compose:

```bash
docker build -t celoteh .
docker run --rm -p 8501:8501 celoteh
```

Tidak ada berkas `.env`; konfigurasi aplikasi ada di `modul/konfigurasi.py`, dan variabel Streamlit diatur lewat `Dockerfile`/`docker-compose.yml` (`STREAMLIT_SERVER_HEADLESS=true`).

> **Mikrofon & HTTPS:** peramban hanya mengizinkan mikrofon di `localhost` atau HTTPS. Akses `http://localhost:8501` di komputer yang sama aman. Untuk server jarak jauh, taruh reverse proxy (Caddy/Nginx/Traefik) bersertifikat TLS di depan container.

## Cara Penggunaan

**Menjalankan aplikasi:**

```bash
uv run streamlit run celoteh.py
# atau jika memakai venv + pip:
streamlit run celoteh.py
```

Peramban terbuka di <http://localhost:8501>. Izinkan akses mikrofon saat diminta.

**Alur di aplikasi:**

1. Pilih tema di beranda: **Cerita Rakyat**, **Hewan**, atau **Buah**.
2. Cerita Rakyat: saring per wilayah atau cari judul, lalu pilih cerita (atau **Kejutkan aku!** untuk acak).
3. Narator membacakan adegan lalu bertanya; anak menjawab lewat mikrofon (atau mengetik bila guru mengaktifkannya).
4. Jawaban dinilai; benar lanjut, salah mendapat petunjuk bertingkat, percobaan ketiga membacakan kunci jawaban.
5. Hewan/Buah: narator mengenalkan kata di bawah kartu lalu otomatis masuk ke tahap ucap (atau tekan **Aku siap menjawab** untuk lewati); kata disembunyikan sampai anak salah menjawab, dan setelah beberapa gangguan suara berganti ke mode ketuk gambar.
6. Halaman **Tamat/Selesai** menampilkan stiker dan catatan untuk guru.

**Menu `🔊 Audio` (kanan atas) & Panel "Untuk guru dan orang tua" (sidebar):**
- Pop-up **`🔊 Audio`**: volume backsound, volume narator, dan pilihan suara narator (`Piper`, `Gadis`, `Ardi`, `Google TTS`).
- Sidebar guru: batas lulus kecocokan, tampilkan detail NLP, ketik jawaban tanpa mikrofon, suara narator lebih pelan, mikrofon klasik (`st.audio_input`).

**Demo terpisah:**

```bash
python tts_demo.py --daftar                          # id cerita dan jumlah segmen
python tts_demo.py                                   # segmen 1 cerita kancil, suara Gadis
python tts_demo.py --cerita malin --segmen 2 --suara id-ID-ArdiNeural
python tts_demo.py --rate -10 --pitch 5              # 10% lebih lambat, nada +5 Hz
python tts_demo.py --mesin gtts                      # auto, edge, gtts, pyttsx3
python tts_demo.py --bandingkan                      # tiga mesin, kalimat sama
python tts_demo.py --semua --tanpa-putar             # pra-render seluruh korpus

python asr_demo.py                                   # rekam dari mikrofon
python asr_demo.py --durasi 8                        # batas rekam 8 detik
python asr_demo.py --berkas contoh.wav               # uji dari WAV, tanpa mikrofon

streamlit run uji_narator.py                         # pratinjau video narator
```

`asr_demo.py` membutuhkan PyAudio (`pip install PyAudio`); aplikasi utama tidak memerlukannya karena mikrofon direkam di peramban.

**Pengujian:**

```bash
python pengujian/uji_sistem.py                      # evaluasi NLP + uji unit (tanpa internet)
python pengujian/uji_sistem.py --langsung           # + uji Streamlit, gTTS, Google ASR sungguhan
python pengujian/uji_sistem.py --json hasil.json    # simpan hasil ke JSON
streamlit run pengujian/pratinjau_mikrofon.py       # uji komponen mikrofon
streamlit run pengujian/pratinjau_speaker.py        # uji komponen speaker
```

## Hasil & Evaluasi

Hasil `python pengujian/uji_sistem.py` (ambang 0,75, bobot kata 0,6):

| Set data | Exact match (F1) | Sistem ini (F1) | Akurasi sistem |
|---|---|---|---|
| A uji, 105 jawaban | 0,310 | 0,992 | 0,990 |
| B bersih, 2.896 butir | 0,286 | 1,000 | 1,000 |
| B berderau (salah ejaan), 2.388 butir | 0,016 | 0,895 | 0,871 |

Uji unit: 52 dari 52 lulus; derau satu huruf terklasifikasi benar 90,8%. Data uji ditulis/dibuat pembuat sistem, bukan rekaman suara anak sungguhan; penjelasan lengkap ada di `docs/laporan/Laporan_Celoteh.pdf` dan pembaruan terbaru di `docs/laporan/pembaruan-laporan-v4.md`.

## Cara Kerja Penilaian Jawaban

```
jawaban (teks ASR) → normalisasi → penanda negasi → stopword → stemming
→ question demoting → koreksi ejaan → TF-IDF (kata + n-gram huruf)
→ cosine similarity → skor ≥ 0,75 ? benar : (≥ 0,5625 ? hampir benar : salah)
```

Contoh: untuk *"Ke mana Kancil melompat?"*, jawaban *"Kancil melompat ke punggungnya buaya"* menjadi token `punggung, buaya` dan lulus, sedangkan *"bukan punggung buaya"* menjadi `tidak_punggung, tidak_buaya` dan ditolak. Jawaban kartu kata (Hewan/Buah) dinilai berbeda: kemiripan ucapan dicocokkan langsung ke tiap kartu dalam tema yang sama (`modul/flashcard.py`), bukan lewat TF-IDF, karena kosakatanya tertutup.

## Menambah Data

- **Cerita baru:** salin berkas di `korpus/cerita/` (angka depan = urutan, sisanya = kode), isi `judul`, `asal`, `ajaran`, `warna`, dan daftar `adegan` (`narasi`, `tanya`, `kunci`, `utama`, `petunjuk`, `stiker`, `gambar`). `utama` harus ada di `kunci`. Tambahkan kata dasar baru ke `korpus/leksikon.json`, lalu jalankan `python pengujian/uji_sistem.py`. Aturan penulisan ada di `docs/cerita-rakyat/`.
- **Kartu kata baru:** tambahkan entri di `korpus/flashcard/hewan.json` atau `buah.json` (lihat `KOLOM_KARTU` di `modul/korpus.py`).

## Jika Ada Masalah

| Gejala | Solusi |
|---|---|
| `pip install` gagal memasang streamlit | Versi Python terlalu lama; periksa `python --version` (minimal 3.11). |
| Suara narator tidak otomatis berbunyi | Peramban memblokir autoplay; klik di halaman lalu tekan play. |
| Mikrofon tidak bisa dipakai | Buka lewat `http://localhost:8501`; untuk server jarak jauh wajib HTTPS. |
| "Alat pengenal suara belum lengkap" | Di Mac Apple Silicon/Linux ARM pasang `flac` (`brew install flac`). |
| Suara terdengar datar | edge-tts gagal, beralih ke gTTS/pyttsx3; periksa internet dan jam komputer. |
| edge-tts `403` / `NoAudioReceived` | edge-tts lama atau jaringan memblokir; perbarui atau coba hotspot. |
| Galat `Korpus ... belum lengkap` | Ada kolom hilang di JSON; pesan menyebut berkas, nomor, dan kolom. |
| Container langsung berhenti | Periksa `docker compose logs -f`; pastikan port 8501 kosong. |

## Rencana Pengembangan

Belum diimplementasikan; folder pendukung sudah disiapkan (`.gitkeep`).

- Gambar asli kartu flashcard Hewan dan Buah, menggantikan emoji (`aset/gambar/`).
- Tampilan cerita seperti buku anak dengan animasi balik halaman dan animasi 3D (`aset/model3d/`).
- Pra-render audio narasi agar demo lancar tanpa internet.

## Riwayat Versi

| Versi | Perubahan |
|---|---|
| 1.0 | Aplikasi Streamlit: dongeng bersuara, penilaian TF-IDF + cosine, penanganan gangguan suara, panel guru |
| 1.1 | edge-tts jadi mesin utama (cadangan gTTS/pyttsx3), `tts_demo.py` dengan cache, perapian struktur |
| 1.2 | Menu tema, mode flashcard + ketuk gambar, 31 cerita + 65 kartu, narator video, mikrofon/speaker kustom, Docker |
| 1.3 | Ganti nama brand menjadi Celoteh |
| 1.4 | Piper TTS luring sebagai mesin pertama, skrip unduh model, dukungan `uv` |
| 1.5 | Tata letak wide 2 kolom, narator 1:1 center-crop, alur flashcard auto-lanjut & sembunyi kata, hapus duplikat pesan hasil, kredit beranda, backsound 5 trek + auto-mute mikrofon, menu `🔊 Audio` (volume & pilihan suara narator) |

## Anggota Kelompok

| No | NIM | Nama |
|----|-----|------|
| 1 | 71230975 | Thomas Aquinas Ryan Wisnu Adi |
| 2 | 71230994 | Putu Gde Kenzie Carlen Mataram |
| 3 | 71231023 | Yehezkiel Darren Putra Wardoyo |

Penjelasan lengkap (landasan teori, modul NLP, penanganan kesalahan, hasil uji) ada di [docs/laporan/Laporan_Celoteh.pdf](docs/laporan/Laporan_Celoteh.pdf).
