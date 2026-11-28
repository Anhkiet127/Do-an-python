"""Cac lop co so dung chung: ngoai le rieng cua du an va lop truu tuong nguon du lieu."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class LoiDuAn(Exception):
    """Ngoai le goc, moi loi do du an chu dong phat ra deu ke thua tu lop nay."""


class ThieuCotError(LoiDuAn):
    """Bang du lieu thieu it nhat mot cot bat buoc."""


class DuLieuRongError(LoiDuAn):
    """Bang du lieu rong, khong co dong nao de xu ly."""


class CauHinhError(LoiDuAn):
    """Tep cau hinh thieu khoa hoac co gia tri khong hop le."""


class NguonDuLieu(ABC):
    """Lop truu tuong cho moi loai nguon du lieu.

    Lop con cai dat doc_tep() de doc dung mot loai nguon. Ham doc() la khuon chung:
    goi doc_tep() roi kiem tra bang rong va cot bat buoc. Lop nay khong ep kieu va
    khong lam sach, de khau lam sach con thay duoc khuyet tat cua du lieu goc.

    Tham so:
        ten: ten goi cua nguon, dung de ghi nhat ky va thong bao loi.
        duong_dan: duong dan toi tep du lieu.
        cot_bat_buoc: cac cot phai co trong du lieu cua nguon.
    """

    def __init__(
        self,
        ten: str,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | None = None,
    ) -> None:
        self.ten = ten
        self.duong_dan = Path(duong_dan)
        self.cot_bat_buoc = list(cot_bat_buoc or [])

    def doc(self) -> pd.DataFrame:
        """Doc nguon, kiem tra bang roi tra ve nguyen trang, chua lam sach.

        Tra ve:
            Bang du lieu cua nguon, cot ngay van la chuoi, o thieu con nguyen.

        Ngoai le:
            DuLieuRongError: khi bang khong co dong nao.
            ThieuCotError: khi thieu it nhat mot cot bat buoc.
        """
        bang = self.doc_tep()
        if bang.empty:
            raise DuLieuRongError(f"[{self.ten}] Tep '{self.duong_dan}' khong co dong nao.")
        cot_thieu = []
        for cot in self.cot_bat_buoc:
           if cot not in bang.columns:
              cot_thieu.append(cot)
        if cot_thieu:
            raise ThieuCotError(
                f"[{self.ten}] Tep '{self.duong_dan}' thieu cac cot: {cot_thieu}."
            )
        return bang

    @abstractmethod
    def doc_tep(self) -> pd.DataFrame:
        """Doc tep cua nguon nay va tra ve bang du lieu chua kiem tra.

        Tra ve:
            Bang du lieu doc tu duong dan cua nguon.
        """