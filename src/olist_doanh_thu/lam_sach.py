"""Lam sach bang hop nhat va thong ke cac thay doi."""

import logging
from pathlib import Path
from typing import Any

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import CauHinhError, DuLieuRongError, LoiDuAn, ThieuCotError

nhat_ky = logging.getLogger(__name__)


class LamSachDonHang:
    """Lam sach bang hop nhat don hang va thong ke nhung gi da sua.

    Tham so:
        cau_hinh: doi tuong CauHinh da doc cau_hinh.yaml, lop chi doc muc lam_sach va
            danh sach cot ngay cua muc nguon_du_lieu.
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        self.cau_hinh = cau_hinh
        self._muc = cau_hinh.muc("lam_sach")
    

    def _lay(self, khoa: str) -> Any:
        """Lay mot gia tri trong muc lam_sach cua cau hinh.

        Tham so:
            khoa: ten khoa trong muc lam_sach, vi du "khoa_trung".

        Tra ve:
            Gia tri cua khoa do.

        Ngoai le:
            CauHinhError: khi muc lam_sach khong co khoa do.
        """
        if khoa not in self._muc:
            raise CauHinhError(f"Muc lam_sach khong co khoa: {khoa}")
        return self._muc[khoa]

    @property
    def cot_ngay(self) -> list[str]:
        """Danh sach cac cot ngay cua bang hop nhat, gop tu muc nguon_du_lieu."""
        cac_cot: list[str] = []
        for nguon in self.cau_hinh.muc("nguon_du_lieu"):
            for cot in nguon.get("cot_ngay") or []:
                if cot not in cac_cot:
                    cac_cot.append(cot)
        return cac_cot

    def kiem_tra_dau_vao(self, bang: pd.DataFrame) -> None:
        """Kiem tra bang dau vao co du lieu va du cot bat buoc.

        Tham so:
            bang: bang hop nhat chua lam sach.

        Ngoai le:
            DuLieuRongError: khi bang khong co dong nao hoac mot cot bat buoc
                toan gia tri thieu.
            ThieuCotError: khi bang thieu it nhat mot cot bat buoc.
        """
        if bang.empty:
            raise DuLieuRongError("Bang du lieu dau vao khong co dong nao.")
        cot_bat_buoc = self._lay("cot_bat_buoc")
        cot_thieu = [cot for cot in cot_bat_buoc if cot not in bang.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Bang du lieu thieu cac cot bat buoc: {cot_thieu}"
            )
        cot_toan_thieu = [cot for cot in cot_bat_buoc if bang[cot].isna().all()]
        if cot_toan_thieu:
            raise DuLieuRongError(
                f"Cac cot bat buoc chi chua gia tri thieu: {cot_toan_thieu}"
            )

    def bo_dong_trung(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Bo cac dong trung khoa, giu dong xuat hien dau tien.

        Tham so:
            bang: bang hop nhat da qua kiem tra dau vao.

        Tra ve:
            Bang khong con dong trung khoa, chi so dong cua cac dong con lai khong doi.
        """
        khoa = self._lay("khoa_trung")
        so_dong_vao = len(bang)
        kq = bang.drop_duplicates(subset=khoa, keep="first")
        so_dong_ra = len(kq)
        nhat_ky.info(f"Bo dong trung theo {khoa}: vao {so_dong_vao}, "
                     f"ra {so_dong_ra}, bi loai {so_dong_vao - so_dong_ra}")
        return kq        

    def ep_kieu_ngay(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Ep cac cot ngay tu chuoi sang datetime, o khong doc duoc thanh NaT.

        Tham so:
            bang: bang co cot ngay con la chuoi.

        Tra ve:
            Ban sao cua bang voi cac cot ngay kieu datetime.
        """
        kq = bang.copy()
        dinh_dang = self._lay("dinh_dang_ngay")
        for cot in self.cot_ngay:
            if cot in kq.columns:
                kq[cot] = pd.to_datetime(kq[cot], format=dinh_dang, errors="coerce")
        return kq

    def ep_kieu_so(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Ep cac cot so trong cau hinh sang so thuc, o khong doc duoc thanh NaN.

        Tham so:
            bang: bang co cot so co the sai kieu.

        Tra ve:
            Ban sao cua bang voi cac cot so kieu so thuc.
        """
        kq = bang.copy()
        for cot in self._lay("cot_so"):
            if cot in kq.columns:
                kq[cot] = pd.to_numeric(kq[cot], errors="coerce").astype("float64")
        return kq

    def sua_ten_danh_muc(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Sua cac ten danh muc sai chinh ta o cot nhom hang tieng Anh.

        Tham so:
            bang: bang hop nhat.

        Tra ve:
            Ban sao cua bang voi ten danh muc da duoc sua theo bang chuan hoa.
        """
        cot = self._lay("cot_nhom_hang_dich")
        if cot not in bang.columns:
            raise ThieuCotError(f"Bang du lieu thieu cot '{cot}'.")
        kq = bang.copy()
        chuan_hoa = self._lay("chuan_hoa_danh_muc")
        kq[cot] = kq[cot].replace(chuan_hoa)
        so_dong_sua = int((bang[cot].notna() & kq[cot].notna() & bang[cot].ne(kq[cot])).sum())
        nhat_ky.info(f"Sua ten danh muc: {so_dong_sua} dong")
        return kq
        

    def dien_nhom_hang_thieu(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Dien o thieu o cot nhom hang tieng Anh: ten goc truoc, nhan unknown sau.

        Tham so:
            bang: bang hop nhat da sua ten danh muc.

        Tra ve:
            Ban sao cua bang, cot nhom hang tieng Anh khong con o thieu.
        """
        cot_goc = self._lay("cot_nhom_hang")
        cot_dich = self._lay("cot_nhom_hang_dich")
        cot_thieu = [cot for cot in [cot_goc, cot_dich] if cot not in bang.columns]
        if cot_thieu:
            raise ThieuCotError(f"Bang du lieu thieu cac cot: {cot_thieu}.")
        kq = bang.copy()
        thieu_ban_dau = kq[cot_dich].isna()
        if self._lay("dung_ten_goc_khi_thieu_ban_dich"):
            kq[cot_dich] = kq[cot_dich].fillna(kq[cot_goc])
        nhan_thieu = self._lay("nhan_nhom_hang_thieu")
        kq[cot_dich] = kq[cot_dich].fillna(nhan_thieu)
        so_o_dien = int(thieu_ban_dau.sum())
        nhat_ky.info(f"Dien nhom hang thieu: {so_o_dien} o")
        return kq

    def lam_sach(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang hop nhat theo thu tu da chot, khong sua bang dau vao.

        Tham so:
            bang: bang hop nhat do nap_du_lieu tra ve, chua lam sach.

        Tra ve:
            Bang da lam sach, giu nguyen chi so dong cua cac dong con lai.

        Ngoai le:
            DuLieuRongError: khi bang rong hoac mot cot bat buoc toan gia tri thieu.
            ThieuCotError: khi bang thieu cot bat buoc.
        """
        self.kiem_tra_dau_vao(bang)
        kq = bang.copy()
        kq = self.bo_dong_trung(kq)
        kq = self.ep_kieu_ngay(kq)
        kq = self.ep_kieu_so(kq)
        kq = self.sua_ten_danh_muc(kq)
        kq = self.dien_nhom_hang_thieu(kq)
        return kq

    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Dem nhung gi lam_sach da sua bang cach so hai bang theo chi so dong.

        Tham so:
            truoc: bang hop nhat chua lam sach.
            sau: bang do lam_sach tra ve tu bang truoc.

        Tra ve:
            Tu dien dung 4 khoa gia_tri_thieu, ban_ghi_trung, kieu_sai,
            danh_muc_chuan_hoa, moi gia tri la so nguyen cua Python.

        Ngoai le:
            ThieuCotError: khi truoc hoac sau thieu cot nhom hang tieng Anh.
        """
        cot_dich = self._lay("cot_nhom_hang_dich")
        if cot_dich not in truoc.columns or cot_dich not in sau.columns:
            raise ThieuCotError(f"Ca hai bang phai co cot nhom hang tieng Anh '{cot_dich}'.")
        truoc_con_lai = truoc.loc[sau.index, cot_dich]
        gia_tri_thieu = int((truoc_con_lai.isna() & sau[cot_dich].notna()).sum())
        danh_muc_chuan_hoa = int(
            (
                truoc_con_lai.notna()
                & sau[cot_dich].notna()
                & truoc_con_lai.ne(sau[cot_dich])
            ).sum()
        )
        cac_cot_ep_kieu = self.cot_ngay + self._lay("cot_so")
        kieu_sai = 0
        for cot in cac_cot_ep_kieu:
            if cot not in truoc.columns or cot not in sau.columns:
                continue
            if truoc[cot].dtype != sau[cot].dtype:
                kieu_sai += int(truoc.loc[sau.index, cot].notna().sum())
        return {
            "gia_tri_thieu": gia_tri_thieu,
            "ban_ghi_trung": int(len(truoc) - len(sau)),
            "kieu_sai": int(kieu_sai),
            "danh_muc_chuan_hoa": danh_muc_chuan_hoa,
        }

    @staticmethod
    def luu(bang: pd.DataFrame, duong_dan: str | Path) -> Path:
        """Luu bang sach ra tep CSV, tao thu muc cha neu chua co.

        Tham so:
            bang: bang sach can luu.
            duong_dan: duong dan tep CSV dich, thuong nam trong data/processed.

        Tra ve:
            Duong dan tep da ghi.
        """
        tep = Path(duong_dan)
        tep.parent.mkdir(parents=True, exist_ok=True)
        bang.to_csv(tep, index=False)
        nhat_ky.info(f"Luu bang sach tai {tep}")
        return tep

    def doc_bang_sach(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc lai tep bang sach va ep lai kieu ngay, kieu so (viet khi lam chay.py).

        Tham so:
            duong_dan: duong dan tep CSV bang sach.

        Tra ve:
            Bang sach voi cot ngay kieu datetime va cot so kieu so thuc.

        Ngoai le:
            LoiDuAn: khi khong tim thay tep.
        """
        tep = Path(duong_dan)
        try:
            bang = pd.read_csv(tep, encoding="utf-8")
        except FileNotFoundError as loi:
            raise LoiDuAn(f"Khong tim thay tep bang sach '{tep}'.") from loi
        bang = self.ep_kieu_ngay(bang)
        bang = self.ep_kieu_so(bang)
        return bang


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang hop nhat don hang.

    Tham so:
        df: bang hop nhat do nap_du_lieu tra ve.

    Tra ve:
        Bang da lam sach.

    Ngoai le:
        DuLieuRongError: khi bang rong hoac mot cot bat buoc toan gia tri thieu.
        ThieuCotError: khi bang thieu cot bat buoc.
    """
    cau_hinh = CauHinh.tu_tep()
    bo_lam_sach = LamSachDonHang(cau_hinh)
    return bo_lam_sach.lam_sach(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke nhung gi da sua giua bang truoc va bang sau khi lam sach.

    Tham so:
        truoc: bang hop nhat chua lam sach.
        sau: bang do lam_sach tra ve.

    Tra ve:
        Tu dien dung 4 khoa gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        ThieuCotError: khi truoc hoac sau thieu cot nhom hang tieng Anh.
    """
    cau_hinh = CauHinh.tu_tep()
    bo_lam_sach = LamSachDonHang(cau_hinh)
    return bo_lam_sach.thong_ke(truoc, sau)