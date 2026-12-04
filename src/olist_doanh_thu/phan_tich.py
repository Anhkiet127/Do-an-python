"""Phan tich doanh thu theo nhom hang va bang, ty trong, tang truong."""

from __future__ import annotations

import pandas as pd


class PhanTichDoanhThu:
    """Tinh doanh thu theo nhom hang va bang, ty trong, tang truong."""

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
    def loc_don_hop_le(
        bang: pd.DataFrame,
        cot_trang_thai: str,
        trang_thai_loai: list[str],
    ) -> pd.DataFrame:
        """Loc bo cac don co trang thai khong hop le (vi du: canceled, unavailable).

        Khong sua bang dau vao.

        Tham so:
            bang: Bang du lieu chua cot trang_thai.
            cot_trang_thai: Ten cot chua trang thai don.
            trang_thai_loai: Danh sach gia tri trang thai can loai bo.

        Tra ve:
            Bang moi chi chua cac don co trang thai hop le.
        """
        if not trang_thai_loai:
            return bang.copy()
        return bang[~bang[cot_trang_thai].isin(trang_thai_loai)].copy()

    @staticmethod
    def loc_theo_ky(
        bang: pd.DataFrame,
        cot_ngay: str,
        cac_nam: list[int],
        thang_bat_dau: int,
        thang_ket_thuc: int,
    ) -> pd.DataFrame:
        """Loc cac dong nam trong ky thoi gian duoc chi dinh.

        Ky la cac thang tu thang_bat_dau den thang_ket_thuc (tinh ca hai dau)
        trong cac nam duoc liet ke.

        Tham so:
            bang: Bang du lieu chua cot ngay.
            cot_ngay: Ten cot kieu datetime chua ngay dat don.
            cac_nam: Danh sach cac nam can giu lai.
            thang_bat_dau: Thang dau ky (tinh ca thang nay).
            thang_ket_thuc: Thang cuoi ky (tinh ca thang nay).

        Tra ve:
            Bang moi chi chua cac dong trong ky.
        """
        ngay = bang[cot_ngay]
        mask = (
            ngay.dt.year.isin(cac_nam)
            & ngay.dt.month.between(thang_bat_dau, thang_ket_thuc)
        )
        return bang[mask].copy()
