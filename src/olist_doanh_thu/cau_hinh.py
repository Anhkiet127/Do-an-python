"""Doc va kiem tra tep cau_hinh.yaml, cung cap gia tri cau hinh cho cac lop khac."""

from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import CauHinhError

MUC_BAT_BUOC = (
    "nhom",
    "thanh_vien",
    "cau_hoi",
    "seed",
    "duong_dan",
    "nguon_du_lieu",
    "hop_nhat",
    "lam_sach",
    "phan_tich",
    "bieu_do",
)


class CauHinh:
    """Giu noi dung cau_hinh.yaml va cho cac lop khac lay gia tri ra dung.

    Tham so:
        du_lieu: tu dien da doc tu tep yaml, thuong lay qua CauHinh.tu_tep().
    """

    def __init__(self, du_lieu: dict[str, Any]) -> None:
        self._du_lieu = du_lieu
        self.kiem_tra()

    @staticmethod
    def thu_muc_goc() -> Path:
        """Tra ve thu muc goc cua kho ma nguon.

        Tra ve:
            Duong dan thu muc chua cau_hinh.yaml, chay.py va src/.
        """
        return Path(__file__).resolve().parents[2]

    @classmethod
    def tu_tep(cls, duong_dan: str | Path = "cau_hinh.yaml") -> "CauHinh":
        """Doc tep yaml va tao doi tuong CauHinh.

        Tham so:
            duong_dan: duong dan toi tep yaml, neu tuong doi thi tinh tu thu muc goc kho.

        Tra ve:
            Doi tuong CauHinh da duoc kiem tra.

        Ngoai le:
            CauHinhError: khi khong tim thay tep, tep sai dinh dang hoac thieu muc.
        """
        tep = Path(duong_dan)
        if not tep.is_absolute():
            tep = cls.thu_muc_goc() / tep
        try:
            with tep.open(encoding="utf-8") as luong:
                du_lieu = yaml.safe_load(luong)
        except FileNotFoundError as loi:
            raise CauHinhError(f"Khong tim thay tep cau hinh '{tep}'.") from loi
        except yaml.YAMLError as loi:
            raise CauHinhError(f"Tep cau hinh '{tep}' sai dinh dang yaml: {loi}") from loi
        if not isinstance(du_lieu, dict):
            raise CauHinhError(f"Tep cau hinh '{tep}' phai la mot bang khoa va gia tri.")
        return cls(du_lieu)

    @property
    def seed(self) -> int:
        """Gia tri hat giong ngau nhien dung chung cho ca chuong trinh."""
        return self._du_lieu["seed"]

    def muc(self, ten: str) -> Any:
        """Lay mot muc o cap ngoai cung cua tep cau hinh.

        Tham so:
            ten: ten muc, vi du "phan_tich" hoac "nguon_du_lieu".

        Tra ve:
            Noi dung cua muc do (tu dien hoac danh sach).

        Ngoai le:
            CauHinhError: khi cau hinh khong co muc ten do.
        """
        if ten not in self._du_lieu:
            raise CauHinhError(f"Cau hinh khong co muc '{ten}'.")
        return self._du_lieu[ten]

    def duong_dan(self, ten: str) -> Path:
        """Doi mot duong dan trong muc duong_dan thanh Path day du tu thu muc goc kho.

        Tham so:
            ten: khoa trong muc duong_dan, vi du "raw" hoac "hinh".

        Tra ve:
            Duong dan day du toi thu muc hoac tep do.

        Ngoai le:
            CauHinhError: khi muc duong_dan khong co khoa ten do.
        """
        cac_duong_dan = self.muc("duong_dan")
        if ten not in cac_duong_dan:
            raise CauHinhError(f"Muc duong_dan khong co khoa '{ten}'.")
        return self.thu_muc_goc() / cac_duong_dan[ten]

    def kiem_tra(self) -> None:
        """Kiem tra cau hinh co du cac muc bat buoc va seed hop le.

        Ngoai le:
            CauHinhError: khi thieu muc bat buoc hoac seed khong phai so nguyen.
        """
        thieu = [muc for muc in MUC_BAT_BUOC if muc not in self._du_lieu]
        if thieu:
            raise CauHinhError(f"Tep cau hinh thieu cac muc: {thieu}.")
        seed = self._du_lieu["seed"]
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise CauHinhError(f"Gia tri 'seed' phai la so nguyen, nhung dang la {seed!r}.")