"""Cac lop co so dung chung: ngoai le rieng cua du an va lop truu tuong nguon du lieu."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


# =============================================================================
# PHAN 1 – CAC NGOAI LE (loi tuy chinh cho du an)
# =============================================================================
# Muc dich: thay vi de Python bao loi chung chung, chung ta phat ra loi ro rang
# hon de de biet nguyen nhan khi chuong trinh gap su co.

class LoiDuAn(Exception):
    """Lop cha cua moi loi trong du an.
    
    Moi loi cu the duoi day deu ke thua tu lop nay.
    Lam vay de co the bat toan bo loi du an bang: except LoiDuAn.
    """


class ThieuCotError(LoiDuAn):
    """Phat ra khi bang du lieu thieu cot can thiet.
    
    Vi du: doc file CSV nhung khong thay cot 'order_id'.
    """


class DuLieuRongError(LoiDuAn):
    """Phat ra khi bang du lieu hoan toan rong (0 dong).
    
    Vi du: file CSV chi co dong tieu de, khong co du lieu.
    """


class CauHinhError(LoiDuAn):
    """Phat ra khi file cau hinh (cau_hinh.yaml) co van de.
    
    Vi du: thieu khoa can thiet hoac gia tri khong hop le.
    """


# =============================================================================
# PHAN 2 – LOP TRUU TUONG NGUON DU LIEU
# =============================================================================
# Muc dich: dat ra quy tac chung ma moi "nguon du lieu" deu phai tuan theo.
# Lop nay KHONG the dung truc tiep -- lop con (NguonGiaoDich, NguonTraCuu)
# phai ke thua va hoan thien phuong thuc doc_tep().

class NguonDuLieu(ABC):
    """Lop cha truu tuong cho moi loai nguon du lieu (CSV, ...).

    Quy tac su dung:
    - Lop con PHAI cai dat phuong thuc ``doc_tep()`` de doc file cu the.
    - Goi ``.doc()`` de lay DataFrame da duoc kiem tra day du.

    Tham so khoi tao:
        ten         : Ten goi cho nguon nay (vi du: "don_hang"), dung de in log.
        duong_dan   : Duong dan toi file du lieu.
        cot_bat_buoc: Danh sach ten cot phai co trong file. Neu thieu -> ThieuCotError.
        cot_ngay    : Danh sach ten cot kieu ngay gio. Se tu dong ep sang datetime.
    """

    def __init__(
        self,
        ten: str,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | None = None,
        cot_ngay: list[str] | None = None,
    ) -> None:
        self.ten = ten
        self.duong_dan = Path(duong_dan)
        self.cot_bat_buoc = cot_bat_buoc or []  # mac dinh: danh sach rong
        self.cot_ngay = cot_ngay or []           # mac dinh: danh sach rong

    # -------------------------------------------------------------------------
    # Phuong thuc chinh -- lop con GOI phuong thuc nay de lay du lieu
    # -------------------------------------------------------------------------
    def doc(self) -> pd.DataFrame:
        """Doc du lieu, kiem tra, ep kieu ngay va tra ve DataFrame sach.

        Cac buoc thuc hien theo thu tu:
            1. Goi doc_tep() de lay du lieu tho.
            2. Kiem tra bang co rong khong.
            3. Kiem tra cac cot bat buoc co du khong.
            4. Ep cac cot ngay sang kieu datetime.
            5. Tra ve DataFrame.

        Raises:
            DuLieuRongError : Neu bang khong co dong nao.
            ThieuCotError   : Neu thieu cot bat buoc.
        """
        # Buoc 1: goi ham doc cu the cua lop con
        df = self.doc_tep()

        # Buoc 2: kiem tra rong
        if df.empty:
            raise DuLieuRongError(
                f"[{self.ten}] File '{self.duong_dan}' khong co dong du lieu nao."
            )

        # Buoc 3: kiem tra cot bat buoc
        cot_thieu = set(self.cot_bat_buoc) - set(df.columns)
        if cot_thieu:
            raise ThieuCotError(
                f"[{self.ten}] Thieu cac cot: {sorted(cot_thieu)}."
            )

        # Buoc 4: ep cot ngay sang datetime
        for ten_cot in self.cot_ngay:
            if ten_cot in df.columns:
                df[ten_cot] = pd.to_datetime(df[ten_cot], errors="coerce")

        return df

    # -------------------------------------------------------------------------
    # Phuong thuc truu tuong -- lop con PHAI cai dat
    # -------------------------------------------------------------------------
    @abstractmethod
    def doc_tep(self) -> pd.DataFrame:
        """Doc file va tra ve DataFrame.

        Lop con PHAI ghi de phuong thuc nay.
        Vi du don gian nhat:
            def doc_tep(self):
                return pd.read_csv(self.duong_dan)
        """
