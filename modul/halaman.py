# -*- coding: utf-8 -*-
"""Halaman aplikasi: menu tema, daftar cerita, cerita (tahap dengar, tanya, hasil), dan tamat.
"""

from __future__ import annotations

import html
import random

import streamlit as st

from modul.daftar import potong_halaman, saring
from modul.flashcard import gambar_kartu, pengecoh
from modul.ilustrasi import gambar_adegan
from modul.komponen import judul_balok, kartu_banding, kertas, panel_detail_nlp, papan_stiker
from modul.konfigurasi import FOLDER, MAKS_GANGGUAN_SUARA
from modul.korpus import CERITA, FLASHCARD
from modul.mikrofon import perekam, perkirakan_durasi
from modul.narator_video import tampilkan_narator
from modul.status import (
    adegan_aktif, kartu_aktif, kartu_berikutnya, ke_adegan_berikutnya, ke_beranda, ke_daftar,
    ke_pertanyaan, ke_ucap, lewati_pertanyaan, mulai_cerita, mulai_kartu, proses_kata, proses_teks,
    tangani_rekaman, tangani_rekaman_kartu, tetapkan_gangguan,
)
from modul.tts import putar_suara

WILAYAH = ("Semua", "Jawa", "Sumatera", "Kalimantan", "Sulawesi", "Bali dan Nusa Tenggara", "Nusantara")
PER_HALAMAN = 6


def ganti_saringan(wilayah: str) -> None:
    st.session_state.update(wilayah=wilayah, nomor_halaman=1, pilih_wilayah_mobile=wilayah)


def _ubah_saringan_mobile() -> None:
    ganti_saringan(st.session_state.pilih_wilayah_mobile)


def pindah_halaman(nomor: int) -> None:
    st.session_state.nomor_halaman = nomor


def kejutkan_aku() -> None:
    mulai_cerita(random.choice(list(CERITA)))


def _ikon_tema(slug: str, emoji: str, alt: str) -> str:
    for ekst in (".webp", ".png", ".jpg"):
        if (FOLDER / "static" / "gambar" / "menu" / f"{slug}{ekst}").is_file():
            return f'<img class="tema-gambar" src="/app/static/gambar/menu/{slug}{ekst}" alt="{html.escape(alt)}">'
    return f'<div class="tema-ikon" aria-hidden="true">{emoji}</div>'


def halaman_beranda() -> None:
    st.html(judul_balok("CELOTEH") + '<p class="anak-judul">Mau belajar apa hari ini?</p>')
    tema = [
        ("Cerita Rakyat", f'{len(CERITA)} cerita', "pilih_tema_rakyat", lambda: ke_daftar(), "cerita_rakyat", "📖"),
        ("Hewan", f'{len(FLASHCARD["hewan"]["kartu"])} kartu', "pilih_tema_hewan", lambda: mulai_kartu("hewan"), "hewan", "🐾"),
        ("Buah", f'{len(FLASHCARD["buah"]["kartu"])} kartu', "pilih_tema_buah", lambda: mulai_kartu("buah"), "buah", "🍎"),
    ]
    with st.container(key="baris_tema"):
        for wadah, (nama, keterangan, kunci, aksi, slug, ikon) in zip(st.columns(3, gap="medium"), tema):
            with wadah:
                kertas(
                    f'{_ikon_tema(slug, ikon, nama)}'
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


def kartu_cerita(kode: str, cerita: dict) -> None:
    with st.container(key=f"kartu_{kode}"):
        kertas(f'{gambar_adegan(kode, 0)}<h3>{html.escape(cerita["judul"])}</h3>'
               f'<p>{html.escape(cerita["asal"])}</p>', "kartu-cerita")
        st.button("Dengarkan", key=f"pilih_{kode}", type="primary", width="stretch",
                  on_click=mulai_cerita, args=(kode,))


def halaman_daftar() -> None:
    s = st.session_state
    st.html(judul_balok("CERITA") + '<p class="anak-judul">Pilih cerita yang mau kamu dengar!</p>')

    with st.container(key="baris_aksi_daftar"):
        kiri, kanan = st.columns([1, 1])
        with kiri:
            st.button("Menu tema", key="tombol_menu", width="stretch", on_click=ke_beranda)
        with kanan:
            st.button("Kejutkan aku!", key="tombol_kejut", type="primary", width="stretch", on_click=kejutkan_aku)

    with st.container(key="baris_filter"):
        for wadah, wilayah in zip(st.columns(7, gap="small"), WILAYAH):
            with wadah:
                aktif = s.wilayah == wilayah
                st.button(
                    wilayah,
                    key=f"saring_{wilayah}",
                    type="primary" if aktif else "secondary",
                    width="stretch",
                    on_click=ganti_saringan,
                    args=(wilayah,),
                )

    with st.container(key="baris_filter_mobile"):
        st.selectbox(
            "Filter wilayah",
            WILAYAH,
            index=WILAYAH.index(s.wilayah),
            key="pilih_wilayah_mobile",
            label_visibility="collapsed",
            on_change=_ubah_saringan_mobile,
        )

    semua = saring(list(CERITA.items()), s.wilayah, s.kata_cari)
    if not semua:
        kertas('<p class="bacaan">Belum ada cerita yang cocok. Coba kata lain, ya.</p>')
    isi, total = potong_halaman(semua, s.nomor_halaman, PER_HALAMAN)
    for awal in range(0, len(isi), 3):
        for wadah, (kode, cerita) in zip(st.columns(3, gap="medium"), isi[awal:awal + 3]):
            with wadah:
                kartu_cerita(kode, cerita)

    with st.container(key="baris_paginasi"):
        kiri, tengah, kanan = st.columns([1, 1, 1], vertical_alignment="center")
        with kiri:
            st.button("Sebelumnya", key="tombol_sebelum", width="stretch", disabled=s.nomor_halaman <= 1,
                      on_click=pindah_halaman, args=(s.nomor_halaman - 1,))
        with tengah:
            st.html(f'<p class="kecil" style="text-align:center">Halaman {s.nomor_halaman} dari {total}</p>')
        with kanan:
            st.button("Berikutnya", key="tombol_berikut", width="stretch", disabled=s.nomor_halaman >= total,
                      on_click=pindah_halaman, args=(s.nomor_halaman + 1,))

    with st.expander("Untuk orang tua dan guru"):
        st.text_input("Cari judul cerita", key="kata_cari", on_change=ganti_saringan, args=(s.wilayah,))


# ---- Mikrofon: komponen baru, dengan perekam klasik sebagai cadangan ----------

PESAN_IZIN = "Mikrofonnya belum menyala. Minta izin mikrofon di peramban, ya. Nanti kita coba lagi!"


def _mikrofon_klasik(kunci: str, status: str = "siap", tunda_detik: float = 0.0) -> bytes | None:
    """Perekam cadangan bawaan Streamlit (st.audio_input), tanpa suntikan CSS."""
    rekaman = st.audio_input("Rekam jawabanmu", key=f"mic_{kunci}", label_visibility="collapsed",
                             disabled=status != "siap")
    return rekaman.getvalue() if rekaman is not None else None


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


def _dengar(kunci: str, tunda_detik: float, rekam, tangani) -> bool:
    """Satu tempat untuk semua hasil perekaman: bytes, "hening", "izin_ditolak", atau None.

    Mengembalikan True bila state berubah dan halaman perlu rerun.
    """
    hasil = rekam(kunci, "siap" if tunda_detik <= 0 else "nonaktif", tunda_detik)
    if hasil is None:
        return False
    if isinstance(hasil, bytes):
        with st.spinner("Sebentar, aku dengarkan dulu..."):
            tangani(hasil)
    elif hasil == "hening":
        tetapkan_gangguan("hening")
    else:
        st.warning(PESAN_IZIN)
        return False
    st.rerun()
    return True


def narator_cerita(keadaan: str, teks: str = "", durasi_bicara: float = 0.0, status: str = "") -> None:
    """Narator video beserta gelembung bicaranya.

    Video berlatar hijau digambar ke canvas dengan latar dibuang (narator_video.py),
    lalu gelembung teks dirender terpisah lewat st.markdown agar HTML-nya utuh.
    Gelembung adalah satu-satunya tempat teks narasi, pertanyaan, dan ajakan,
    supaya tidak ada teks ganda.
    """
    kelas = f" {status}" if status in {"benar", "hampir", "salah", "kunci", "ulang"} else ""
    with st.container(key="baris_narator"):
        kiri, kanan = st.columns([1, 2.1], vertical_alignment="center", gap="small")
        with kiri:
            tampilkan_narator(keadaan, lebar=180)
        with kanan:
            if teks.strip():
                st.markdown(f'<div class="gelembung narator-teks{kelas}"><p>{html.escape(teks.strip())}</p></div>',
                            unsafe_allow_html=True)


def tahap_dengar(cerita: dict, adegan: dict, panggung, kontrol) -> None:
    """Narasi pembuka. Saat ini hanya speaker yang tampil, mikrofon belum muncul."""
    with panggung:
        narator_cerita("bicara", adegan["narasi"], perkirakan_durasi(adegan["narasi"]))
    with kontrol:
        if putar_suara(adegan["narasi"]) == "selesai":
            # Narasi habis (atau tidak dapat diputar): langsung ke pertanyaan tanpa
            # menunggu anak menekan tombol.
            ke_pertanyaan()
            st.rerun()
        st.button("Aku siap menjawab", key="tombol_siap", type="primary", width="stretch", on_click=ke_pertanyaan)


def tahap_tanya(cerita: dict, adegan: dict, panggung, kontrol) -> None:
    s = st.session_state
    balasan = s.balasan

    if balasan:
        pose = {"benar": "benar", "hampir": "menyemangati"}.get(balasan["jenis"], "bingung")
        teks_narator = balasan["pesan"]
        teks_suara = balasan["pesan"]
    else:
        pose = "mendengar"
        teks_narator = adegan["tanya"]
        teks_suara = adegan["tanya"]

    with panggung:
        narator_cerita(pose, teks_narator, perkirakan_durasi(teks_narator),
                       status=balasan["jenis"] if balasan else "")

    with kontrol:
        # Satu baris: speaker dan mikrofon berdampingan, keduanya selebar kolom.
        # Mikrofon mulai "nonaktif" (menunggu) dan baru terbuka setelah suara habis.
        kunci_mik = f"tanya_{s.kode}_{s.indeks}_{s.nonce_mic}"
        with st.container(key="baris_suara_mik"):
            kolom_suara, kolom_mik = st.columns(2, gap="small")
            with kolom_suara:
                siap = _narasi_selesai(kunci_mik, putar_suara(teks_suara))
            rekam = _mikrofon_klasik if s.mikrofon_klasik else perekam
            with kolom_mik:
                # Hasil rekaman SELALU dibaca, walau narasi baru saja selesai di rerun lain.
                # Selama narasi berjalan, mikrofon tetap terkunci (nonaktif) tanpa tunda,
                # lalu terbuka pada rerun ketika latch _narasi_selesai sudah bernilai True.
                _dengar(kunci_mik, 0.0 if siap else -1.0, rekam, tangani_rekaman)

        if balasan:
            kartu_banding(balasan, adegan, tampilkan_kunci=False)
            panel_detail_nlp(balasan)

        if s.atur_ketik:
            teks = st.text_input("Jawaban anak", key=f"ketik_{s.kode}_{s.indeks}_{s.nonce_mic}")
            if st.button("Kirim jawaban", key="tombol_kirim") and teks.strip():
                proses_teks([teks.strip()])
                st.rerun()

        if balasan and balasan["jenis"] != "ulang":
            with st.expander("Dengar pertanyaannya lagi"):
                st.html(f'<p class="kecil">{html.escape(adegan["tanya"])}</p>')
                putar_suara(adegan["tanya"], autoplay=False, kunci="ulang")

        if s.gangguan >= MAKS_GANGGUAN_SUARA:
            st.button("Lewati pertanyaan ini", key="tombol_lewati", width="stretch", on_click=lewati_pertanyaan)


def tahap_hasil(cerita: dict, adegan: dict, panggung, kontrol) -> None:
    s = st.session_state
    pose = {"benar": "benar", "hampir": "menyemangati"}.get(s.balasan["jenis"], "bingung")
    with panggung:
        narator_cerita(pose, s.balasan["pesan"], perkirakan_durasi(s.balasan["pesan"]),
                       status=s.balasan["jenis"])
    with kontrol:
        kartu_banding(s.balasan, adegan, tampilkan_kunci=True)
        panel_detail_nlp(s.balasan)
        putar_suara(s.balasan["pesan"])
        akhir = s.indeks + 1 >= len(cerita["adegan"])
        st.button("Lihat stikerku" if akhir else "Lanjut cerita", key="tombol_lanjut", type="primary",
                  width="stretch", on_click=ke_adegan_berikutnya)


def halaman_cerita() -> None:
    s = st.session_state
    with st.container(key="baris_atas_cerita"):
        kiri, kanan = st.columns([5, 1], vertical_alignment="center")
        with kiri:
            papan_stiker()
        with kanan:
            st.button("Ganti cerita", key="tombol_ganti", width="stretch", on_click=ke_daftar)

    with st.container(key="baris_panggung"):
        panggung, kontrol = st.columns([1.6, 1], gap="large")
        with panggung:
            st.html(gambar_adegan(s.kode, s.indeks))
        tahap = {"dengar": tahap_dengar, "tanya": tahap_tanya, "hasil": tahap_hasil}[s.tahap]
        tahap(CERITA[s.kode], adegan_aktif(), panggung, kontrol)


def halaman_tamat() -> None:
    s = st.session_state
    cerita = CERITA[s.kode]
    didapat = {r["indeks"] for r in s.riwayat if r["status"] == "benar"}
    pesan = (f"Hebat, ceritanya sudah tamat! Kamu mendapat {len(didapat)} stiker dari "
             f"{len(cerita['adegan'])}. {cerita['ajaran']}")

    st.html(judul_balok("TAMAT"))
    stiker = "".join(
        f'<span>{a["stiker"]}</span>' if i in didapat else f'<span class="kosong">{a["stiker"]}</span>'
        for i, a in enumerate(cerita["adegan"])
    )
    with st.container(key="baris_panggung"):
        panggung, kontrol = st.columns([1.6, 1], gap="large")
        with panggung:
            narator_cerita("benar", pesan, perkirakan_durasi(pesan), status="benar")
            kertas(f'<div class="buku-stiker">{stiker}</div>')
        with kontrol:
            putar_suara(pesan)
            with st.container(key="baris_aksi_tamat"):
                kiri, kanan = st.columns(2)
                with kiri:
                    st.button("Ulangi cerita", key="tombol_ulang", type="primary", width="stretch", on_click=mulai_cerita, args=(s.kode,))
                with kanan:
                    st.button("Pilih cerita lain", key="tombol_lain", width="stretch", on_click=ke_daftar)

    baris = "".join(
        f'<tr><td>{html.escape(r["tanya"])}</td><td>{html.escape(r["dengar"])}</td>'
        f'<td>{html.escape(r["kunci"])}</td><td>{r["skor"] * 100:.0f}%</td><td>{html.escape(r["status"])}</td></tr>'
        for r in s.riwayat
    )
    kertas(
        '<p class="kecil"><b>Catatan untuk guru</b></p>'
        '<div class="bungkus-tabel"><table class="tabel-hasil">'
        "<tr><th>Pertanyaan</th><th>Jawaban anak</th><th>Jawaban sistem</th><th>Skor</th><th>Status</th></tr>"
        f"{baris}</table></div>"
    )


# ---- Flashcard kata: tema hewan dan buah -------------------------------------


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


def ketuk_gambar(kartu: dict, semua: list[dict]) -> None:
    """Mode cadangan setelah mikrofon gagal beberapa kali: anak mengetuk gambar yang benar."""
    st.html('<p class="anak-judul">Ketuk gambar yang benar!</p>')
    pilihan = [kartu] + pengecoh(kartu, semua)
    random.shuffle(pilihan)
    for wadah, kandidat in zip(st.columns(3, gap="medium"), pilihan):
        with wadah:
            kertas(f'<div class="kartu-kata">{gambar_kartu(kandidat)}</div>')
            st.button("Ini!", key=f"ketuk_{kandidat['id']}", width="stretch", on_click=proses_kata,
                      args=([kandidat["kata"]],))


def tahap_ucap(kartu: dict, semua: list[dict], panggung, kontrol) -> None:
    s = st.session_state
    if s.balasan:
        pose = {"benar": "benar", "hampir": "menyemangati"}.get(s.balasan["jenis"], "bingung")
        teks_narator = s.balasan["pesan"]
        teks_suara = s.balasan["pesan"]
    else:
        pose = "mendengar"
        teks_narator = f"Ayo bilang, {kartu['kata']}!"
        teks_suara = teks_narator

    with panggung:
        narator_cerita(pose, teks_narator, perkirakan_durasi(teks_narator),
                       status=s.balasan["jenis"] if s.balasan else "")

    if s.gangguan >= MAKS_GANGGUAN_SUARA:
        with kontrol:
            putar_suara(teks_suara)
        ketuk_gambar(kartu, semua)
        return

    with kontrol:
        # Satu baris: speaker dan mikrofon berdampingan, sama seperti tahap_tanya.
        kunci_mik = f"ucap_{s.no_kartu}_{s.nonce_mic}"
        with st.container(key="baris_suara_mik"):
            kolom_suara, kolom_mik = st.columns(2, gap="small")
            with kolom_suara:
                siap = _narasi_selesai(kunci_mik, putar_suara(teks_suara))
            rekam = _mikrofon_klasik if s.mikrofon_klasik else perekam
            with kolom_mik:
                _dengar(kunci_mik, 0.0 if siap else -1.0, rekam, tangani_rekaman_kartu)

        if s.atur_ketik:
            teks = st.text_input("Jawaban anak", key=f"ketik_kartu_{s.no_kartu}_{s.nonce_mic}")
            if st.button("Kirim jawaban", key="tombol_kirim_kartu") and teks.strip():
                proses_kata([teks.strip()])
                st.rerun()

        st.button("Dengar lagi", key="tombol_dengar_lagi", width="stretch", on_click=ke_ucap)


def tahap_hasil_kartu(kartu: dict, panggung, kontrol) -> None:
    s = st.session_state
    pose = {"benar": "benar", "hampir": "menyemangati"}.get(s.balasan["jenis"], "bingung")
    with panggung:
        narator_cerita(pose, s.balasan["pesan"], perkirakan_durasi(s.balasan["pesan"]),
                       status=s.balasan["jenis"])
    with kontrol:
        putar_suara(s.balasan["pesan"])
        st.button("Kartu berikutnya", key="tombol_kartu_lanjut", type="primary", width="stretch",
                  on_click=kartu_berikutnya)


def halaman_kartu() -> None:
    s = st.session_state
    kartu = kartu_aktif()
    with st.container(key="baris_atas_kartu"):
        kiri, kanan = st.columns([5, 1], vertical_alignment="center")
        with kiri:
            st.html(f'<p class="anak-judul" style="text-align:left">Kartu {s.no_kartu + 1} '
                    f'dari {len(s.sesi_kartu)}</p>')
        with kanan:
            st.button("Selesai", key="tombol_selesai_kartu", width="stretch", on_click=ke_beranda)

    with st.container(key="baris_panggung"):
        panggung, kontrol = st.columns([1.6, 1], gap="large")
        tampilkan_kata = s.tahap_kartu != "ucap" or s.percobaan > 0
        with panggung:
            _panel_kartu(kartu, tampilkan_kata=tampilkan_kata)

        if s.tahap_kartu == "kenal":
            tahap_kenal(kartu, panggung, kontrol)
        elif s.tahap_kartu == "ucap":
            tahap_ucap(kartu, s.sesi_kartu, panggung, kontrol)
        else:
            tahap_hasil_kartu(kartu, panggung, kontrol)


def halaman_selesai_kartu() -> None:
    s = st.session_state
    jumlah = len(s.sesi_kartu)
    pesan = f"Hebat! Kamu sudah menyelesaikan {jumlah} kartu. Yuk, pilih yang lain!"

    st.html(judul_balok("SELESAI"))
    with st.container(key="baris_panggung"):
        panggung, kontrol = st.columns([1.6, 1], gap="large")
        with panggung:
            narator_cerita("benar", pesan, perkirakan_durasi(pesan), status="benar")
        with kontrol:
            putar_suara(pesan)
            st.button("Kembali ke beranda", key="tombol_kembali_beranda", type="primary", width="stretch",
                      on_click=ke_beranda)
