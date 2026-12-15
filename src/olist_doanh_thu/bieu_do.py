"""Dung va luu cac bieu do ket qua cua du an."""

import pandas as pd
from matplotlib.figure import Figure

from .lop_co_so import DuLieuRongError
from .phan_tich import PhanTichDoanhThu


class VeBieuDo:
    """Dung cac bieu do ket qua tu cac bang do PhanTichDoanhThu tinh ra.

    Tham so:
        phan_tich: doi tuong PhanTichDoanhThu, cung cap cac bang ket qua va cau hinh.
    """

    def __init__(self, phan_tich: PhanTichDoanhThu) -> None:
        self.phan_tich = phan_tich
        self.cai_dat = phan_tich.cau_hinh.muc("bieu_do")

    def mo_ta_ky(self) -> str:
        """Mo ta ky so sanh de ghi tren tieu de bieu do, lay tu cau hinh.

        Tra ve:
            Chuoi dang "tháng 1–8, năm 2017 và 2018".
        """
        cai_dat = self.phan_tich.cai_dat
        return (
            f"tháng {cai_dat['thang_bat_dau']}–{cai_dat['thang_ket_thuc']}, "
            f"năm {cai_dat['nam_co_so']} và {cai_dat['nam_so_sanh']}"
        )

    def ve_doanh_thu_nhom(self, top_nhom: pd.DataFrame) -> Figure:
        """Ve bieu do cot ngang doanh thu cac nhom hang dung dau (hinh H1).

        Tham so:
            top_nhom: bang xep hang do xep_hang_nhom_hang tra ve.

        Tra ve:
            Doi tuong Figure, chua luu ra tep.

        Ngoai le:
            DuLieuRongError: khi bang khong co dong nao.
            ThieuCotError: khi bang thieu cot nhom hang hoac tong_doanh_thu.
        """
        cot_nhom = self.phan_tich.cai_dat["cot_nhom_hang"]
        if top_nhom.empty:
            raise DuLieuRongError("Bang xep hang rong, khong the ve hinh H1.")
        self.phan_tich.kiem_tra_cot(top_nhom, [cot_nhom, "tong_doanh_thu"])
        bang_ve = top_nhom.iloc[::-1]
        hinh = Figure(figsize=tuple(self.cai_dat["kich_thuoc"]))
        truc = hinh.subplots()
        truc.barh(bang_ve[cot_nhom], bang_ve["tong_doanh_thu"], label="Doanh thu")
        truc.set_xlabel(f"Doanh thu ({self.cai_dat['don_vi_tien']})")
        truc.set_ylabel("Nhóm hàng")
        truc.set_title(
            f"Doanh thu {len(top_nhom)} nhóm hàng cao nhất ({self.mo_ta_ky()})"
        )
        truc.legend()
        hinh.tight_layout()
        return hinh
