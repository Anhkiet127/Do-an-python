from pathlib import Path

import pandas as pd
import pytest

from olist_doanh_thu.bieu_do import VeBieuDo
from olist_doanh_thu.cau_hinh import CauHinh
from olist_doanh_thu.lop_co_so import DuLieuRongError, ThieuCotError
from olist_doanh_thu.phan_tich import PhanTichDoanhThu

TEP_XEP_HANG = Path(__file__).parent / "du_lieu_mau" / "mau_xep_hang.csv"


@pytest.fixture
def bo_ve() -> VeBieuDo:
    return VeBieuDo(PhanTichDoanhThu(CauHinh.tu_tep()))


@pytest.fixture
def ba_bang(bo_ve):
    bang = pd.read_csv(TEP_XEP_HANG, parse_dates=["order_purchase_timestamp"])
    return bo_ve.phan_tich.tinh_ba_bang_ket_qua(bang)


def test_khoi_tao_giu_phan_tich_va_cai_dat(bo_ve):
    assert isinstance(bo_ve.phan_tich, PhanTichDoanhThu)
    assert bo_ve.cai_dat["dpi"] == 150


def test_ve_doanh_thu_nhom_nhan_truc_va_so_cot(bo_ve, ba_bang):
    hinh = bo_ve.ve_doanh_thu_nhom(ba_bang[0])
    truc = hinh.axes[0]
    assert "BRL" in truc.get_xlabel()
    assert truc.get_ylabel() == "Nhóm hàng"
    assert truc.get_legend() is not None
    assert len(truc.patches) == 5
    assert truc.get_xlim()[0] <= 0
    assert "2017" in truc.get_title()


def test_ve_doanh_thu_nhom_bang_rong(bo_ve, ba_bang):
    with pytest.raises(DuLieuRongError):
        bo_ve.ve_doanh_thu_nhom(ba_bang[0].iloc[0:0])


def test_ve_doanh_thu_nhom_thieu_cot(bo_ve, ba_bang):
    with pytest.raises(ThieuCotError):
        bo_ve.ve_doanh_thu_nhom(ba_bang[0].drop(columns=["tong_doanh_thu"]))
