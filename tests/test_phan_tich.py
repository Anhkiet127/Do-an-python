import pytest 

from olist_doanh_thu.phan_tich import PhanTichDoanhThu

def test_tinh_phan_tram_tang_binh_thuong():
    ket_qua = PhanTichDoanhThu.tinh_phan_tram_tang(150, 300)
    assert ket_qua == pytest.approx(100.0)

def test_tinh_phan_tram_tang_so_le():
    ket_qua = PhanTichDoanhThu.tinh_phan_tram_tang(3, 4)
    assert ket_qua == pytest.approx(33.3333, abs=0.001)

def test_tinh_phan_tram_tang_khi_giam():
    ket_qua = PhanTichDoanhThu.tinh_phan_tram_tang(200, 100)
    assert ket_qua == pytest.approx(-50.0)

def test_tinh_phan_tram_tang_khong_doi():
    ket_qua = PhanTichDoanhThu.tinh_phan_tram_tang(100, 100)
    assert ket_qua == pytest.approx(0.0)

def test_tinh_phan_tram_tang_gia_tri_cu_bang_khong():
    assert PhanTichDoanhThu.tinh_phan_tram_tang(0, 50) is None

def test_tinh_phan_tram_tang_ca_hai_bang_khong():
    assert PhanTichDoanhThu.tinh_phan_tram_tang(0, 0) is None