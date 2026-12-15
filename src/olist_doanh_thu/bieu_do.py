"""Dung va luu cac bieu do ket qua cua du an."""

from .phan_tich import PhanTichDoanhThu


class VeBieuDo:
    """Dung cac bieu do ket qua tu cac bang do PhanTichDoanhThu tinh ra.

    Tham so:
        phan_tich: doi tuong PhanTichDoanhThu, cung cap cac bang ket qua va cau hinh.
    """

    def __init__(self, phan_tich: PhanTichDoanhThu) -> None:
        self.phan_tich = phan_tich
        self.cai_dat = phan_tich.cau_hinh.muc("bieu_do")
