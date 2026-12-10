# Penjelasan Fitur Celoteh & Penggalan Kode

Dokumen ini merangkum seluruh fitur yang ada pada aplikasi **Celoteh** beserta penggalan kode aktualnya di repositori.

---

## 1. Titik Masuk, Tata Letak Wide, dan Warna Dunia

Aplikasi dibuka melalui `celoteh.py` dengan mode halaman `wide`, penyiapan `st.session_state`, tema warna dinamis (`warna_aktif()`), serta pemasangan sidebar guru, menu audio, dan pemutar backsound persisten sebelum halaman aktif dirender.

**Berkas:** `celoteh.py`

```python
def warna_aktif() -> dict:
    """Warna dunia mengikuti cerita yang dibuka, tema kartu, atau beranda."""
    s = st.session_state
    if s.kode:
        return CERITA[s.kode]["warna"]
    if s.halaman in ("kartu", "selesai_kartu") and s.tema_kartu:
        return WARNA_TEMA[s.tema_kartu]
    return WARNA_BERANDA


def main() -> None:
    st.set_page_config(page_title="Celoteh", page_icon="💬", layout="wide")
    siapkan_state()
    pasang_css(warna_aktif())

    # Pengaturan guru ada di sidebar (bisa dilipat). Dijalankan lebih dulu supaya
    # nilainya sudah terbaca saat st.rerun() dipanggil dari halaman.
    pengaturan_guru()
    menu_volume()
    pasang_backsound()
    HALAMAN[st.session_state.halaman]()
```

---

## 2. Beranda, Kredit Pembuat, dan Daftar Cerita

Halaman beranda menampilkan tiga tema utama (**Cerita Rakyat**, **Hewan**, **Buah**) dan blok kredit pembuat di bagian bawah. Pada halaman daftar cerita, pengguna dapat menyaring cerita menurut wilayah asal maupun kata kunci judul, atau memilih cerita acak dengan tombol **Kejutkan aku!**.

**Berkas:** `modul/halaman.py`, `modul/daftar.py`

```python
def halaman_beranda() -> None:
    st.html(judul_balok("CELOTEH") + '<p class="anak-judul">Mau belajar apa hari ini?</p>')
    tema = [
        ("Cerita Rakyat", f'{len(CERITA)} cerita', "pilih_tema_rakyat", lambda: ke_daftar(), "📖"),
        ("Hewan", f'{len(FLASHCARD["hewan"]["kartu"])} kartu', "pilih_tema_hewan", lambda: mulai_kartu("hewan"), "🐾"),
        ("Buah", f'{len(FLASHCARD["buah"]["kartu"])} kartu', "pilih_tema_buah", lambda: mulai_kartu("buah"), "🍎"),
    ]
    for wadah, (nama, keterangan, kunci, aksi, ikon) in zip(st.columns(3, gap="medium"), tema):
        with wadah:
            kertas(
                f'<div class="tema-ikon" aria-hidden="true">{ikon}</div>'
                f'<h3>{html.escape(nama)}</h3><p>{html.escape(keterangan)}</p>',
                "kartu-tema"
            )
            st.button("Pilih", key=kunci, type="primary", width="stretch", on_click=aksi)
    st.html(
        '<div class="kredit-beranda" role="contentinfo">'
        '<p class="kredit-judul">Dibuat oleh</p>'
        '<p class="kredit-nama">'
        'Thomas Aquinas Ryan Wisnu Adi (71230975) · '
        'Putu Gde Kenzie Carlen Mataram (71230994) · '
        'Yehezkiel Darren Putra Wardoyo (71231023)'
        '</p>'
        '<p class="kredit-info">Tugas Pemrograman Akhir NLP · UKDW</p>'
        '</div>'
    )
```

```python
def saring(daftar: list, wilayah: str, kata: str) -> list:
    kata = kata.casefold().strip()
    return [
        (kode, cerita) for kode, cerita in daftar
        if (wilayah == "Semua" or wilayah_dari_asal(cerita["asal"]) == wilayah)
        and kata in cerita["judul"].casefold()
    ]
```

---

## 3. Panggung 2 Kolom dan Narator Video 1:1 (Chroma-Key)

Di desktop, halaman cerita dibagi menjadi dua kolom `[1.6, 1]`: panel ilustrasi + narator berada di kolom kiri (`panggung`), sedangkan pemutar suara, mikrofon, dan tombol aksi berada di kolom kanan (`kontrol`). Video narator berukuran `1280×720` dipotong persegi `1:1` di tengah oleh canvas peramban (`360×360`) lalu warna latar hijaunya dihapus per piksel, dan pesan umpan balik hanya tampil sekali di gelembung narator.

**Berkas:** `aset/narator/narator-video.js`, `modul/narator_video.py`, `modul/halaman.py`

```javascript
      if (w && h) {
        const sisi = Math.min(w, h);
        const sx = Math.floor((w - sisi) / 2);
        const sy = Math.floor((h - sisi) / 2);
        const ukuran = Math.min(sisi, 360);
        if (kanvas.width !== ukuran || kanvas.height !== ukuran) {
          kanvas.width = ukuran;
          kanvas.height = ukuran;
        }
        konteks.drawImage(video, sx, sy, sisi, sisi, 0, 0, ukuran, ukuran);
        const frame = konteks.getImageData(0, 0, ukuran, ukuran);
        const piksel = frame.data;
        for (let i = 0; i < piksel.length; i += 4) {
          const r = piksel[i];
          const g = piksel[i + 1];
          const b = piksel[i + 2];
          // Seberapa "hijau" piksel ini dibanding kedua kanal lain.
          const kehijauan = g - Math.max(r, b);
          if (kehijauan <= AMBANG) continue;
          if (kehijauan >= AMBANG + LEMBUT) {
            piksel[i + 3] = 0;
          } else {
            // Tepi lembut supaya garis karakter tidak bergerigi.
            piksel[i + 3] = Math.round(255 * (1 - (kehijauan - AMBANG) / LEMBUT));
            // Kurangi tumpahan hijau pada piksel semi-transparan.
            piksel[i + 1] = Math.round(Math.max(r, b) + (g - Math.max(r, b)) * 0.25);
          }
        }
        konteks.putImageData(frame, 0, 0);
      }
```

```python
def narator_cerita(keadaan: str, teks: str = "", durasi_bicara: float = 0.0, status: str = "") -> None:
    """Narator video beserta gelembung bicaranya.

    Video berlatar hijau digambar ke canvas dengan latar dibuang (narator_video.py),
    lalu gelembung teks dirender terpisah lewat st.markdown agar HTML-nya utuh.
    Gelembung adalah satu-satunya tempat teks narasi, pertanyaan, dan ajakan,
    supaya tidak ada teks ganda.
    """
    kelas = f" {status}" if status in {"benar", "hampir", "salah", "kunci", "ulang"} else ""
    kiri, kanan = st.columns([1, 2.1], vertical_alignment="center", gap="small")
    with kiri:
        tampilkan_narator(keadaan, lebar=180)
    with kanan:
        if teks.strip():
            st.markdown(f'<div class="gelembung narator-teks{kelas}"><p>{html.escape(teks.strip())}</p></div>',
                        unsafe_allow_html=True)
```

---

## 4. TTS Berlapis dan Pilihan Suara Narator

Sistem menyediakan 4 opsi suara di `PILIHAN_SUARA` (`piper`, `id-ID-GadisNeural`, `id-ID-ArdiNeural`, `gtts`) dengan `piper` sebagai bawaan luring. `buat_suara()` mencoba mesin sesuai pilihan pengguna lebih dulu, lalu otomatis berpindah ke mesin cadangan hingga `pyttsx3` bila jaringan atau model tidak tersedia.

**Berkas:** `modul/konfigurasi.py`, `modul/tts.py`

```python
PILIHAN_SUARA = {
    "piper": "Piper (Luring)",
    "id-ID-GadisNeural": "Gadis (Perempuan, daring)",
    "id-ID-ArdiNeural": "Ardi (Laki-laki, daring)",
    "gtts": "Google TTS (Daring)",
}
SUARA_BAWAAN = "piper"
```

```python
def buat_suara(teks: str, pelan: bool = False, suara: str | None = None) -> tuple[bytes | None, str]:
    """Mengembalikan (data_audio, format). data_audio None jika semua mesin TTS gagal."""
    pilihan = suara or SUARA_BAWAAN
    if pilihan in ("id-ID-GadisNeural", "id-ID-ArdiNeural"):
        urutan = [
            (lambda: _suara_edge(teks, pelan, pilihan), "audio/mpeg"),
            (lambda: _suara_piper(teks, pelan), "audio/wav"),
            (lambda: _suara_gtts(teks, pelan), "audio/mpeg"),
        ]
    elif pilihan == "gtts":
        urutan = [
            (lambda: _suara_gtts(teks, pelan), "audio/mpeg"),
            (lambda: _suara_piper(teks, pelan), "audio/wav"),
            (lambda: _suara_edge(teks, pelan, SUARA_TTS), "audio/mpeg"),
        ]
    else:
        urutan = [
            (lambda: _suara_piper(teks, pelan), "audio/wav"),
            (lambda: _suara_edge(teks, pelan, SUARA_TTS), "audio/mpeg"),
            (lambda: _suara_gtts(teks, pelan), "audio/mpeg"),
        ]
    for mesin, fmt in urutan:
        try:
            return mesin(), fmt
        except Exception:   # model belum diunduh, internet putus, atau gagal sintesis
            continue
    return _suara_pyttsx3(teks), "audio/wav"
```

---

## 5. Pemutar Suara Narator dan Sinkronisasi Audio

Komponen `speaker_anak` memutar audio hasil TTS dengan kontrol volume (`atur_vol_narator`), mengirim event `celoteh-audio` (`sumber: "narator"`) agar backsound mengecil sementara narator berbicara, dan melaporkan kejadian `"selesai"` ke Python supaya mikrofon otomatis terbuka tepat setelah narasi selesai.

**Berkas:** `aset/speaker/speaker.js`, `modul/halaman.py`

```javascript
  const kabariNarator = (aktif) =>
    window.dispatchEvent(new CustomEvent("celoteh-audio", { detail: { sumber: "narator", aktif } }));

  const pasang = (baru) => {
    status = baru;
    akar.dataset.status = baru;
    label.textContent = LABEL[baru] || LABEL.siap;
    tombol.setAttribute("aria-label", LABEL[baru] || LABEL.siap);
    kabariNarator(baru === "memutar");
  };
```

```python
def _narasi_selesai(kunci: str, hasil: str | None) -> bool:
    """Mengingat bahwa narasi untuk kunci ini sudah habis.

    Kejadian "selesai" dari komponen speaker hanya hidup satu rerun. Tanpa latch,
    rekaman yang datang pada rerun berikutnya akan dibuang dan tidak pernah sampai
    ke transkripsi.
    """
    selesai = st.session_state.setdefault("_narasi_selesai", {})
    if hasil == "selesai":
        selesai[kunci] = True
    return selesai.get(kunci, False)
```

---

## 6. Mikrofon Anak di Peramban dan Deteksi Hening

Komponen `mikrofon_anak` merekam audio langsung di peramban via `AudioWorklet` (cadangan `ScriptProcessor`), mengkalibrasi kebisingan latar selama `300 ms`, menghentikan rekaman otomatis bila hening `1,6` detik setelah ucapan, lalu mengirim WAV `16 kHz` mono `16-bit` ke Python. Sebelum `getUserMedia()` dipanggil, mikrofon memancarkan event `celoteh-audio` (`sumber: "mik"`) agar backsound langsung ter-mute.

**Berkas:** `aset/mikrofon/mikrofon.js`

```javascript
  const kabariMik = (aktif) =>
    window.dispatchEvent(new CustomEvent("celoteh-audio", { detail: { sumber: "mik", aktif } }));

  const mulai = async () => {
    if (sesi || status !== "siap") return;
    pasang("memproses");
    kabariMik(true);

    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch (_) {
      kabariMik(false);
      pasang("siap");
      kirim("izin_ditolak", {});
      return;
    }
```

---

## 7. Pemeriksaan Audio Pra-ASR dan Transkripsi Google

Sebelum memanggil API Google Speech Recognition, `periksa_audio()` menyaring berkas rusak, terlalu pendek (`< 0,45` detik), atau hening (`RMS < 0,006`), serta menandai `ujung_terpotong` bila energi `150 ms` terakhir masih tinggi. `transkripsi()` meminta seluruh kandidat hipotesis (`show_all=True`) dan menangkap setiap galat jaringan/pustaka menjadi kategori `gangguan` yang ramah anak.

**Berkas:** `modul/asr.py`

```python
def periksa_audio(data_wav: bytes) -> dict:
    try:
        with wave.open(io.BytesIO(data_wav), "rb") as wav:
            kanal, lebar, laju = wav.getnchannels(), wav.getsampwidth(), wav.getframerate()
            bingkai = wav.getnframes()
            mentah = wav.readframes(bingkai)
    except (wave.Error, EOFError, ValueError):
        return gangguan("rusak")

    if bingkai == 0 or laju == 0:
        return gangguan("terpotong")
    if lebar not in FORMAT_PCM:
        return {"gangguan": None, "durasi": bingkai / laju, "rms": 1.0, "ujung_terpotong": False}
    tipe, nol, skala = FORMAT_PCM[lebar]
    sinyal = (np.frombuffer(mentah, dtype=tipe).astype(np.float64) - nol) / skala

    if kanal > 1:
        sinyal = sinyal.reshape(-1, kanal).mean(axis=1)
    durasi = len(sinyal) / laju
    if durasi < DURASI_MINIMUM:
        return gangguan("terpotong")

    rms = float(np.sqrt(np.mean(sinyal**2)))
    if rms < RMS_MINIMUM:
        return gangguan("kosong")

    # Bandingkan energi 150 ms terakhir dengan energi seluruh rekaman.
    rms_ekor = float(np.sqrt(np.mean(sinyal[-int(0.15 * laju):] ** 2)))
    return {"gangguan": None, "durasi": durasi, "rms": rms, "ujung_terpotong": rms_ekor >= 0.9 * rms}
```

---

## 8. Penilaian NLP Cerita Rakyat (TF-IDF + Cosine Similarity)

Jawaban anak tidak dinilai dengan pencocokan persis (*exact match*), melainkan lewat praproses bahasa Indonesia (normalisasi lisan, penanda negasi `tidak_X`, pembuangan stopword/pengisi, stemmer kamus, *question demoting*, dan koreksi ejaan `difflib`), lalu dihitung kemiripan cosine TF-IDF kata (`bobot 0,60`) dan n-gram huruf `2..4` (`bobot 0,40`) per jendela kata untuk seluruh hipotesis *n-best* ASR.

**Berkas:** `modul/nlp.py`

```python
def nilai_jawaban(
    jawaban: str,
    pertanyaan: str,
    daftar_kunci: list[str],
    kode_cerita: str,
    ambang: float = AMBANG_LULUS,
    bobot_kata: float = BOBOT_KATA,
) -> dict:
    kata_soal = token_pertanyaan(pertanyaan)
    token_jawab = praproses(jawaban, kata_soal)
    if not token_jawab:
        return hasil_nlp(jawaban)  # hanya berisi kata pengisi atau mengulang pertanyaan

    # Kunci jawaban diproses dengan pipeline yang sama dengan jawaban anak.
    kunci_bersih = {k: praproses(k, kata_soal) for k in daftar_kunci}
    kosakata_kunci = {t for token in kunci_bersih.values() for t in token}
    token_jawab = koreksi_ejaan(token_jawab, kosakata_kunci)
    hasil = hasil_nlp(jawaban, token_jawab)
    teks_jawaban = " ".join(token_jawab)

    korpus = [*korpus_cerita(kode_cerita), *(" ".join(t) for t in kunci_bersih.values()), teks_jawaban]
    vektor_kata = TfidfVectorizer(analyzer="word", token_pattern=r"\S+", lowercase=False, sublinear_tf=True)
    vektor_huruf = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), lowercase=False, sublinear_tf=True)
    vektor_kata.fit(korpus)
    vektor_huruf.fit(korpus)

    for kunci_asli, token_kunci in kunci_bersih.items():
        # Aturan negasi: "bukan batu" tidak boleh lulus untuk kunci "batu".
        if any(f"tidak_{t}" in token_jawab for t in token_kunci):
            continue

        panjang = max(1, len(token_kunci))
        jendela = [teks_jawaban] + [
            " ".join(token_jawab[i: i + panjang])
            for i in range(max(1, len(token_jawab) - panjang + 1))
        ]
        teks_kunci = [" ".join(token_kunci)]

        cos_kata = cosine_similarity(vektor_kata.transform(jendela), vektor_kata.transform(teks_kunci)).ravel()
        cos_huruf = cosine_similarity(vektor_huruf.transform(jendela), vektor_huruf.transform(teks_kunci)).ravel()
        skor_jendela = bobot_kata * cos_kata + (1 - bobot_kata) * cos_huruf

        terbaik = int(np.argmax(skor_jendela))
        if skor_jendela[terbaik] > hasil["skor"]:
            hasil.update(skor=float(skor_jendela[terbaik]), cos_kata=float(cos_kata[terbaik]),
                         cos_huruf=float(cos_huruf[terbaik]), kunci_terdekat=kunci_asli)

    hasil["lulus"] = hasil["skor"] >= ambang
    hasil["hampir"] = not hasil["lulus"] and hasil["skor"] >= ambang * RASIO_HAMPIR
    return hasil
```

---

## 9. Keputusan Kuis Bertingkat dan Penanganan Gangguan

`putuskan()` mengubah skor NLP menjadi umpan balik ramah anak: pujian acak saat benar, minta ulang tanpa mengurangi kesempatan saat rekaman terpotong atau keyakinan rendah (`< 0,40`), petunjuk makna pada salah pertama, huruf awal pada salah kedua, dan membacakan kunci jawaban pada percobaan ketiga.

**Berkas:** `modul/kuis.py`

```python
def putuskan(
    hasil: dict,
    adegan: dict,
    percobaan_sebelumnya: int,
    nomor_adegan: int = 0,
    keyakinan: float | None = None,
    ujung_terpotong: bool = False,
) -> dict:
    """Mengubah skor NLP menjadi umpan balik. Fungsi murni sehingga mudah diuji."""
    if hasil["lulus"]:
        pujian = PUJIAN[nomor_adegan % len(PUJIAN)]
        return keputusan("benar", f"{pujian} Jawabannya memang {adegan['utama']}.", True, False)

    # Jawaban salah yang mungkin akibat gangguan ASR tidak dihitung sebagai kesalahan anak.
    if ujung_terpotong and not hasil["hampir"]:
        return keputusan("ulang", PESAN_GANGGUAN["terpotong"], False, False)
    if keyakinan is not None and keyakinan < KEYAKINAN_MINIMUM and not hasil["hampir"]:
        return keputusan("ulang", PESAN_GANGGUAN["kurang_yakin"], False, False)

    percobaan = percobaan_sebelumnya + 1
    if percobaan >= MAKS_PERCOBAAN:
        pesan = (f"Tidak apa-apa, kamu sudah berusaha. Jawabannya adalah {adegan['utama']}. "
                 "Yuk, kita lanjutkan ceritanya!")
        return keputusan("kunci", pesan, True, True)
    # Petunjuk bertingkat: mula-mula makna, lalu huruf awal untuk mengenalkan keaksaraan.
    petunjuk = adegan["petunjuk"]
    if percobaan > 1:
        petunjuk += f" Jawabannya dimulai dengan huruf {adegan['utama'][0].upper()}."
    jenis, awalan = ("hampir", "Hampir benar!") if hasil["hampir"] else ("salah", "Belum tepat, tidak apa-apa.")
    return keputusan(jenis, f"{awalan} {petunjuk} Coba lagi, ya!", False, True)
```

---

## 10. Mode Flashcard Hewan dan Buah

Pada flashcard, kartu selalu tampil di atas narator. Tahap `kenal` otomatis masuk ke tahap `ucap` setelah suara perkenalan selesai (atau lewat tombol **Aku siap menjawab**). Di tahap `ucap`, teks kata di bawah gambar disembunyikan pada percobaan pertama (`percobaan == 0`) dan dimunculkan bila anak salah menjawab (`percobaan > 0`), lalu ucapan anak dicocokkan langsung ke seluruh kosakata tema lewat `cocokkan_kata()`. Bila mikrofon terganggu 3 kali, muncul mode cadangan **ketuk gambar**.

**Berkas:** `modul/halaman.py`, `modul/flashcard.py`

```python
def _panel_kartu(kartu: dict, tampilkan_kata: bool = True) -> None:
    kata_html = f'<p class="kata-besar">{html.escape(kartu["kata"])}</p>' if tampilkan_kata else ""
    kertas(f'<div class="kartu-kata">{gambar_kartu(kartu)}{kata_html}</div>')


def tahap_kenal(kartu: dict, panggung, kontrol) -> None:
    with panggung:
        narator_cerita("melambai", kartu["kalimat"], perkirakan_durasi(kartu["kalimat"]))
    with kontrol:
        if putar_suara(kartu["kalimat"]) == "selesai":
            ke_ucap()
            st.rerun()
        st.button("Aku siap menjawab", key="tombol_mau_bilang", type="primary", width="stretch", on_click=ke_ucap)
```

```python
    panggung, kontrol = st.columns([1.6, 1], gap="large")
    tampilkan_kata = s.tahap_kartu != "ucap" or s.percobaan > 0
    with panggung:
        _panel_kartu(kartu, tampilkan_kata=tampilkan_kata)
```

---

## 11. Backsound Persisten, Ducking, dan Auto-Mute Mikrofon

Pemutar backsound menyimpan objek `Audio` pada `window.__celotehBgm` sehingga musik latar tidak terputus saat Streamlit melakukan *rerun*. Lagu otomatis berganti antara `utama.mp3` dan `hitung_mundur.mp3` (saat tahap `tanya`/`ucap`), efek suara (`mulai`, `berhasil`, `gagal`) dipicu melalui `picu_sfx()`, volume BGM mengecil menjadi `35%` saat narator berbicara (*ducking*), dan seluruh BGM/SFX langsung di-mute saat mikrofon aktif.

**Berkas:** `modul/backsound.py`, `aset/backsound-pemutar/backsound.js`

```python
def mode_backsound() -> str:
    """Menentukan lagu latar sesuai tahap halaman aktif."""
    s = st.session_state
    if (s.halaman == "cerita" and s.tahap == "tanya") or (s.halaman == "kartu" and s.tahap_kartu == "ucap"):
        return "hitung_mundur"
    return "utama"
```

```javascript
  const terapkan = () => {
    if (st.mikAktif || st.vol <= 0) {
      st.bgm.muted = true;
      st.bgm.volume = 0;
      st.sfx.muted = true;
      st.sfx.volume = 0;
      if (st.vol <= 0 && !st.bgm.paused) st.bgm.pause();
      return;
    }
    st.bgm.muted = false;
    st.sfx.muted = false;
    st.bgm.volume = st.naratorAktif ? st.vol * 0.35 : st.vol;
    st.sfx.volume = Math.min(1, st.vol * 1.15);
    if (st.bgm.paused && st.bgm.src) st.bgm.play().catch(() => {});
  };
```

---

## 12. Menu Audio Pop-Up, Panel Guru, dan Umpan Balik Hasil

Pengguna dapat mengatur volume backsound, volume narator, dan memilih suara narator dari tombol pop-up **`🔊 Audio`** di kanan atas. Sidebar **"Untuk guru dan orang tua"** tetap menyediakan batas lulus kecocokan, detail skor NLP, mode ketik tanpa mikrofon, suara narator lebih pelan, dan mikrofon klasik. Pada akhir jawaban, `kartu_banding()` menampilkan perbandingan ucapan anak vs kunci disertai meter kecocokan, sedangkan halaman tamat merangkum stiker dan tabel hasil guru.

**Berkas:** `modul/komponen.py`

```python
def menu_volume() -> None:
    """Menu pop-up pengaturan audio (volume backsound, volume narator, dan pilihan suara)."""
    _, kanan = st.columns([6, 1])
    with kanan:
        with st.popover("🔊 Audio", width="stretch"):
            st.slider("Volume backsound", 0.0, 1.0, step=0.05, key="atur_vol_bgm")
            st.slider("Volume narator", 0.0, 1.0, step=0.05, key="atur_vol_narator")
            st.selectbox("Suara narator", list(PILIHAN_SUARA), format_func=PILIHAN_SUARA.__getitem__, key="atur_suara")
```
