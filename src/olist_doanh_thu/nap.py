"""Nap du lieu tu cac tep CSV va hop nhat thanh mot bang rong.

Ba lop chinh:
    NguonGiaoDich : doc bang giao dich, khoa order_id/order_item_id duoc phep lap.
    NguonTraCuu   : doc bang tra cuu, khoa phai duy nhat (vi du product_id, customer_id).
    HopNhatDonHang: gop cac nguon thanh mot bang rong bang left merge theo khoa.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pandas as pd

from .lop_co_so import DuLieuRongError, NguonDuLieu, ThieuCotError

logger = logging.getLogger(__name__)


# =============================================================================
# PHAN 1 – NGUON GIAO DICH
# =============================================================================

class NguonGiaoDich(NguonDuLieu):
    """Doc mot bang giao dich tu tep CSV; khoa duoc phep co gia tri lap.

    Bang giao dich la bang chi tiet don hang, don hang, hoac khach hang --
    nhung bang ma mot khoa (vi du order_id) co the xuat hien nhieu lan.

    Tham so:
        ten        : Ten goi cho nguon nay, dung de ghi nhat ky va thong bao loi.
        duong_dan  : Duong dan toi tep CSV.
        cot_bat_buoc: Danh sach cot phai co. Neu thieu -> ThieuCotError.
        cot_ngay   : Danh sach cot kieu ngay, se ep sang datetime khi doc.
    """

    def __init__(
        self,
        ten: str,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | None = None,
        cot_ngay: list[str] | None = None,
    ) -> None:
        super().__init__(ten, duong_dan, cot_bat_buoc)
        self._cot_ngay: list[str] = list(cot_ngay or [])

    def doc_tep(self) -> pd.DataFrame:
        """Doc tep CSV va tra ve DataFrame chua kiem tra.

        Tra ve:
            Bang du lieu doc tu self.duong_dan.
        """
        logger.info("[%s] Doc tep giao dich: %s", self.ten, self.duong_dan)
        return pd.read_csv(self.duong_dan)

    def doc(self) -> pd.DataFrame:
        """Doc, kiem tra va ep kieu ngay, tra ve DataFrame.

        Ghi de doc() cua lop cha de xu ly them buoc ep kieu ngay sau khi kiem tra.

        Tra ve:
            Bang du lieu da duoc kiem tra va cac cot ngay da duoc ep sang datetime.

        Ngoai le:
            DuLieuRongError: khi bang khong co dong nao.
            ThieuCotError  : khi thieu it nhat mot cot bat buoc.
        """
        bang = super().doc()
        for cot in self._cot_ngay:
            if cot in bang.columns:
                bang[cot] = pd.to_datetime(bang[cot], errors="coerce")
        logger.info(
            "[%s] Da nap %d dong, %d cot.",
            self.ten,
            len(bang),
            bang.shape[1],
        )
        return bang


# =============================================================================
# PHAN 2 – NGUON TRA CUU
# =============================================================================

class NguonTraCuu(NguonDuLieu):
    """Doc mot bang tra cuu tu tep CSV; khoa phai duy nhat.

    Bang tra cuu la bang san pham, bang dich ten danh muc -- nhung bang ma
    moi gia tri khoa chi xuat hien mot lan. Neu co gia tri lap, NguonTraCuu
    ghi canh bao va giu lai dong dau tien cua moi nhom.

    Tham so:
        ten        : Ten goi cho nguon nay.
        duong_dan  : Duong dan toi tep CSV.
        cot_bat_buoc: Danh sach cot phai co.
        cot_khoa   : Ten cot dung lam khoa duy nhat. Neu None, bo qua kiem tra.
    """

    def __init__(
        self,
        ten: str,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | None = None,
        cot_khoa: str | None = None,
    ) -> None:
        super().__init__(ten, duong_dan, cot_bat_buoc)
        self._cot_khoa = cot_khoa

    def doc_tep(self) -> pd.DataFrame:
        """Doc tep CSV va tra ve DataFrame chua kiem tra.

        Tra ve:
            Bang du lieu doc tu self.duong_dan.
        """
        logger.info("[%s] Doc tep tra cuu: %s", self.ten, self.duong_dan)
        return pd.read_csv(self.duong_dan)

    def doc(self) -> pd.DataFrame:
        """Doc, kiem tra tinh duy nhat cua khoa va tra ve DataFrame.

        Neu cot_khoa duoc dat va co gia tri lap, ghi canh bao va giu lai dong dau
        tien cua moi nhom khoa.

        Tra ve:
            Bang du lieu da duoc kiem tra.

        Ngoai le:
            DuLieuRongError: khi bang khong co dong nao.
            ThieuCotError  : khi thieu it nhat mot cot bat buoc.
        """
        bang = super().doc()
        if self._cot_khoa and self._cot_khoa in bang.columns:
            so_lap = int(bang[self._cot_khoa].duplicated().sum())
            if so_lap > 0:
                logger.warning(
                    "[%s] Khoa '%s' co %d gia tri lap; giu lai dong dau tien.",
                    self.ten,
                    self._cot_khoa,
                    so_lap,
                )
                bang = bang.drop_duplicates(subset=[self._cot_khoa], keep="first")
        logger.info(
            "[%s] Da nap %d dong, %d cot.",
            self.ten,
            len(bang),
            bang.shape[1],
        )
        return bang


# =============================================================================
# PHAN 3 – HOP NHAT DON HANG
# =============================================================================

class HopNhatDonHang:
    """Gop cac nguon du lieu thanh mot bang rong bang left merge theo khoa.

    Quy trinh:
        1. Doc bang goc (bang_goc, thuong la chi_tiet_don) qua NguonGiaoDich.
        2. Doc tung bang phu qua NguonGiaoDich hoac NguonTraCuu tuy theo kieu.
        3. Left-merge tung cap voi bang goc theo khoa tuong ung.
        4. Kiem tra so dong sau khi merge bang so dong cua bang goc.

    Tham so:
        cau_hinh: Doi tuong CauHinh (da duoc kiem tra).
    """

    def __init__(self, cau_hinh: Any) -> None:
        self._cau_hinh = cau_hinh

    # ------------------------------------------------------------------
    # Phuong thuc noi bo
    # ------------------------------------------------------------------

    def _xay_nguon(self, thong_tin: dict[str, Any]) -> NguonDuLieu:
        """Tao doi tuong nguon dung loai phu hop tu mot muc trong cau_hinh.yaml.

        Tham so:
            thong_tin: Mot phan tu trong danh sach nguon_du_lieu cua cau hinh.

        Tra ve:
            NguonGiaoDich hoac NguonTraCuu tuy theo truong 'loai_nguon'.
        """
        ten = thong_tin["ten"]
        loai = thong_tin.get("loai", "csv")  # hien tai chi ho tro csv
        duong_dan = (
            self._cau_hinh.thu_muc_goc() / thong_tin["duong_dan"]
            if not Path(thong_tin["duong_dan"]).is_absolute()
            else Path(thong_tin["duong_dan"])
        )
        cot_bat_buoc = thong_tin.get("cot_bat_buoc", [])
        cot_ngay = thong_tin.get("cot_ngay", [])
        loai_nguon = thong_tin.get("loai_nguon", "giao_dich")

        if loai_nguon == "tra_cuu":
            cot_khoa = thong_tin.get("cot_khoa")
            return NguonTraCuu(ten, duong_dan, cot_bat_buoc, cot_khoa)
        # mac dinh: giao_dich
        return NguonGiaoDich(ten, duong_dan, cot_bat_buoc, cot_ngay)

    def _tim_thong_tin_nguon(self, ten: str) -> dict[str, Any]:
        """Tim thong tin cau hinh cua mot nguon theo ten.

        Tham so:
            ten: Gia tri truong 'ten' trong danh sach nguon_du_lieu.

        Tra ve:
            Tu dien thong tin nguon.

        Ngoai le:
            KeyError: khi khong tim thay nguon ten do.
        """
        danh_sach = self._cau_hinh.muc("nguon_du_lieu")
        for item in danh_sach:
            if item["ten"] == ten:
                return item
        raise KeyError(
            f"Khong tim thay nguon ten '{ten}' trong cau hinh."
        )

    # ------------------------------------------------------------------
    # Phuong thuc chinh
    # ------------------------------------------------------------------

    def chay(self) -> pd.DataFrame:
        """Doc va gop tat ca cac nguon thanh mot bang rong.

        Thu tu thuc hien:
            1. Doc bang goc (bang_goc trong cau hinh hop_nhat).
            2. Voi moi buoc trong buoc_noi:
               a. Doc bang phu.
               b. Left-merge voi bang goc theo khoa.
            3. Kiem tra so dong bang hop_nhat == so dong bang goc.

        Tra ve:
            Bang hop nhat rong voi tat ca cac cot tu cac nguon.

        Ngoai le:
            DuLieuRongError: khi bang goc hoac bang phu rong.
            ThieuCotError  : khi thieu cot bat buoc.
        """
        cfg_hop_nhat = self._cau_hinh.muc("hop_nhat")
        ten_bang_goc = cfg_hop_nhat["bang_goc"]
        kieu_noi = cfg_hop_nhat.get("kieu_noi", "left")
        buoc_noi: list[dict[str, str]] = cfg_hop_nhat.get("buoc_noi", [])

        # Buoc 1: doc bang goc
        thong_tin_goc = self._tim_thong_tin_nguon(ten_bang_goc)
        nguon_goc = self._xay_nguon(thong_tin_goc)
        bang_hop_nhat = nguon_goc.doc()
        so_dong_goc = len(bang_hop_nhat)
        logger.info(
            "[hop_nhat] Bang goc '%s': %d dong.", ten_bang_goc, so_dong_goc
        )

        # Buoc 2: gop tung bang phu
        for buoc in buoc_noi:
            ten_bang_phu = buoc["bang"]
            khoa = buoc["khoa"]
            thong_tin_phu = self._tim_thong_tin_nguon(ten_bang_phu)
            nguon_phu = self._xay_nguon(thong_tin_phu)
            bang_phu = nguon_phu.doc()

            logger.info(
                "[hop_nhat] Ghep '%s' vao bang goc theo khoa '%s'.",
                ten_bang_phu,
                khoa,
            )
            bang_hop_nhat = bang_hop_nhat.merge(
                bang_phu,
                on=khoa,
                how=kieu_noi,
                suffixes=("", f"_{ten_bang_phu}"),
            )

        # Buoc 3: kiem tra so dong
        so_dong_sau = len(bang_hop_nhat)
        if so_dong_sau != so_dong_goc:
            logger.warning(
                "[hop_nhat] So dong thay doi sau khi ghep: %d -> %d. "
                "Kiem tra lai khoa ghep.",
                so_dong_goc,
                so_dong_sau,
            )
        else:
            logger.info(
                "[hop_nhat] So dong giu nguyen sau khi ghep: %d dong.",
                so_dong_sau,
            )

        logger.info(
            "[hop_nhat] Bang hop nhat hoan tat: %d dong, %d cot.",
            so_dong_sau,
            bang_hop_nhat.shape[1],
        )
        return bang_hop_nhat

    def luu(self, bang: pd.DataFrame) -> None:
        """Luu bang hop nhat vao thu muc interim.

        Tham so:
            bang: Bang hop nhat can luu.
        """
        tep_trung_gian = self._cau_hinh.muc("tep_trung_gian")
        ten_tep = tep_trung_gian.get("hop_nhat", "bang_hop_nhat.csv")
        duong_dan = self._cau_hinh.duong_dan("interim") / ten_tep
        duong_dan.parent.mkdir(parents=True, exist_ok=True)
        bang.to_csv(duong_dan, index=False)
        logger.info("[hop_nhat] Da luu bang hop nhat tai: %s", duong_dan)
