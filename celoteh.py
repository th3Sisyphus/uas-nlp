# -*- coding: utf-8 -*-
"""
CELOTEH
Tugas Pemrograman Akhir NLPTA (IT6073), Tugas A:
Kuis interaktif belajar bahasa Indonesia berbasis suara untuk anak usia dini.

Cara menjalankan:
    pip install -r requirements.txt
    streamlit run celoteh.py

Berkas ini hanya titik masuk aplikasi. Semua logika ada di folder modul/:
    modul/konfigurasi.py   lokasi berkas, ambang, dan batas waktu
    modul/korpus.py        memuat korpus/cerita/*.json dan korpus/leksikon.json
    modul/nlp.py           praproses, TF-IDF, cosine similarity
    modul/tts.py           gTTS dengan cadangan pyttsx3
    modul/asr.py           pemeriksaan rekaman, Google Speech Recognition, gangguan suara
    modul/kuis.py          pujian, petunjuk bertingkat, kunci jawaban
    modul/ilustrasi.py     gambar adegan (SVG)
    modul/status.py        status permainan di st.session_state
    modul/komponen.py      CSS, kartu, papan stiker, panel guru
    modul/halaman.py       halaman beranda, cerita, dan tamat

Alur singkat:
    pilih cerita -> TTS membacakan adegan -> TTS membacakan pertanyaan
    -> anak menjawab lewat mikrofon -> ASR mentranskripsi
    -> NLP menilai (TF-IDF + cosine) -> TTS memberi umpan balik -> adegan berikutnya
"""

import streamlit as st

from modul.backsound import pasang_backsound
from modul.halaman import (
    halaman_beranda, halaman_cerita, halaman_daftar, halaman_kartu, halaman_selesai_kartu, halaman_tamat,
)
from modul.komponen import menu_volume, pasang_css, pengaturan_guru
from modul.konfigurasi import WARNA_BERANDA, WARNA_TEMA
from modul.korpus import CERITA
from modul.status import siapkan_state

def _buat_halaman() -> dict[str, st.Page]:
    return {
        "beranda": st.Page(halaman_beranda, title="Celoteh", default=True),
        "daftar": st.Page(halaman_daftar, title="Cerita Rakyat · Celoteh", url_path="cerita-rakyat"),
        "cerita": st.Page(halaman_cerita, title="Cerita · Celoteh", url_path="cerita"),
        "tamat": st.Page(halaman_tamat, title="Tamat · Celoteh", url_path="cerita-tamat"),
        "kartu": st.Page(halaman_kartu, title="Flashcard · Celoteh", url_path="flashcard"),
        "selesai_kartu": st.Page(halaman_selesai_kartu, title="Selesai · Celoteh", url_path="flashcard-selesai"),
    }


def _nama_rute(peta: dict[str, st.Page], aktif: st.Page) -> str:
    for nama, halaman in peta.items():
        if halaman == aktif:
            return nama
    return "beranda"


def _sinkronkan_halaman(peta: dict[str, st.Page], aktif: st.Page) -> None:
    """Menjaga sinkronisasi antara URL (st.navigation) dan st.session_state.halaman."""
    s = st.session_state
    rute_url = _nama_rute(peta, aktif)
    diminta = s.pop("_navigasi_diminta", None)

    if diminta and diminta in peta:
        s.halaman = diminta
        if diminta != rute_url:
            s._rute_terakhir = diminta
            st.switch_page(peta[diminta])
        s._rute_terakhir = rute_url
        return

    if s._rute_terakhir is None and rute_url == "beranda" and s.halaman in peta and s.halaman != "beranda":
        target = s.halaman
        s._rute_terakhir = target
        st.switch_page(peta[target])

    if s._rute_terakhir != rute_url:
        s.halaman = rute_url
        if rute_url in ("beranda", "daftar"):
            s.kode = None
            s.balasan = None

    if rute_url in ("cerita", "tamat") and not s.kode:
        s.halaman = "daftar"
        s._rute_terakhir = "daftar"
        st.switch_page(peta["daftar"])
    if rute_url in ("kartu", "selesai_kartu") and (not s.tema_kartu or not s.sesi_kartu):
        s.halaman = "beranda"
        s._rute_terakhir = "beranda"
        st.switch_page(peta["beranda"])

    s._rute_terakhir = rute_url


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
    peta = _buat_halaman()
    aktif = st.navigation(list(peta.values()), position="hidden")
    _sinkronkan_halaman(peta, aktif)

    pasang_css(warna_aktif())

    # Pengaturan guru ada di sidebar (bisa dilipat). Dijalankan lebih dulu supaya
    # nilainya sudah terbaca saat st.rerun() dipanggil dari halaman.
    pengaturan_guru()
    menu_volume()
    pasang_backsound()
    aktif.run()


if __name__ == "__main__":
    main()
