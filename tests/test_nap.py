"""Kiem thu cho nap_du_lieu va cac lop nap du lieu, dung tep mau nho trong du_lieu_mau/nap."""

import shutil
from pathlib import Path

import pandas as pd
import pytest

from olist_doanh_thu.lop_co_so import DuLieuRongError, LoiDuAn, ThieuCotError
from olist_doanh_thu.nap import HopNhatDonHang, nap_du_lieu

THU_MUC_MAU = Path(__file__).parent / "du_lieu_mau" / "nap"


@pytest.fixture
def thu_muc_du_lieu(tmp_path: Path) -> Path:
    """Chep bo tep mau sang thu muc tam de moi kiem thu tu do sua tren ban sao."""
    dich = tmp_path / "nap"
    shutil.copytree(THU_MUC_MAU, dich)
    return dich


def test_nap_du_lieu_so_dong_bang_bang_goc(thu_muc_du_lieu):
    bang = nap_du_lieu(thu_muc_du_lieu)
    assert len(bang) == 5


def test_nap_du_lieu_co_cot_tu_cac_bang_tra_cuu(thu_muc_du_lieu):
    bang = nap_du_lieu(thu_muc_du_lieu)
    assert "customer_state" in bang.columns
    assert "product_category_name_english" in bang.columns
    dong_o3 = bang[(bang["order_id"] == "o3") & (bang["order_item_id"] == 1)].iloc[0]
    assert dong_o3["customer_state"] == "MG"
    assert dong_o3["product_category_name_english"] == "sports_leisure"


def test_nap_du_lieu_giu_cot_ngay_la_chuoi(thu_muc_du_lieu):
    bang = nap_du_lieu(thu_muc_du_lieu)
    assert not pd.api.types.is_datetime64_any_dtype(bang["order_purchase_timestamp"])
    assert bang["order_purchase_timestamp"].iloc[0] == "2017-03-10 10:00:00"


def test_nap_du_lieu_giu_o_thieu_nguyen_ven(thu_muc_du_lieu):
    bang = nap_du_lieu(thu_muc_du_lieu)
    assert int(bang["order_delivered_customer_date"].isna().sum()) == 1
    assert int(bang["product_category_name_english"].isna().sum()) == 1


def test_nap_du_lieu_thu_muc_khong_ton_tai(tmp_path):
    with pytest.raises(LoiDuAn):
        nap_du_lieu(tmp_path / "khong_co")


def test_nap_du_lieu_bang_rong(thu_muc_du_lieu):
    tep = thu_muc_du_lieu / "olist_orders_dataset.csv"
    tep.write_text(tep.read_text(encoding="utf-8").splitlines()[0] + "\n", encoding="utf-8")
    with pytest.raises(DuLieuRongError):
        nap_du_lieu(thu_muc_du_lieu)


def test_nap_du_lieu_thieu_cot_bat_buoc(thu_muc_du_lieu):
    tep = thu_muc_du_lieu / "olist_products_dataset.csv"
    tep.write_text("product_id,product_weight_g\np1,500\n", encoding="utf-8")
    with pytest.raises(ThieuCotError):
        nap_du_lieu(thu_muc_du_lieu)


def test_nap_du_lieu_cot_toan_gia_tri_thieu_van_nap(thu_muc_du_lieu):
    tep = thu_muc_du_lieu / "olist_order_items_dataset.csv"
    dong = tep.read_text(encoding="utf-8").splitlines()
    cot = dong[0].split(",")
    vi_tri_gia = cot.index("price")
    moi = [dong[0]]
    for chuoi in dong[1:]:
        o = chuoi.split(",")
        o[vi_tri_gia] = ""
        moi.append(",".join(o))
    tep.write_text("\n".join(moi) + "\n", encoding="utf-8")
    bang = nap_du_lieu(thu_muc_du_lieu)
    assert bang["price"].isna().all()


def test_nap_du_lieu_khoa_tra_cuu_bi_lap(thu_muc_du_lieu):
    tep = thu_muc_du_lieu / "olist_customers_dataset.csv"
    noi_dung = tep.read_text(encoding="utf-8")
    tep.write_text(noi_dung + "c1,u9,9999,cidade,BA\n", encoding="utf-8")
    with pytest.raises(LoiDuAn):
        nap_du_lieu(thu_muc_du_lieu)


def test_nap_du_lieu_thieu_tep_nguon(thu_muc_du_lieu):
    (thu_muc_du_lieu / "olist_customers_dataset.csv").unlink()
    with pytest.raises(LoiDuAn):
        nap_du_lieu(thu_muc_du_lieu)


def test_hop_nhat_don_hang_len_la_so_buoc_noi():
    hop_nhat = HopNhatDonHang({}, "goc", [{"bang": "a", "khoa": "k"}, {"bang": "b", "khoa": "k"}])
    assert len(hop_nhat) == 2
    assert "goc" in repr(hop_nhat)


def test_luu_tao_thu_muc_cha_va_ghi_tep(tmp_path):
    bang = pd.DataFrame({"a": [1, 2]})
    tep = HopNhatDonHang.luu(bang, tmp_path / "interim" / "bang.csv")
    assert tep.exists()
    assert len(pd.read_csv(tep)) == 2