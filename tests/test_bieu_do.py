from pathlib import Path

import pandas as pd
import pytest
from matplotlib.image import imread

from olist_doanh_thu.bieu_do import VeBieuDo, ve_bieu_do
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


def test_ve_ty_trong_bang_cot_chong_va_chu_giai(bo_ve, ba_bang):
    hinh = bo_ve.ve_ty_trong_bang(ba_bang[0], ba_bang[1])
    truc = hinh.axes[0]
    ten_chu_giai = [chu.get_text() for chu in truc.get_legend().get_texts()]
    assert ten_chu_giai == ["MG", "RJ", "SP", "Các bang còn lại"]
    assert len(truc.patches) == 20
    assert truc.get_xlim() == (0.0, 100.0)
    assert "%" in truc.get_xlabel()


def test_ve_ty_trong_bang_bang_rong(bo_ve, ba_bang):
    with pytest.raises(DuLieuRongError):
        bo_ve.ve_ty_trong_bang(ba_bang[0], ba_bang[1].iloc[0:0])


def test_ve_ty_trong_bang_thieu_cot(bo_ve, ba_bang):
    bang_thieu = ba_bang[1].drop(columns=["ty_trong_phan_tram"])
    with pytest.raises(ThieuCotError):
        bo_ve.ve_ty_trong_bang(ba_bang[0], bang_thieu)


def test_ve_tang_truong_cot_ghep_va_nhan_phan_tram(bo_ve, ba_bang):
    hinh = bo_ve.ve_tang_truong(ba_bang[2])
    truc = hinh.axes[0]
    cac_nhan = [chu.get_text() for chu in truc.texts]
    assert len(truc.patches) == 10
    assert "+175.0%" in cac_nhan
    assert "không xác định" in cac_nhan
    assert "BRL" in truc.get_ylabel()
    assert truc.get_legend() is not None
    assert truc.get_ylim()[0] <= 0


def test_ve_tang_truong_bang_rong(bo_ve, ba_bang):
    with pytest.raises(DuLieuRongError):
        bo_ve.ve_tang_truong(ba_bang[2].iloc[0:0])


def test_ve_tang_truong_thieu_cot(bo_ve, ba_bang):
    bang_thieu = ba_bang[2].drop(columns=["tang_truong_phan_tram"])
    with pytest.raises(ThieuCotError):
        bo_ve.ve_tang_truong(bang_thieu)


@pytest.fixture
def bang_tho() -> pd.DataFrame:
    return pd.read_csv(TEP_XEP_HANG, parse_dates=["order_purchase_timestamp"])


def test_luu_cac_hinh_ghi_ba_tep_dung_do_phan_giai(bo_ve, bang_tho, tmp_path):
    cac_tep = bo_ve.luu_cac_hinh(bang_tho, tmp_path)
    assert sorted(tep.name for tep in tmp_path.iterdir()) == [
        "h1_doanh_thu_nhom_hang.png",
        "h2_ty_trong_bang.png",
        "h3_tang_truong.png",
    ]
    chieu_rong_mong_doi = int(bo_ve.cai_dat["kich_thuoc"][0] * bo_ve.cai_dat["dpi"])
    assert imread(cac_tep[0]).shape[1] == chieu_rong_mong_doi


def test_luu_cac_hinh_tao_thu_muc_chua_co(bo_ve, bang_tho, tmp_path):
    thu_muc = tmp_path / "chua_co"
    bo_ve.luu_cac_hinh(bang_tho, thu_muc)
    assert thu_muc.is_dir()


def test_luu_cac_hinh_bang_rong_khong_tao_thu_muc(bo_ve, bang_tho, tmp_path):
    thu_muc = tmp_path / "khong_duoc_tao"
    with pytest.raises(DuLieuRongError):
        bo_ve.luu_cac_hinh(bang_tho.iloc[0:0], thu_muc)
    assert not thu_muc.exists()


def test_ve_bieu_do_ham_cong_khai_thuong(bang_tho, tmp_path):
    cac_tep = ve_bieu_do(bang_tho, tmp_path)
    assert len(cac_tep) == 3
    assert all(tep.exists() and tep.parent == tmp_path for tep in cac_tep)


def test_ve_bieu_do_bang_rong(bang_tho, tmp_path):
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(bang_tho.iloc[0:0], tmp_path)


def test_ve_bieu_do_thieu_cot_doanh_thu(bang_tho, tmp_path):
    with pytest.raises(ThieuCotError):
        ve_bieu_do(bang_tho.drop(columns=["price"]), tmp_path)


def test_ve_bieu_do_cot_doanh_thu_toan_thieu(bang_tho, tmp_path):
    bang_tho["price"] = float("nan")
    cac_tep = ve_bieu_do(bang_tho, tmp_path)
    assert len(cac_tep) == 3
