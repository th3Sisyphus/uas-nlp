# -*- coding: utf-8 -*-
"""Pemutar backsound dan efek suara persisten (auto-mute saat mikrofon aktif)."""

from __future__ import annotations

from functools import lru_cache

import streamlit as st
from streamlit.components.v2 import component

from modul.konfigurasi import FOLDER, VOL_BACKSOUND

FOLDER_BGM = FOLDER / "aset" / "backsound-pemutar"


@lru_cache(maxsize=3)
def _aset(nama: str) -> str:
    return (FOLDER_BGM / nama).read_text(encoding="utf-8")


def _pemutar_bgm():
    if "pemutar_backsound" not in st.session_state.get("_komponen_bgm", {}):
        st.session_state.setdefault("_komponen_bgm", {})["pemutar_backsound"] = component(
            "pemutar_backsound",
            html=_aset("backsound.html"),
            css=_aset("backsound.css"),
            js=_aset("backsound.js"),
        )
    return st.session_state["_komponen_bgm"]["pemutar_backsound"]


def mode_backsound() -> str:
    """Menentukan lagu latar sesuai tahap halaman aktif."""
    s = st.session_state
    if (s.halaman == "cerita" and s.tahap == "tanya") or (s.halaman == "kartu" and s.tahap_kartu == "ucap"):
        return "hitung_mundur"
    return "utama"


def pasang_backsound() -> None:
    """Memasang komponen audio tersembunyi di setiap render halaman.

    shortcut: mode Mikrofon klasik (st.audio_input) memakai widget bawaan Streamlit sehingga tidak mengirim event auto-mute JS; ganti jika widget bawaan diganti.
    """
    s = st.session_state
    _pemutar_bgm()(
        key="pemutar_backsound",
        data={
            "mode": mode_backsound(),
            "volume": float(s.get("atur_vol_bgm", VOL_BACKSOUND)),
            "sfx": s.get("sfx_pending"),
            "nonce_sfx": int(s.get("nonce_sfx", 0)),
        },
        height="content",
    )
