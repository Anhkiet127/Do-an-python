"""Cac lop co so dung chung: ngoai le rieng cua du an va lop truu tuong nguon du lieu."""


class LoiDuAn(Exception):
    """Ngoai le goc, moi loi do du an chu dong phat ra deu ke thua tu lop nay."""


class ThieuCotError(LoiDuAn):
    """Bang du lieu thieu it nhat mot cot bat buoc."""


class DuLieuRongError(LoiDuAn):
    """Bang du lieu rong, khong co dong nao de xu ly."""


class CauHinhError(LoiDuAn):
    """Tep cau hinh thieu khoa hoac co gia tri khong hop le."""