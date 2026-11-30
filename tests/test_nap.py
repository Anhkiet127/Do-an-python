"""Kiem thu cac lop NguonGiaoDich, NguonTraCuu, HopNhatDonHang trong nap.py."""

from pathlib import Path
from unittest.mock import MagicMock

import pandas as pd
import pytest

from olist_doanh_thu.lop_co_so import DuLieuRongError, ThieuCotError
from olist_doanh_thu.nap import HopNhatDonHang, NguonGiaoDich, NguonTraCuu

# ---------------------------------------------------------------------------
# Duong dan den du lieu mau
# ---------------------------------------------------------------------------
THU_MUC_MAU = Path(__file__).parent / "du_lieu_mau"
TEP_CHI_TIET_DON = THU_MUC_MAU / "mau_chi_tiet_don.csv"
TEP_DON_HANG = THU_MUC_MAU / "mau_don_hang.csv"
TEP_SAN_PHAM = THU_MUC_MAU / "mau_san_pham.csv"


# ===========================================================================
# NGUON GIAO DICH
# ===========================================================================


class TestNguonGiaoDich:
    def test_doc_tep_tra_ve_dataframe(self, tmp_path):
        tep = tmp_path / "don.csv"
        tep.write_text(
            "order_id,customer_id,order_status,order_purchase_timestamp\n"
            "o1,c1,delivered,2017-01-01\n",
            encoding="utf-8",
        )
        nguon = NguonGiaoDich("don_hang", tep, ["order_id", "customer_id"])
        bang = nguon.doc()
        assert isinstance(bang, pd.DataFrame)
        assert len(bang) == 1

    def test_doc_ep_kieu_ngay(self, tmp_path):
        tep = tmp_path / "don.csv"
        tep.write_text(
            "order_id,order_purchase_timestamp\no1,2017-03-10\n",
            encoding="utf-8",
        )
        nguon = NguonGiaoDich(
            "don_hang",
            tep,
            ["order_id"],
            cot_ngay=["order_purchase_timestamp"],
        )
        bang = nguon.doc()
        assert pd.api.types.is_datetime64_any_dtype(bang["order_purchase_timestamp"])

    def test_doc_loi_khi_rong(self, tmp_path):
        tep = tmp_path / "rong.csv"
        tep.write_text("order_id,customer_id\n", encoding="utf-8")
        nguon = NguonGiaoDich("don_hang", tep, ["order_id"])
        with pytest.raises(DuLieuRongError):
            nguon.doc()

    def test_doc_loi_khi_thieu_cot(self, tmp_path):
        tep = tmp_path / "thieu.csv"
        tep.write_text("order_id\no1\n", encoding="utf-8")
        nguon = NguonGiaoDich("don_hang", tep, ["order_id", "customer_id"])
        with pytest.raises(ThieuCotError):
            nguon.doc()

    def test_doc_cho_phep_khoa_lap(self, tmp_path):
        tep = tmp_path / "lap.csv"
        tep.write_text(
            "order_id,order_item_id,price\no1,1,100\no1,2,50\n",
            encoding="utf-8",
        )
        nguon = NguonGiaoDich("chi_tiet", tep, ["order_id", "order_item_id"])
        bang = nguon.doc()
        assert len(bang) == 2  # giu nguyen ca hai dong, khong loai dong nao

    def test_doc_tep_thuc(self):
        """Kiem tra doc tep chi tiet don hang thuc."""
        nguon = NguonGiaoDich(
            "chi_tiet_don",
            TEP_CHI_TIET_DON,
            ["order_id", "order_item_id", "product_id", "price"],
            cot_ngay=["shipping_limit_date"],
        )
        bang = nguon.doc()
        assert len(bang) == 4
        assert "price" in bang.columns
        assert pd.api.types.is_datetime64_any_dtype(bang["shipping_limit_date"])


# ===========================================================================
# NGUON TRA CUU
# ===========================================================================


class TestNguonTraCuu:
    def test_doc_bang_don_gian(self, tmp_path):
        tep = tmp_path / "sp.csv"
        tep.write_text(
            "product_id,product_category_name\np1,toys\np2,sports\n",
            encoding="utf-8",
        )
        nguon = NguonTraCuu("san_pham", tep, ["product_id", "product_category_name"])
        bang = nguon.doc()
        assert len(bang) == 2

    def test_doc_loai_bo_khoa_lap(self, tmp_path):
        tep = tmp_path / "sp.csv"
        tep.write_text(
            "product_id,product_category_name\np1,toys\np1,games\np2,sports\n",
            encoding="utf-8",
        )
        nguon = NguonTraCuu(
            "san_pham", tep, ["product_id"], cot_khoa="product_id"
        )
        bang = nguon.doc()
        # p1 xuat hien 2 lan -> giu lai dong dau tien
        assert len(bang) == 2
        assert bang.loc[bang["product_id"] == "p1", "product_category_name"].iloc[0] == "toys"

    def test_doc_loi_khi_rong(self, tmp_path):
        tep = tmp_path / "rong.csv"
        tep.write_text("product_id,product_category_name\n", encoding="utf-8")
        nguon = NguonTraCuu("san_pham", tep, ["product_id"])
        with pytest.raises(DuLieuRongError):
            nguon.doc()

    def test_doc_loi_khi_thieu_cot(self, tmp_path):
        tep = tmp_path / "thieu.csv"
        tep.write_text("product_id\np1\n", encoding="utf-8")
        nguon = NguonTraCuu(
            "san_pham", tep, ["product_id", "product_category_name"]
        )
        with pytest.raises(ThieuCotError):
            nguon.doc()

    def test_doc_khong_co_cot_khoa_khong_loc(self, tmp_path):
        """Khi cot_khoa=None, khong loc dong nao du co lap."""
        tep = tmp_path / "sp.csv"
        tep.write_text(
            "product_id,product_category_name\np1,toys\np1,games\n",
            encoding="utf-8",
        )
        nguon = NguonTraCuu("san_pham", tep, ["product_id"], cot_khoa=None)
        bang = nguon.doc()
        assert len(bang) == 2

    def test_doc_tep_thuc(self):
        """Kiem tra doc tep san pham thuc."""
        nguon = NguonTraCuu(
            "san_pham",
            TEP_SAN_PHAM,
            ["product_id", "product_category_name"],
            cot_khoa="product_id",
        )
        bang = nguon.doc()
        assert len(bang) == 3
        assert "product_category_name" in bang.columns


# ===========================================================================
# HOP NHAT DON HANG
# ===========================================================================


def _tao_cau_hinh_gia(tmp_path: Path) -> MagicMock:
    """Tao doi tuong CauHinh gia lap cho kiem thu HopNhatDonHang."""
    # Tao cac tep CSV tam
    tep_chi_tiet = tmp_path / "chi_tiet.csv"
    tep_chi_tiet.write_text(
        "order_id,order_item_id,product_id,price\n"
        "o1,1,p1,100\no1,2,p2,50\no2,1,p1,200\n",
        encoding="utf-8",
    )
    tep_don_hang = tmp_path / "don_hang.csv"
    tep_don_hang.write_text(
        "order_id,customer_id,order_status,order_purchase_timestamp\n"
        "o1,c1,delivered,2017-01-01\no2,c2,canceled,2017-02-01\n",
        encoding="utf-8",
    )

    cfg = MagicMock()
    cfg.thu_muc_goc.return_value = tmp_path

    cfg.muc.side_effect = lambda ten: {
        "hop_nhat": {
            "bang_goc": "chi_tiet_don",
            "kieu_noi": "left",
            "buoc_noi": [
                {"bang": "don_hang", "khoa": "order_id"},
            ],
        },
        "nguon_du_lieu": [
            {
                "ten": "chi_tiet_don",
                "loai": "csv",
                "duong_dan": "chi_tiet.csv",
                "cot_bat_buoc": ["order_id", "order_item_id", "product_id", "price"],
                "cot_ngay": [],
                "loai_nguon": "giao_dich",
            },
            {
                "ten": "don_hang",
                "loai": "csv",
                "duong_dan": "don_hang.csv",
                "cot_bat_buoc": ["order_id", "customer_id", "order_status"],
                "cot_ngay": ["order_purchase_timestamp"],
                "loai_nguon": "giao_dich",
            },
        ],
        "tep_trung_gian": {"hop_nhat": "bang_hop_nhat.csv"},
    }[ten]

    cfg.duong_dan.return_value = tmp_path / "interim"

    return cfg


class TestHopNhatDonHang:
    def test_chay_tra_ve_dataframe(self, tmp_path):
        cfg = _tao_cau_hinh_gia(tmp_path)
        hop_nhat = HopNhatDonHang(cfg)
        bang = hop_nhat.chay()
        assert isinstance(bang, pd.DataFrame)

    def test_chay_so_dong_bang_bang_goc(self, tmp_path):
        """So dong sau khi ghep phai bang so dong bang goc (chi_tiet_don)."""
        cfg = _tao_cau_hinh_gia(tmp_path)
        hop_nhat = HopNhatDonHang(cfg)
        bang = hop_nhat.chay()
        assert len(bang) == 3  # chi_tiet.csv co 3 dong

    def test_chay_co_cot_tu_ca_hai_nguon(self, tmp_path):
        cfg = _tao_cau_hinh_gia(tmp_path)
        hop_nhat = HopNhatDonHang(cfg)
        bang = hop_nhat.chay()
        assert "order_item_id" in bang.columns  # tu bang goc
        assert "customer_id" in bang.columns    # tu bang don_hang

    def test_luu_tao_tep_csv(self, tmp_path):
        cfg = _tao_cau_hinh_gia(tmp_path)
        hop_nhat = HopNhatDonHang(cfg)
        bang = hop_nhat.chay()
        hop_nhat.luu(bang)
        tep_ra = tmp_path / "interim" / "bang_hop_nhat.csv"
        assert tep_ra.exists()
        bang_doc_lai = pd.read_csv(tep_ra)
        assert len(bang_doc_lai) == len(bang)

    def test_chay_loi_khi_nguon_khong_ton_tai(self, tmp_path):
        """Phat KeyError khi cau hinh tham chieu den nguon khong co."""
        cfg = MagicMock()
        cfg.thu_muc_goc.return_value = tmp_path
        cfg.muc.side_effect = lambda ten: {
            "hop_nhat": {
                "bang_goc": "khong_co_nguon_nay",
                "kieu_noi": "left",
                "buoc_noi": [],
            },
            "nguon_du_lieu": [],
        }[ten]
        hop_nhat = HopNhatDonHang(cfg)
        with pytest.raises(KeyError):
            hop_nhat.chay()
