# Panggung Dongeng Nusantara

Kuis interaktif berbasis suara untuk anak usia dini (4–6 tahun). Narator (video chibi) membacakan dongeng Nusantara adegan demi adegan dan memandu kartu kata, lalu anak menjawab dengan suaranya. Jawaban anak diubah menjadi teks (ASR), dinilai dengan **TF-IDF dan cosine similarity** (bukan exact match), lalu dibalas dengan suara (TTS). Suara narator memakai **edge-tts** (suara saraf bahasa Indonesia yang lebih berintonasi), dengan cadangan otomatis gTTS lalu pyttsx3.

Tugas Pemrograman Akhir NLP (TI6073/IT9423), Tugas A, UKDW.

## Anggota kelompok

| No | NIM | Nama |
|----|-----|------|
| 1  |71230975|Thomas Aquinas Ryan Wisnu Adi|
| 2  |71230994|Putu Gde Kenzie Carlen Mataram|
| 3  |71231023|Yehezkiel Darren Putra Wardoyo|

## Fitur utama

- **Menu tema**: Cerita Rakyat (31 cerita, difilter per wilayah dan dicari judulnya), Hewan (33 kartu), dan Buah (32 kartu).
- **Narator video**: klip MP4 berlatar hijau yang latarnya dibuang di peramban (canvas), dengan enam pose (melambai, bicara, mendengar, benar, menyemangati, bingung) dan gelembung teks di sampingnya untuk narasi, pertanyaan, dan umpan balik.
- **Suara narator berintonasi**: edge-tts `id-ID-GadisNeural` sebagai mesin utama. Jika internet atau layanan gagal, aplikasi pindah sendiri ke gTTS, lalu ke pyttsx3 (luring).
- **Mikrofon anak khusus**: komponen satu-tombol dengan empat status (siap, mendengarkan, memproses, nonaktif), mendeteksi hening di sisi peramban, dengan `st.audio_input` bawaan Streamlit sebagai cadangan (mode "mikrofon klasik").
- **Mode kartu kata (flashcard)**: tahap kenal (gambar/emoji + kalimat) lalu tahap ucap (anak menyebutkan kata); setelah beberapa kali gangguan suara berturut-turut, berpindah otomatis ke mode ketuk gambar.
- **Jawaban lisan**: anak merekam jawaban langsung di peramban, lalu Google Speech Recognition mentranskripsinya (n-best beserta keyakinannya).
- **Penilaian NLP yang toleran**: menerima "kancil melompat ke punggungnya buaya", "boaya", atau "seneng", tetapi menolak "bukan batu".
- **Umpan balik ramah anak**: pujian, petunjuk bertingkat, lalu kunci jawaban dibacakan pada percobaan ketiga.
- **Penanganan gangguan suara**: rekaman hening, terpotong, tidak jelas, kurang terdengar, kurang yakin, atau internet putus dibalas dengan pesan ramah, dan kesempatan anak tidak berkurang (kecuali untuk jawaban yang memang salah).
- **Demo terpisah**: `tts_demo.py` (membandingkan mesin suara, pra-render audio), `asr_demo.py` (menguji pengenalan suara dari mikrofon atau berkas WAV), dan `uji_narator.py` (pratinjau video narator per pose).
- **Panel guru**: batas lulus, detail NLP, mode ketik tanpa mikrofon, narator pelan, mikrofon klasik, dan tabel hasil di akhir cerita.
- **Docker**: image siap pakai lewat `Dockerfile` dan `docker-compose.yml`, termasuk healthcheck.

## Struktur folder

```
uas-nlp/
├── dongeng_nusantara.py        titik masuk aplikasi (main), dijalankan dengan streamlit run
├── tts_demo.py                 demo TTS: edge-tts, gTTS, pyttsx3, cache dan pra-render audio
├── asr_demo.py                 demo ASR: mikrofon atau berkas WAV
├── uji_narator.py              pratinjau video narator per pose, di luar alur aplikasi
├── Dockerfile                  image aplikasi (python:3.12-slim + espeak-ng, ffmpeg, curl)
├── docker-compose.yml          menjalankan image dengan: docker compose up --build
├── modul/                      seluruh logika aplikasi
│   ├── konfigurasi.py          lokasi berkas, suara TTS, ambang, dan batas waktu
│   ├── korpus.py                memuat korpus cerita dan flashcard, serta leksikon
│   ├── daftar.py                penyaringan dan pembagian halaman daftar cerita
│   ├── nlp.py                   praproses, TF-IDF, cosine similarity
│   ├── flashcard.py             sesi kartu kata, pencocokan ucapan, pengecoh
│   ├── tts.py                   suara narator: edge-tts, cadangan gTTS lalu pyttsx3
│   ├── speaker.py                komponen pemutar suara (tombol speaker)
│   ├── asr.py                    pemeriksaan rekaman, Google Speech Recognition, pesan gangguan
│   ├── mikrofon.py               komponen mikrofon anak (status, deteksi hening)
│   ├── kuis.py                   pujian, petunjuk bertingkat, kunci jawaban
│   ├── ilustrasi.py              gambar adegan cerita (SVG)
│   ├── narator_video.py          komponen narator video (pose -> klip MP4)
│   ├── narator.py                narator chibi SVG lama, sudah tidak dipakai (digantikan narator_video.py)
│   ├── status.py                 status permainan di st.session_state
│   ├── komponen.py               CSS, kartu umpan balik, papan stiker, panel guru
│   └── halaman.py                halaman beranda, daftar, cerita, kartu, dan tamat
├── korpus/                     data cerita dan flashcard
│   ├── cerita/                  31 berkas JSON, satu per cerita rakyat
│   ├── flashcard/
│   │   ├── hewan.json            33 kartu kata hewan
│   │   └── buah.json             32 kartu kata buah
│   └── leksikon.json             stopword, kata pengisi, kamus normalisasi, kata dasar
├── aset/
│   ├── tampilan.css              gaya tampilan
│   ├── mikrofon/                 HTML/CSS/JS komponen mikrofon anak
│   ├── speaker/                  HTML/CSS/JS komponen pemutar suara
│   ├── narator/                  klip MP4 narator (satu per pose) dan gambar pratinjau
│   ├── gambar/                   (kosong) cerita/, hewan/, buah/ untuk gambar flashcard, rencana
│   └── model3d/                  (kosong) berkas .glb jika memakai animasi 3D, rencana
├── static/                     klip MP4 narator yang disajikan Streamlit lewat /app/static/...
├── pengujian/
│   ├── uji_sistem.py             evaluasi NLP dan uji unit
│   ├── pratinjau_mikrofon.py     halaman Streamlit terpisah untuk uji komponen mikrofon
│   └── pratinjau_speaker.py      halaman Streamlit terpisah untuk uji komponen speaker
├── docs/
│   ├── riset.md                  riset belajar bahasa anak usia dini
│   ├── keputusan-teknis.md       perbandingan pustaka TTS, ASR, dan UI
│   ├── sketsa-ui.md               sketsa antarmuka
│   ├── Desain Ramah Anak.md       prinsip desain ramah anak
│   ├── cerita-rakyat/             aturan penulisan, validasi, dan sumber korpus cerita rakyat
│   ├── asset/                     aset pendukung dokumen (video curtain, mockup)
│   ├── laporan/
│   │   └── Laporan_Panggung_Dongeng_Nusantara.pdf
│   └── laporan-ai/
│       └── laporan-progres-week1.md
├── .streamlit/config.toml      tema terang, dan mengaktifkan static serving untuk video narator
├── requirements.txt             pustaka aplikasi (juga dipakai saat build Docker)
├── ReadMe.txt                    berkas teks untuk pengumpulan
└── Readme.md
```

- **Kode** ada di `dongeng_nusantara.py` (hanya titik masuk) dan folder `modul/`. `tts_demo.py`, `asr_demo.py`, dan `uji_narator.py` adalah skrip demo yang berdiri sendiri. Semua kode ditulis sebagai fungsi, tanpa class.
- **Data** ada di `korpus/`, sehingga menambah cerita atau kartu kata tidak perlu mengubah kode.
- **Aset, statis, pengujian, dan dokumen** masing-masing punya folder sendiri. Folder yang bertanda "rencana" baru berisi penanda kosong (`.gitkeep`).

### Peran tiap modul

| Modul | Fungsi penting | Peran | Memakai modul |
|---|---|---|---|
| `konfigurasi.py` | – | Lokasi berkas, suara TTS, ambang skor, batas waktu | – |
| `korpus.py` | `muat_cerita()` | Membaca dan memeriksa berkas JSON cerita dan flashcard | konfigurasi |
| `daftar.py` | `saring()`, `potong_halaman()` | Penyaringan wilayah/judul dan pembagian halaman daftar cerita | – |
| `nlp.py` | `praproses()`, `nilai_jawaban()`, `nilai_alternatif()` | Inti NLP: menilai jawaban cerita | konfigurasi, korpus |
| `flashcard.py` | `pilih_sesi()`, `cocokkan_kata()`, `pengecoh()` | Sesi kartu kata, pencocokan ucapan, pengecoh untuk mode ketuk gambar | konfigurasi, nlp |
| `tts.py` | `buat_suara()`, `putar_suara()` | Teks menjadi suara: edge-tts, cadangan gTTS lalu pyttsx3; hasil di-cache selama aplikasi berjalan | konfigurasi, speaker |
| `speaker.py` | `tampilkan_speaker()` | Komponen tombol pemutar suara | konfigurasi |
| `asr.py` | `periksa_audio()`, `transkripsi()`, `PESAN_GANGGUAN` | Suara menjadi teks, dan mendeteksi/memberi pesan gangguan suara | konfigurasi |
| `mikrofon.py` | `perekam()`, `perkirakan_durasi()` | Komponen mikrofon anak, menerjemahkan rekaman/hening/izin ditolak | konfigurasi |
| `kuis.py` | `putuskan()` | Memilih pujian, petunjuk, atau kunci jawaban (cerita) | konfigurasi, asr |
| `ilustrasi.py` | `gambar_adegan()` | Menyusun gambar adegan cerita dari korpus (SVG) | korpus |
| `narator_video.py` | `tampilkan_narator()` | Menampilkan klip video narator sesuai pose | konfigurasi |
| `status.py` | `proses_teks()`, `proses_kata()`, `tangani_rekaman()` | Menghubungkan rekaman, NLP, dan kuis, untuk cerita maupun flashcard | konfigurasi, korpus, nlp, asr, kuis, flashcard |
| `komponen.py` | `pasang_css()`, `kartu_banding()`, `pengaturan_guru()` | Potongan tampilan yang dipakai ulang, dan panel guru | konfigurasi, korpus |
| `halaman.py` | `halaman_beranda()`, `halaman_daftar()`, `halaman_cerita()`, `halaman_kartu()`, `halaman_tamat()` | Susunan tiap halaman | konfigurasi, korpus, daftar, flashcard, ilustrasi, mikrofon, narator_video, status, komponen, tts |

`dongeng_nusantara.py` hanya menyiapkan halaman, memasang CSS sesuai dunia aktif, menjalankan panel guru di sidebar, lalu memanggil halaman yang sedang aktif.

## Kebutuhan

- **Python 3.11 atau lebih baru** untuk menjalankan tanpa Docker (image Docker memakai Python 3.12). Streamlit 1.66 tidak mendukung Python 3.10.
- Koneksi internet, untuk suara narator (edge-tts, cadangan gTTS) dan pengenalan suara (Google). Tanpa internet, narator memakai pyttsx3 (luring, kualitas bergantung pada suara yang terpasang di komputer/image).
- Mikrofon, dan peramban Chrome, Edge, atau Firefox.

## Instalasi dan menjalankan

### Opsi A — langsung dengan Python

```bash
# 1. Masuk ke folder proyek, lalu buat lingkungan virtual
python -m venv .venv

# 2. Aktifkan lingkungan virtual
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS atau Linux

# 3. Pasang pustaka
pip install -r requirements.txt

# 4. Jalankan aplikasi
streamlit run dongeng_nusantara.py
```

Peramban akan terbuka di <http://localhost:8501>. Izinkan akses mikrofon saat diminta.

Aplikasi merekam lewat mikrofon peramban, jadi **PyAudio tidak diperlukan** untuk menjalankan aplikasinya. PyAudio hanya dipakai `asr_demo.py`; pasang terpisah dengan `pip install PyAudio` bila ingin menjalankan demo itu.

### Opsi B — dengan Docker

Dibutuhkan Docker dan Docker Compose. Tidak perlu memasang Python atau pustaka apa pun secara manual; semuanya (termasuk `espeak-ng` untuk cadangan pyttsx3 dan `ffmpeg` untuk gTTS) sudah disiapkan lewat `Dockerfile`.

```bash
# Build image sekali, lalu jalankan container (dari folder proyek)
docker compose up --build

# Berhenti
docker compose down
```

Peramban dibuka di <http://localhost:8501>, sama seperti menjalankan langsung dengan Python. Tanpa Docker Compose, bisa juga memakai `docker` biasa:

```bash
docker build -t dongeng-nusantara .
docker run --rm -p 8501:8501 dongeng-nusantara
```

**Penting soal mikrofon di Docker:** peramban hanya mengizinkan akses mikrofon di konteks aman, yaitu `localhost` atau HTTPS. Mengakses `http://localhost:8501` di komputer yang sama (termasuk saat container berjalan di komputer itu) **aman**. Jika container ini dipindah ke server lain dan dibuka lewat alamat IP atau domain HTTP biasa (bukan `localhost`, bukan HTTPS), peramban akan **menolak** izin mikrofon. Untuk deployment nyata ke server, taruh reverse proxy (Caddy, Nginx, atau Traefik) dengan sertifikat TLS di depan container ini.

Variabel lingkungan `STREAMLIT_SERVER_HEADLESS=true` sudah diset lewat `Dockerfile`/`docker-compose.yml` sehingga Streamlit tidak mencoba membuka peramban dari dalam container. Korpus dan aset sudah ikut dalam image (`COPY . .` di `Dockerfile`), jadi tidak perlu volume tambahan untuk menjalankan aplikasi; edge-tts dan gTTS tetap butuh koneksi internet dari dalam container.

## Demo suara terpisah

Jalankan dari folder proyek. `tts_demo.py` membaca korpus yang sama dengan aplikasi (`korpus/cerita/*.json`), dan menyimpan hasil suara di `suara/` dengan nama hash dari teks, mesin, suara, kecepatan, dan nada, sehingga teks yang sama tidak disintesis ulang.

```bash
python tts_demo.py --daftar                          # id cerita dan jumlah segmen
python tts_demo.py                                   # segmen 1 cerita kancil, suara Gadis
python tts_demo.py --cerita malin --segmen 2 --suara id-ID-ArdiNeural
python tts_demo.py --rate -10 --pitch 5              # 10% lebih lambat, nada +5 Hz
python tts_demo.py --mesin gtts                      # paksa mesin: auto, edge, gtts, pyttsx3
python tts_demo.py --bandingkan                      # tiga mesin, kalimat yang sama
python tts_demo.py --semua --tanpa-putar             # pra-render seluruh korpus, tanpa memutar

python asr_demo.py                                   # rekam dari mikrofon, cetak teksnya
python asr_demo.py --durasi 8                        # batas rekam 8 detik
python asr_demo.py --berkas contoh.wav               # uji dari berkas WAV, tanpa mikrofon

streamlit run uji_narator.py                          # pratinjau video narator, satu pose per kolom
```

Nilai `--rate` dan `--pitch` ditulis sebagai angka bertanda saja (`-10`, `5`), tanpa `%` atau `Hz`. `asr_demo.py` membutuhkan PyAudio terpasang (`pip install PyAudio`).

## Cara memakai

1. Pilih tema di beranda: **Cerita Rakyat**, **Hewan**, atau **Buah**.
2. Untuk Cerita Rakyat: saring daftar cerita per wilayah atau cari judulnya, lalu pilih satu cerita (atau tombol **Kejutkan aku!** untuk cerita acak).
3. Narator membacakan tiap adegan, lalu bertanya; anak menjawab lewat mikrofon (atau mengetik, bila mode ketik diaktifkan guru).
4. Jawaban dinilai; benar langsung lanjut, salah mendapat petunjuk bertingkat, dan percobaan ketiga membacakan kunci jawaban.
5. Untuk Hewan/Buah: narator mengenalkan kata lewat kartu, lalu anak menirukan ucapannya; setelah beberapa kali gangguan suara berturut-turut, berganti ke mode ketuk gambar.
6. Setelah seluruh adegan/kartu selesai, halaman **Tamat**/**Selesai** menampilkan stiker yang didapat (cerita) dan catatan untuk guru.

**Panel "Untuk guru dan orang tua"** ada di sidebar:

| Pengaturan | Kegunaan |
|---|---|
| Batas lulus kecocokan | Menaikkan atau menurunkan ambang skor (bawaan 0,75) |
| Tampilkan detail NLP | Memperlihatkan token bersih, kunci terdekat, dan nilai cosine |
| Ketik jawaban tanpa mikrofon | Untuk demo atau jika mikrofon bermasalah |
| Suara narator lebih pelan | Narator membaca lebih lambat |
| Mikrofon klasik | Memakai `st.audio_input` bawaan Streamlit sebagai pengganti komponen mikrofon anak |

## Cara kerja penilaian jawaban

```
jawaban (teks ASR) → normalisasi → penanda negasi → stopword → stemming
→ question demoting → koreksi ejaan → TF-IDF (kata + n-gram huruf)
→ cosine similarity → skor ≥ 0,75 ? benar : (≥ 0,5625 ? hampir benar : salah)
```

Contoh: untuk pertanyaan *"Ke mana Kancil melompat?"*, jawaban *"Kancil melompat ke punggungnya buaya"* menjadi token `punggung, buaya` dan lulus, sedangkan *"bukan punggung buaya"* menjadi `tidak_punggung, tidak_buaya` dan ditolak. Rinciannya ada di laporan, bagian 6.

Jawaban kartu kata (Hewan/Buah) dinilai berbeda: kemiripan ucapan dicocokkan langsung ke tiap kartu dalam tema yang sama (lihat `modul/flashcard.py`), bukan lewat TF-IDF, karena kosakatanya tertutup (anak hanya mungkin menyebut salah satu kartu di tema itu).

## Daftar korpus

- **Cerita rakyat**: 31 cerita di `korpus/cerita/*.json`, dikelompokkan per wilayah (Jawa, Sumatera, Kalimantan, Sulawesi, Bali dan Nusa Tenggara, Nusantara) dan bisa dicari judulnya di halaman daftar. Tiap cerita berisi beberapa adegan, masing-masing dengan narasi, satu pertanyaan, jawaban utama, dan jawaban lain yang juga diterima. Aturan penulisan dan validasinya ada di `docs/cerita-rakyat/`.
- **Flashcard Hewan**: 33 kartu kata di `korpus/flashcard/hewan.json`.
- **Flashcard Buah**: 32 kartu kata di `korpus/flashcard/buah.json`.

### Leksikon (`korpus/leksikon.json`)

| Daftar | Jumlah | Contoh |
|---|---|---|
| normalisasi | 23 | gak → tidak, bunda → ibu, ijo → hijau |
| pertentangan | 4 | tapi, tetapi, melainkan, namun |
| stopword | 71 | yang, di, ke, itu, kak |
| pengisi | 27 | eh, hmm, menurut, mungkin |
| kata_dasar | 132 | lompat, sungai, jembatan, raksasa |

## Menambah dongeng baru

1. Salin salah satu berkas di `korpus/cerita/`, misalnya menjadi `32_bawang.json`. Angka di depan menentukan urutan, dan sisanya (`bawang`) menjadi kode cerita.
2. Isi `judul`, `asal`, `ajaran`, `warna`, dan daftar `adegan`. Contoh satu adegan:

   ```json
   {
     "narasi": "Bawang Putih mencuci baju di sungai. Tiba-tiba selendangnya hanyut.",
     "tanya": "Apa yang hanyut di sungai?",
     "kunci": ["selendang", "kain"],
     "utama": "selendang",
     "petunjuk": "Kain panjang yang dipakai di bahu.",
     "stiker": "🧣",
     "gambar": {"latar": "sungai", "objek": [
       {"emoji": "👧", "x": 300, "y": 300, "ukuran": 120},
       {"emoji": "🧣", "x": 620, "y": 380, "ukuran": 90}
     ]}
   }
   ```

   - `utama` harus ada di daftar `kunci`.
   - `asal` menentukan wilayah tempat cerita disaring; lihat daftar kata kunci di `modul/daftar.py`.
   - Objek gambar berupa emoji (`"emoji"`), atau gambar buatan sendiri. Ukuran bidang gambar 960 × 480.
3. Tambahkan kata dasar baru dari cerita itu ke `kata_dasar` di `korpus/leksikon.json`, misalnya `selendang` dan `cuci`, agar stemmer mengenali "mencuci" dan "selendangnya".
4. Jalankan `python pengujian/uji_sistem.py`. Kolom yang hilang atau kunci yang tidak bisa dicocokkan langsung dilaporkan.

Menambah kartu kata baru: tambahkan entri di `korpus/flashcard/hewan.json` atau `buah.json`, lihat `KOLOM_KARTU` di `modul/korpus.py` untuk kolom yang wajib diisi.

## Pengujian

```bash
python pengujian/uji_sistem.py              # evaluasi NLP + uji unit, tanpa internet
python pengujian/uji_sistem.py --langsung   # tambah uji Streamlit, gTTS, dan Google ASR sungguhan
python pengujian/uji_sistem.py --json hasil.json   # simpan hasil evaluasi ke berkas JSON

streamlit run pengujian/pratinjau_mikrofon.py   # uji komponen mikrofon anak secara terpisah
streamlit run pengujian/pratinjau_speaker.py    # uji komponen speaker secara terpisah
```

Langkah Google ASR pada `--langsung` memerlukan `ffmpeg` untuk mengubah MP3 menjadi WAV (sudah tersedia di image Docker). Tanpa ffmpeg, langkah itu dilewati.

Hasil evaluasi saat ini (ambang 0,75):

| Set data | Exact match (F1) | Sistem ini (F1) |
|---|---|---|
| A uji, 105 jawaban | 0,310 | 0,992 |
| B bersih, 378 jawaban | 0,286 | 1,000 |
| B berderau (salah ejaan), 318 jawaban | 0,026 | 0,904 |

Data uji ditulis atau dibuat oleh pembuat sistem, bukan rekaman suara anak. Penjelasan lengkapnya ada di laporan, bagian 9.

## Jika ada masalah

| Gejala | Penyebab dan solusi |
|---|---|
| `pip install` gagal memasang streamlit | Versi Python terlalu lama. Periksa dengan `python --version`; minimal 3.11. |
| Suara narator tidak otomatis berbunyi | Peramban memblokir autoplay sebelum ada interaksi. Klik di mana saja pada halaman, lalu tekan play. |
| Mikrofon tidak bisa dipakai | Buka lewat `http://localhost:8501`. Jika dibuka dari komputer lain (termasuk server Docker jarak jauh), peramban mewajibkan HTTPS untuk mikrofon; lihat catatan reverse proxy di bagian Docker. |
| Pesan "Alat pengenal suara belum lengkap" | Di Mac Apple Silicon atau Linux ARM (tanpa Docker), pasang flac (contoh: `brew install flac`). Image Docker sudah menyertakan dependensi suaranya. |
| Suara narator terdengar lebih datar dari biasanya | edge-tts gagal, sehingga aplikasi memakai gTTS atau pyttsx3. Periksa internet, perbarui dengan `python -m pip install -U edge-tts`, dan pastikan jam komputer benar. |
| `tts_demo.py` menampilkan `403 Invalid response status` atau `NoAudioReceived` | Versi edge-tts lama, jam komputer tidak tepat, atau jaringan (proxy, VPN, kampus) memblokir layanan. Coba hotspot HP. Untuk demo, pra-render dengan `--semua` saat jaringan baik. |
| Pesan "Sambungan internetnya sedang terganggu" | Periksa koneksi internet. Untuk demo tanpa internet, nyalakan mode ketik di panel guru. |
| Galat `Korpus ... belum lengkap` saat membuka aplikasi | Ada kolom yang hilang di berkas JSON cerita atau flashcard. Pesannya menyebut nama berkas, nomor adegan/kartu, dan kolomnya. |
| `docker compose up --build` gagal atau container langsung berhenti | Periksa log dengan `docker compose logs -f`. Pastikan port 8501 belum dipakai proses lain di komputer. |

## Rencana pengembangan

Belum diimplementasikan; folder pendukungnya sudah disiapkan.

- Gambar asli untuk kartu flashcard Hewan dan Buah, menggantikan emoji (`aset/gambar/`).
- Tampilan cerita seperti buku anak dengan animasi balik halaman, dan animasi 3D (Three.js) bila perlu (`aset/model3d/`).
- Pra-render audio narasi, pertanyaan, dan umpan balik agar demo tetap lancar tanpa internet.

## Riwayat versi

| Versi | Perubahan |
|---|---|
| 1.0 | Aplikasi Streamlit: dongeng bersuara, penilaian TF-IDF dan cosine, penanganan gangguan suara, panel guru |
| 1.1 | edge-tts menjadi mesin suara utama (cadangan gTTS dan pyttsx3), `tts_demo.py` dengan cache dan pra-render, perapian struktur folder |
| 1.2 | Menu tema (Cerita Rakyat, Hewan, Buah), mode flashcard kartu kata dengan mode ketuk gambar cadangan, korpus diperluas menjadi 31 cerita rakyat dan 65 kartu flashcard, narator diganti menjadi video dengan gelembung bicara, komponen mikrofon dan speaker kustom, saringan wilayah dan pencarian judul cerita, dukungan Docker |

## Laporan

Penjelasan lengkap tentang landasan teori, modul NLP, penanganan kesalahan, daftar fungsi, dan hasil uji ada di [docs/laporan/Laporan_Panggung_Dongeng_Nusantara.pdf](docs/laporan/Laporan_Panggung_Dongeng_Nusantara.pdf).