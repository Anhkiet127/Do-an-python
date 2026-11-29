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