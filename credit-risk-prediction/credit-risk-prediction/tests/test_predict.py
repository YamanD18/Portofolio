"""Tes dasar untuk logika prediksi. Jalankan dengan: pytest"""
import pytest

from src.predict import bangun_data, hitung_rasio, load_artifacts, prediksi


@pytest.fixture(scope="module")
def artefak():
    return load_artifacts()[0]


def _data(**override):
    dasar = dict(umur=30, pendapatan=55000, status_rumah="Sewa", lama_kerja=4, tujuan="Keperluan pribadi",
                 grade="B", jumlah_pinjaman=8000, suku_bunga=11.0, pernah_gagal_bayar=False, riwayat_kredit=4)
    dasar.update(override)
    return bangun_data(**dasar)


def test_rasio_dihitung_benar():
    assert hitung_rasio(10000, 40000) == 0.25
    assert hitung_rasio(10000, 0) == 0.0


def test_kolom_sesuai_pelatihan(artefak):
    assert list(_data()[artefak["kolom_fitur"]].columns) == artefak["kolom_fitur"]


def test_probabilitas_dalam_rentang(artefak):
    proba, _ = prediksi(artefak, _data())
    assert 0.0 <= proba <= 1.0


def test_profil_berisiko_lebih_tinggi_dari_profil_aman(artefak):
    aman, _ = prediksi(artefak, _data(status_rumah="Milik sendiri", grade="A", jumlah_pinjaman=3000, suku_bunga=7.5))
    berisiko, tinggi = prediksi(artefak, _data(grade="D", jumlah_pinjaman=25000, pendapatan=40000, suku_bunga=15.5))
    assert berisiko > aman
    assert tinggi is True
