"""Modul pendukung Celoteh. Titik masuk aplikasi: celoteh.py.

Modul dasar dipakai oleh modul di atasnya:
    konfigurasi                    tanpa ketergantungan
    korpus, tts, asr               memakai konfigurasi
    nlp, ilustrasi, komponen, kuis memakai korpus atau asr
    status                         memakai nlp, asr, dan kuis
    halaman                        memakai status, komponen, ilustrasi, dan tts
"""
