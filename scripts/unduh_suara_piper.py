# -*- coding: utf-8 -*-
"""Mengunduh model suara Piper bahasa Indonesia (id_ID-news_tts-medium) ke aset/suara-lokal/."""

from __future__ import annotations

import sys
import urllib.error
import urllib.request
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
TUJUAN = AKAR / "aset" / "suara-lokal"
DASAR_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/id/id_ID/news_tts/medium/"
BERKAS = (
    "id_ID-news_tts-medium.onnx",
    "id_ID-news_tts-medium.onnx.json",
)


def unduh_berkas(nama: str) -> None:
    target = TUJUAN / nama
    if target.exists() and target.stat().st_size > 0:
        print(f"Sudah ada: {target}")
        return
    url = f"{DASAR_URL}{nama}"
    print(f"Mengunduh {nama}...")
    req = urllib.request.Request(url, headers={"User-Agent": "Celoteh/1.0"})
    tmp = target.with_suffix(target.suffix + ".part")
    with urllib.request.urlopen(req, timeout=60) as resp, tmp.open("wb") as keluar:
        while True:
            potong = resp.read(65536)
            if not potong:
                break
            keluar.write(potong)
    tmp.replace(target)
    print(f"Selesai: {target} ({target.stat().st_size / (1024 * 1024):.1f} MB)")


def main() -> int:
    TUJUAN.mkdir(parents=True, exist_ok=True)
    try:
        for nama in BERKAS:
            unduh_berkas(nama)
    except (urllib.error.URLError, TimeoutError, OSError) as galat:
        print(
            f"Gagal mengunduh model Piper: {galat}\n"
            "Pastikan koneksi internet aktif sekali saat pengaturan awal; setelah terunduh aplikasi berjalan luring.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
