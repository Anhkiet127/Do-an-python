"""Nap du lieu tho tu cac tep CSV va hop nhat thanh mot bang rong."""

import logging
from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    CauHinhError,
    DuLieuRongError,
    LoiDuAn,
    NguonDuLieu,
    ThieuCotError,
)

nhat_ky = logging.getLogger(__name__)


def _doc_csv(duong_dan: Path) -> pd.DataFrame:
    """Doc mot tep CSV nguyen trang, doi loi cua pandas thanh loi cua du an.

    Tham so:
        duong_dan: duong dan toi tep CSV.

    Tra ve:
        Bang du lieu, cot ngay con la chuoi, o thieu con nguyen.

    Ngoai le:
        LoiDuAn: khi khong tim thay tep.
        DuLieuRongError: khi tep khong co noi dung.
    """
    try:
        return pd.read_csv(duong_dan, encoding="utf-8")
    except FileNotFoundError as loi:
        raise LoiDuAn(f"Khong tim thay tep du lieu '{duong_dan}'.") from loi
    except pd.errors.EmptyDataError as loi:
        raise DuLieuRongError(f"Tep '{duong_dan}' khong co noi dung.") from loi


class NguonGiaoDich(NguonDuLieu):
    """Doc bang giao dich, noi mot khoa co the xuat hien o nhieu dong."""

    def doc_tep(self) -> pd.DataFrame:
        """Doc tep CSV cua bang giao dich nguyen trang.

        Tra ve:
            Bang du lieu doc tu duong dan cua nguon.
        """
        return _doc_csv(self.duong_dan)


class NguonTraCuu(NguonDuLieu):
    """Doc bang tra cuu, noi cot khoa bat buoc duy nhat.

    Tham so:
        ten: ten goi cua nguon, dung de ghi nhat ky va thong bao loi.
        duong_dan: duong dan toi tep du lieu.
        khoa: ten cot khoa, moi gia tri chi duoc xuat hien mot lan.
        cot_bat_buoc: cac cot phai co, cot khoa duoc tu dong them vao.
    """

    def __init__(
        self,
        ten: str,
        duong_dan: str | Path,
        khoa: str,
        cot_bat_buoc: list[str] | None = None,
    ) -> None:
        cot = list(cot_bat_buoc or [])
        if khoa not in cot:
            cot.append(khoa)
        super().__init__(ten, duong_dan, cot)
        self.khoa = khoa

    def doc_tep(self) -> pd.DataFrame:
        """Doc tep CSV cua bang tra cuu va kiem tra cot khoa khong bi lap.

        Tra ve:
            Bang du lieu doc tu duong dan cua nguon.

        Ngoai le:
            LoiDuAn: khi cot khoa co gia tri lap.
        """
        bang = _doc_csv(self.duong_dan)
        if self.khoa in bang.columns:
            so_lap = int(bang[self.khoa].duplicated().sum())
            if so_lap > 0:
                raise LoiDuAn(
                    f"[{self.ten}] Cot khoa '{self.khoa}' co {so_lap} gia tri lap, "
                    "bang tra cuu phai co khoa duy nhat."
                )
        return bang


class HopNhatDonHang:
    """Ghep cac nguon thanh mot bang rong, bat dau tu bang goc.

    Tham so:
        nguon: tu dien ten nguon -> doi tuong NguonDuLieu.
        bang_goc: ten nguon lam bang trai, moi dong cua no deu duoc giu lai.
        buoc_noi: cac buoc ghep, moi buoc la {"bang": ten nguon, "khoa": ten cot}.
        kieu_noi: kieu ghep cua pandas, mac dinh "left".
    """

    def __init__(
        self,
        nguon: dict[str, NguonDuLieu],
        bang_goc: str,
        buoc_noi: list[dict[str, str]],
        kieu_noi: str = "left",
    ) -> None:
        self.nguon = nguon
        self.bang_goc = bang_goc
        self.buoc_noi = buoc_noi
        self.kieu_noi = kieu_noi

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh, thu_muc: str | Path) -> "HopNhatDonHang":
        """Dung doi tuong HopNhatDonHang tu cau hinh yaml va thu muc chua du lieu.

        Tham so:
            cau_hinh: doi tuong CauHinh da doc cau_hinh.yaml.
            thu_muc: thu muc chua cac tep CSV nguon.

        Tra ve:
            Doi tuong HopNhatDonHang san sang goi hop_nhat().

        Ngoai le:
            LoiDuAn: khi thu_muc khong ton tai.
            CauHinhError: khi mot nguon khong phai bang goc va khong co buoc noi.
        """
        thu_muc = Path(thu_muc)
        if not thu_muc.is_dir():
            raise LoiDuAn(f"Thu muc du lieu '{thu_muc}' khong ton tai.")
        muc_hop_nhat = cau_hinh.muc("hop_nhat")
        bang_goc = muc_hop_nhat["bang_goc"]
        buoc_noi = muc_hop_nhat["buoc_noi"]

        khoa_cua_bang = {}
        for buoc in buoc_noi:
            khoa_cua_bang[buoc["bang"]] = buoc["khoa"]

        nguon = {}
        for mo_ta in cau_hinh.muc("nguon_du_lieu"):
            ten = mo_ta["ten"]
            tep = thu_muc / Path(mo_ta["duong_dan"]).name
            if ten == bang_goc:
                nguon[ten] = NguonGiaoDich(ten, tep, mo_ta["cot_bat_buoc"])
            elif ten in khoa_cua_bang:
                nguon[ten] = NguonTraCuu(ten, tep, khoa_cua_bang[ten], mo_ta["cot_bat_buoc"])
            else:
                raise CauHinhError(f"Nguon '{ten}' khong phai bang goc va khong co buoc noi.")
        return cls(nguon, bang_goc, buoc_noi, muc_hop_nhat["kieu_noi"])

    def hop_nhat(self) -> pd.DataFrame:
        """Doc cac nguon va ghep thanh mot bang rong.

        Tra ve:
            Bang rong, moi dong la mot dong cua bang goc kem cot cua cac bang tra cuu.

        Ngoai le:
            LoiDuAn: khi thieu nguon hoac so dong sau khi ghep khac bang goc.
        """
        if self.bang_goc not in self.nguon:
            raise LoiDuAn(f"Khong co nguon '{self.bang_goc}' de lam bang goc.")
        bang = self.nguon[self.bang_goc].doc()
        so_dong_goc = len(bang)
        nhat_ky.info("Bat dau %r: bang goc co %d dong", self, so_dong_goc)

        for buoc in self.buoc_noi:
            bang = self._noi_mot_buoc(bang, buoc["bang"], buoc["khoa"])

        if len(bang) != so_dong_goc:
            raise LoiDuAn(
                f"So dong sau khi ghep ({len(bang)}) khac bang goc ({so_dong_goc}), "
                "co khoa bi lap o bang tra cuu."
            )
        nhat_ky.info("Xong %r: %d dong, %d cot", self, len(bang), bang.shape[1])
        return bang

    def _noi_mot_buoc(self, trai: pd.DataFrame, ten: str, khoa: str) -> pd.DataFrame:
        """Ghep bang ben trai voi mot bang tra cuu theo mot khoa.

        Tham so:
            trai: bang ghep duoc cho den buoc truoc.
            ten: ten nguon tra cuu can ghep them.
            khoa: ten cot khoa chung cua hai bang.

        Tra ve:
            Bang sau khi ghep them cot cua nguon tra cuu.

        Ngoai le:
            LoiDuAn: khi thieu nguon, trung ten cot hoac khoa tra cuu bi lap.
            ThieuCotError: khi bang ben trai thieu cot khoa.
        """
        if ten not in self.nguon:
            raise LoiDuAn(f"Buoc noi can nguon '{ten}' nhung nguon nay chua duoc khai bao.")
        if khoa not in trai.columns:
            raise ThieuCotError(f"Bang ben trai thieu cot khoa '{khoa}' de ghep '{ten}'.")
        phai = self.nguon[ten].doc()

        cot_trung = [cot for cot in phai.columns if cot in trai.columns and cot != khoa]
        if cot_trung:
            raise LoiDuAn(f"Nguon '{ten}' trung ten cot voi bang da ghep: {cot_trung}.")

        so_khong_khop = int((~trai[khoa].isin(phai[khoa])).sum())
        try:
            bang = trai.merge(phai, on=khoa, how=self.kieu_noi, validate="many_to_one")
        except pd.errors.MergeError as loi:
            raise LoiDuAn(f"Ghep nguon '{ten}' theo khoa '{khoa}' bi tu choi: {loi}") from loi

        nhat_ky.info("Noi '%s' theo '%s': %d dong, %d dong khong khop", ten, khoa,
                     len(bang), so_khong_khop)
        return bang

    @staticmethod
    def luu(bang: pd.DataFrame, duong_dan: str | Path) -> Path:
        """Luu bang hop nhat ra tep CSV, tao thu muc cha neu chua co.

        Tham so:
            bang: bang hop nhat can luu.
            duong_dan: duong dan tep CSV dich, thuong nam trong data/interim.

        Tra ve:
            Duong dan tep da ghi.
        """
        tep = Path(duong_dan)
        tep.parent.mkdir(parents=True, exist_ok=True)
        bang.to_csv(tep, index=False)
        nhat_ky.info("Da luu bang hop nhat tai %s", tep)
        return tep

    def __len__(self) -> int:
        """Tra ve so buoc noi can thuc hien."""
        return len(self.buoc_noi)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta ngan gon, dung khi ghi nhat ky."""
        return f"HopNhatDonHang(bang_goc={self.bang_goc!r}, so_buoc_noi={len(self)})"


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu tho va hop nhat thanh mot bang rong chua lam sach.

    Tham so:
        duong_dan: thu muc chua cac tep CSV nguon, vi du data/raw.

    Tra ve:
        Bang rong, cot ngay con la chuoi, o thieu con nguyen.

    Ngoai le:
        LoiDuAn: khi thu muc khong ton tai hoac cac nguon khong ghep duoc.
        ThieuCotError: khi mot nguon thieu cot bat buoc.
        DuLieuRongError: khi mot nguon khong co dong nao.
        CauHinhError: khi cau hinh sai.
    """
    return HopNhatDonHang.tu_cau_hinh(CauHinh.tu_tep(), duong_dan).hop_nhat()