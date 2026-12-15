from pathlib import Path

import pandas as pd
import pytest

from olist_doanh_thu.bieu_do import VeBieuDo
from olist_doanh_thu.cau_hinh import CauHinh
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
