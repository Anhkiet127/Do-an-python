"""Tinh doanh thu theo nhom hang va bang, ty trong va tang truong."""

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuRongError, ThieuCotError


class PhanTichDoanhThu:
    """Tinh doanh thu theo nhom hang va bang, ty trong, tang truong.

    Tham so:
        cau_hinh: doi tuong CauHinh, cung cap muc phan_tich cua cau_hinh.yaml.
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        self.cau_hinh = cau_hinh
        self.cai_dat = cau_hinh.muc("phan_tich")

    @staticmethod
    def tinh_phan_tram_tang(gia_tri_cu: float, gia_tri_moi: float) -> float | None:
        """Tinh phan tram tang giua hai gia tri.

        Tham so:
            gia_tri_cu: gia tri o ky goc, dung lam mau so.
            gia_tri_moi: gia tri o ky so sanh.

        Tra ve:
            Phan tram tang (am neu giam), hoac None khi gia_tri_cu bang 0.
        """
        if gia_tri_cu == 0:
            return None
        return (gia_tri_moi - gia_tri_cu) / gia_tri_cu * 100

    @staticmethod
    def kiem_tra_cot(bang: pd.DataFrame, cac_cot: list[str]) -> None:
        """Kiem tra bang co du cac cot can dung.

        Tham so:
            bang: bang du lieu can kiem tra.
            cac_cot: ten cac cot bat buoc phai co.

        Ngoai le:
            ThieuCotError: khi bang thieu it nhat mot cot trong cac_cot.
        """
        cot_thieu = [cot for cot in cac_cot if cot not in bang.columns]
        if cot_thieu:
            raise ThieuCotError(f"Bang du lieu thieu cac cot: {cot_thieu}.")

    @staticmethod
    def loc_don_hop_le(
        bang: pd.DataFrame, cot_trang_thai: str, trang_thai_loai: list[str]
    ) -> pd.DataFrame:
        """Bo cac don co trang thai nam trong danh sach bi loai.

        Tham so:
            bang: bang du lieu da lam sach.
            cot_trang_thai: ten cot chua trang thai don hang.
            trang_thai_loai: cac trang thai bi bo, vi du ["canceled", "unavailable"].

        Tra ve:
            Bang moi chi con cac don hop le. Bang dau vao khong bi sua.

        Ngoai le:
            ThieuCotError: khi bang khong co cot cot_trang_thai.
        """
        PhanTichDoanhThu.kiem_tra_cot(bang, [cot_trang_thai])
        la_don_bi_loai = bang[cot_trang_thai].isin(trang_thai_loai)
        return bang[~la_don_bi_loai].copy()

    @staticmethod
    def loc_theo_ky(
        bang: pd.DataFrame,
        cot_ngay: str,
        cac_nam: list[int],
        thang_bat_dau: int,
        thang_ket_thuc: int,
    ) -> pd.DataFrame:
        """Giu cac dong co ngay thuoc cac nam da chon, trong khoang thang da chon.

        Tham so:
            bang: bang du lieu co cot ngay da o kieu datetime.
            cot_ngay: ten cot ngay dung de loc.
            cac_nam: cac nam can giu, vi du [2017, 2018].
            thang_bat_dau: thang dau cua ky, tinh ca thang nay.
            thang_ket_thuc: thang cuoi cua ky, tinh ca thang nay.

        Tra ve:
            Bang moi chi con cac dong thuoc ky. Bang dau vao khong bi sua.

        Ngoai le:
            ThieuCotError: khi bang khong co cot cot_ngay.
        """
        PhanTichDoanhThu.kiem_tra_cot(bang, [cot_ngay])
        nam = bang[cot_ngay].dt.year
        thang = bang[cot_ngay].dt.month
        trong_ky = nam.isin(cac_nam) & thang.between(thang_bat_dau, thang_ket_thuc)
        return bang[trong_ky].copy()

    def tong_hop(self, bang: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop doanh thu theo cac cot duoc chi dinh.

        Tham so:
            bang: bang du lieu da lam sach.
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi, moi dong la mot nhom, gom cac cot tong_doanh_thu, so_dong,
            gia_trung_binh. Xep theo tong doanh thu giam dan, bang nhau thi theo ten nhom.

        Ngoai le:
            DuLieuRongError: khi bang khong co dong nao.
            ThieuCotError: khi mot cot trong `theo` hoac cot doanh thu khong co trong bang.
        """
        cot_doanh_thu = self.cai_dat["cot_doanh_thu"]
        if bang.empty:
            raise DuLieuRongError("Bang du lieu rong, khong the tong hop.")
        self.kiem_tra_cot(bang, theo + [cot_doanh_thu])
        ket_qua = bang.groupby(theo, as_index=False).agg(
            tong_doanh_thu=(cot_doanh_thu, "sum"),
            so_dong=(cot_doanh_thu, "size"),
            gia_trung_binh=(cot_doanh_thu, "mean"),
        )
        thu_tu_sap_xep = ["tong_doanh_thu"] + theo
        chieu_tang = [False] + [True] * len(theo)
        return ket_qua.sort_values(thu_tu_sap_xep, ascending=chieu_tang).reset_index(
            drop=True
        )

    def xep_hang_nhom_hang(self, bang: pd.DataFrame, so_nhom: int) -> pd.DataFrame:
        """Xep hang cac nhom hang theo tong doanh thu, bo nhom khong ro ten.

        Tham so:
            bang: bang du lieu da loc theo don hop le va theo ky.
            so_nhom: so nhom hang dung dau can lay.

        Tra ve:
            Bang gom toi da so_nhom dong, xep theo tong doanh thu giam dan.

        Ngoai le:
            DuLieuRongError: khi khong con dong nao sau khi bo nhom khong ro ten.
            ThieuCotError: khi bang thieu cot nhom hang hoac cot doanh thu.
        """
        cot_nhom = self.cai_dat["cot_nhom_hang"]
        nhan_thieu = self.cau_hinh.muc("lam_sach")["nhan_nhom_hang_thieu"]
        self.kiem_tra_cot(bang, [cot_nhom])
        bang_nhom_that = bang[bang[cot_nhom] != nhan_thieu]
        return self.tong_hop(bang_nhom_that, [cot_nhom]).head(so_nhom)

    def top_bang_theo_nhom(
        self, bang: pd.DataFrame, cac_nhom: list[str], so_bang: int
    ) -> pd.DataFrame:
        """Lay cac bang dong gop nhieu nhat trong tung nhom hang, kem ty trong.

        Tham so:
            bang: bang du lieu da loc theo don hop le va theo ky.
            cac_nhom: ten cac nhom hang can xet.
            so_bang: so bang dung dau can lay cho moi nhom.

        Tra ve:
            Bang gom cot nhom, cot bang, tong_doanh_thu va ty_trong_phan_tram,
            la phan tram doanh thu cua bang tren doanh thu ca nhom.

        Ngoai le:
            DuLieuRongError: khi khong co dong nao thuoc cac nhom da chon.
            ThieuCotError: khi bang thieu cot nhom hang, cot bang hoac cot doanh thu.
        """
        cot_nhom = self.cai_dat["cot_nhom_hang"]
        cot_bang = self.cai_dat["cot_bang"]
        self.kiem_tra_cot(bang, [cot_nhom])
        bang_cac_nhom = bang[bang[cot_nhom].isin(cac_nhom)]
        theo_bang = self.tong_hop(bang_cac_nhom, [cot_nhom, cot_bang])
        tong_nhom = theo_bang.groupby(cot_nhom)["tong_doanh_thu"].transform("sum")
        theo_bang["ty_trong_phan_tram"] = theo_bang["tong_doanh_thu"] / tong_nhom * 100
        return theo_bang.groupby(cot_nhom).head(so_bang).reset_index(drop=True)

    def tang_truong_theo_nhom(
        self, bang: pd.DataFrame, cac_nhom: list[str]
    ) -> pd.DataFrame:
        """Tinh phan tram tang doanh thu cua tung nhom giua hai nam, cung ky.

        Tham so:
            bang: bang du lieu da loc theo don hop le, chua loc theo ky.
            cac_nhom: ten cac nhom hang can tinh, giu nguyen thu tu nay.

        Tra ve:
            Bang moi, moi dong la mot nhom, gom cac cot doanh_thu_nam_co_so,
            doanh_thu_nam_so_sanh, tang_truong_phan_tram. Cot cuoi la gia tri
            thieu khi doanh thu nam co so bang 0.

        Ngoai le:
            DuLieuRongError: khi bang khong co dong nao.
            ThieuCotError: khi bang thieu cot nhom hang, cot ngay hoac cot doanh thu.
        """
        cot_nhom = self.cai_dat["cot_nhom_hang"]
        cot_ngay = self.cai_dat["cot_ngay_dat"]
        cot_doanh_thu = self.cai_dat["cot_doanh_thu"]
        thang_dau = self.cai_dat["thang_bat_dau"]
        thang_cuoi = self.cai_dat["thang_ket_thuc"]
        if bang.empty:
            raise DuLieuRongError("Bang du lieu rong, khong the tinh tang truong.")
        self.kiem_tra_cot(bang, [cot_nhom, cot_ngay, cot_doanh_thu])

        bang_nam_co_so = self.loc_theo_ky(
            bang, cot_ngay, [self.cai_dat["nam_co_so"]], thang_dau, thang_cuoi
        )
        bang_nam_so_sanh = self.loc_theo_ky(
            bang, cot_ngay, [self.cai_dat["nam_so_sanh"]], thang_dau, thang_cuoi
        )

        cac_dong = []
        for nhom in cac_nhom:
            doanh_thu_cu = bang_nam_co_so.loc[
                bang_nam_co_so[cot_nhom] == nhom, cot_doanh_thu
            ].sum()
            doanh_thu_moi = bang_nam_so_sanh.loc[
                bang_nam_so_sanh[cot_nhom] == nhom, cot_doanh_thu
            ].sum()
            cac_dong.append(
                {
                    cot_nhom: nhom,
                    "doanh_thu_nam_co_so": doanh_thu_cu,
                    "doanh_thu_nam_so_sanh": doanh_thu_moi,
                    "tang_truong_phan_tram": self.tinh_phan_tram_tang(
                        doanh_thu_cu, doanh_thu_moi
                    ),
                }
            )
        return pd.DataFrame(cac_dong)
