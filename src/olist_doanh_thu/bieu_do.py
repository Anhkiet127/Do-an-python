"""Dung va luu cac bieu do ket qua cua du an."""

from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

from .cau_hinh import CauHinh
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
        truc.ticklabel_format(axis="x", style="plain", useOffset=False)
        truc.set_ylabel("Nhóm hàng")
        truc.set_title(
            f"Doanh thu {len(top_nhom)} nhóm hàng cao nhất ({self.mo_ta_ky()})"
        )
        truc.legend()
        hinh.tight_layout()
        return hinh

    def ve_ty_trong_bang(
        self, top_nhom: pd.DataFrame, top_bang: pd.DataFrame
    ) -> Figure:
        """Ve bieu do cot chong 100% ty trong cac bang trong tung nhom hang (hinh H2).

        Tham so:
            top_nhom: bang xep hang nhom hang, dung de xep thu tu cac cot.
            top_bang: bang top bang theo nhom do top_bang_theo_nhom tra ve.

        Tra ve:
            Doi tuong Figure, chua luu ra tep. Phan con thieu den 100% la
            "Cac bang con lai".

        Ngoai le:
            DuLieuRongError: khi bang top_bang khong co dong nao.
            ThieuCotError: khi bang thieu cot nhom, cot bang hoac ty_trong_phan_tram.
        """
        cot_nhom = self.phan_tich.cai_dat["cot_nhom_hang"]
        cot_bang = self.phan_tich.cai_dat["cot_bang"]
        if top_bang.empty:
            raise DuLieuRongError("Bang top bang rong, khong the ve hinh H2.")
        self.phan_tich.kiem_tra_cot(
            top_bang, [cot_nhom, cot_bang, "ty_trong_phan_tram"]
        )
        ty_trong = top_bang.pivot(
            index=cot_nhom, columns=cot_bang, values="ty_trong_phan_tram"
        )
        ty_trong = ty_trong.reindex(list(top_nhom[cot_nhom])).fillna(0)
        ty_trong["Các bang còn lại"] = (100 - ty_trong.sum(axis=1)).clip(lower=0)
        bang_ve = ty_trong.iloc[::-1]

        hinh = Figure(figsize=tuple(self.cai_dat["kich_thuoc"]))
        truc = hinh.subplots()
        vi_tri_trai = pd.Series(0.0, index=bang_ve.index)
        for ten_bang in bang_ve.columns:
            do_rong = bang_ve[ten_bang]
            cac_thanh = truc.barh(
                bang_ve.index, do_rong, left=vi_tri_trai.to_numpy(), label=ten_bang
            )
            nhan = [f"{gia_tri:.1f}%" if gia_tri >= 5 else "" for gia_tri in do_rong]
            truc.bar_label(cac_thanh, labels=nhan, label_type="center")
            vi_tri_trai = vi_tri_trai + do_rong
        truc.set_xlim(0, 100)
        truc.set_xlabel("Tỷ trọng trong doanh thu của nhóm hàng (%)")
        truc.set_ylabel("Nhóm hàng")
        truc.set_title(
            f"Tỷ trọng doanh thu theo bang trong từng nhóm ({self.mo_ta_ky()})"
        )
        truc.legend(
            title="Bang", loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=4
        )
        hinh.tight_layout()
        return hinh

    def ve_tang_truong(self, tang_truong: pd.DataFrame) -> Figure:
        """Ve bieu do cot ghep doanh thu hai nam cung ky, ghi ty le tang bang nhan chu (hinh H3).

        Tham so:
            tang_truong: bang do tang_truong_theo_nhom tra ve.

        Tra ve:
            Doi tuong Figure, chua luu ra tep.

        Ngoai le:
            DuLieuRongError: khi bang khong co dong nao.
            ThieuCotError: khi bang thieu cot nhom hang hoac cac cot doanh thu, tang truong.
        """
        cai_dat = self.phan_tich.cai_dat
        cot_nhom = cai_dat["cot_nhom_hang"]
        if tang_truong.empty:
            raise DuLieuRongError("Bang tang truong rong, khong the ve hinh H3.")
        self.phan_tich.kiem_tra_cot(
            tang_truong,
            [
                cot_nhom,
                "doanh_thu_nam_co_so",
                "doanh_thu_nam_so_sanh",
                "tang_truong_phan_tram",
            ],
        )
        vi_tri = list(range(len(tang_truong)))
        do_rong = 0.4
        hinh = Figure(figsize=tuple(self.cai_dat["kich_thuoc"]))
        truc = hinh.subplots()
        truc.bar(
            [diem - do_rong / 2 for diem in vi_tri],
            tang_truong["doanh_thu_nam_co_so"],
            width=do_rong,
            label=f"Năm {cai_dat['nam_co_so']}",
        )
        cot_so_sanh = truc.bar(
            [diem + do_rong / 2 for diem in vi_tri],
            tang_truong["doanh_thu_nam_so_sanh"],
            width=do_rong,
            label=f"Năm {cai_dat['nam_so_sanh']}",
        )
        nhan = [
            "không xác định" if pd.isna(gia_tri) else f"{gia_tri:+.1f}%"
            for gia_tri in tang_truong["tang_truong_phan_tram"]
        ]
        truc.bar_label(cot_so_sanh, labels=nhan)
        truc.set_xticks(vi_tri)
        truc.set_xticklabels(tang_truong[cot_nhom])
        truc.set_xlabel("Nhóm hàng")
        truc.set_ylabel(f"Doanh thu ({self.cai_dat['don_vi_tien']})")
        truc.ticklabel_format(axis="y", style="plain", useOffset=False)
        truc.set_title(f"Doanh thu cùng kỳ và tỷ lệ tăng ({self.mo_ta_ky()})")
        truc.legend()
        hinh.tight_layout()
        return hinh

    def luu_cac_hinh(self, bang: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Ve ba hinh H1, H2, H3 va luu thanh tep anh.

        Tham so:
            bang: bang du lieu da lam sach, do lam_sach tra ve.
            thu_muc_ra: thu muc ghi tep anh, tu tao neu chua co.

        Tra ve:
            Danh sach duong dan cua ba tep da ghi.

        Ngoai le:
            DuLieuRongError: khi khong con dong nao de ve.
            ThieuCotError: khi bang thieu mot cot can dung.
        """
        ten_tep = self.phan_tich.cau_hinh.muc("ten_tep_ra")
        top_nhom, top_bang, tang_truong = self.phan_tich.tinh_ba_bang_ket_qua(bang)
        cac_hinh = {
            ten_tep["hinh_doanh_thu_nhom"]: self.ve_doanh_thu_nhom(top_nhom),
            ten_tep["hinh_ty_trong_bang"]: self.ve_ty_trong_bang(top_nhom, top_bang),
            ten_tep["hinh_tang_truong"]: self.ve_tang_truong(tang_truong),
        }
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        cac_tep = []
        for ten, hinh in cac_hinh.items():
            tep = thu_muc / ten
            hinh.savefig(tep, dpi=self.cai_dat["dpi"], format=self.cai_dat["dinh_dang"])
            cac_tep.append(tep)
        return cac_tep


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do ket qua va luu thanh tep PNG trong thu muc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        thu_muc_ra: thu muc ghi cac tep anh, tu tao neu chua co.

    Tra ve:
        Danh sach duong dan cac tep PNG da ghi.

    Ngoai le:
        DuLieuRongError: khi khong con dong nao de ve.
        ThieuCotError: khi bang thieu mot cot can dung.
    """
    bo_ve = VeBieuDo(PhanTichDoanhThu(CauHinh.tu_tep()))
    return bo_ve.luu_cac_hinh(df, thu_muc_ra)
