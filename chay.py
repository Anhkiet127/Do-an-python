import argparse
import json
import logging
import platform
import sys
import time
from pathlib import Path

import pandas as pd

THU_MUC_GOC = Path(__file__).resolve().parent
THU_MUC_SRC = THU_MUC_GOC / "src"

if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from olist_doanh_thu.bieu_do import VeBieuDo
from olist_doanh_thu.cau_hinh import CauHinh
from olist_doanh_thu.lam_sach import LamSachDonHang
from olist_doanh_thu.lop_co_so import CauHinhError, LoiDuAn
from olist_doanh_thu.nap import HopNhatDonHang
from olist_doanh_thu.phan_tich import PhanTichDoanhThu

nhat_ky = logging.getLogger(__name__)


def doc_tham_so() -> argparse.Namespace:
    """Doc giai doan can chay va duong dan tep cau hinh."""
    bo_doc = argparse.ArgumentParser(
        description="Nap, lam sach va phan tich doanh thu Olist."
    )
    bo_doc.add_argument(
        "--giai-doan",
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        required=True,
        help="Giai doan can chay",
    )
    bo_doc.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan tep cau hinh, mac dinh la cau_hinh.yaml.",
    )
    return bo_doc.parse_args()


def cau_hinh_nhat_ky(cau_hinh: CauHinh) -> None:
    """Ghi chi tiet qua trinh chay vao tep nhat ky."""
    muc = cau_hinh.muc("nhat_ky")
    ten_muc = str(muc["muc"]).upper()
    cap_do = getattr(logging, ten_muc, None)
    if not isinstance(cap_do, int):
        raise CauHinhError(f"Muc nhat ky khong hop le: {ten_muc}.")
    tep = cau_hinh.duong_dan("nhat_ky")
    tep.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=cap_do,
        format=muc["dinh_dang"],
        handlers=[logging.FileHandler(tep, mode="w", encoding="utf-8")],
        force=True,
    )


def tep_hop_nhat(cau_hinh: CauHinh) -> Path:
    """Tra ve duong dan bang hop nhat."""
    return cau_hinh.duong_dan("interim") / cau_hinh.muc("tep_trung_gian")["hop_nhat"]


def tep_bang_sach(cau_hinh: CauHinh) -> Path:
    """Tra ve duong dan bang lam sach."""
    return cau_hinh.duong_dan("processed") / cau_hinh.muc("tep_trung_gian")["sach"]


def chay_nap(cau_hinh: CauHinh) -> pd.DataFrame:
    """Nap, hop nhat va luu bang du lieu tho."""
    bo_hop_nhat = HopNhatDonHang.tu_cau_hinh(cau_hinh, cau_hinh.duong_dan("raw"))
    bang_tho = bo_hop_nhat.hop_nhat()
    bo_hop_nhat.luu(bang_tho, tep_hop_nhat(cau_hinh))
    nhat_ky.info("Nap xong: %d dong", len(bang_tho))
    print("[xong] nap")
    return bang_tho


def doc_bang_hop_nhat(cau_hinh: CauHinh) -> pd.DataFrame:
    """Doc bang trung gian khi chay rieng giai doan lam sach."""
    tep = tep_hop_nhat(cau_hinh)
    try:
        return pd.read_csv(tep, encoding="utf-8")
    except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError) as loi:
        raise LoiDuAn(
            f"Khong doc duoc bang hop nhat '{tep}': {loi}. "
            "Hay kiem tra tep hoac chay giai doan nap."
        ) from loi


def chay_lam_sach(
    cau_hinh: CauHinh,
    bang_tho: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Lam sach, thong ke thay doi va luu bang sach."""
    bo_lam_sach = LamSachDonHang(cau_hinh)
    bang_sach = bo_lam_sach.lam_sach(bang_tho)
    thong_ke = bo_lam_sach.thong_ke(bang_tho, bang_sach)
    bo_lam_sach.luu(bang_sach, tep_bang_sach(cau_hinh))
    nhat_ky.info("Thong ke lam sach: %s", thong_ke)
    print("[xong] lam-sach")
    return bang_sach, thong_ke


def chay_phan_tich(
    cau_hinh: CauHinh,
    bang_sach: pd.DataFrame,
) -> tuple[dict[str, object], list[Path]]:
    """Tinh ket qua phan tich va luu ba bang CSV."""
    bo_phan_tich = PhanTichDoanhThu(cau_hinh)
    ket_qua = bo_phan_tich.tra_loi_cau_hoi(bang_sach)
    cac_bang = bo_phan_tich.luu_cac_bang(bang_sach)
    nhat_ky.info("Da luu cac bang: %s", cac_bang)
    print("[xong] phan-tich")
    return ket_qua, cac_bang


def chay_bieu_do(
    cau_hinh: CauHinh,
    bang_sach: pd.DataFrame,
) -> list[Path]:
    """Ve va luu bieu do tu bang sach."""
    bo_phan_tich = PhanTichDoanhThu(cau_hinh)
    bo_ve = VeBieuDo(bo_phan_tich)
    cac_hinh = bo_ve.luu_cac_hinh(bang_sach, cau_hinh.duong_dan("hinh"))
    nhat_ky.info("Da luu cac hinh: %s", cac_hinh)
    print("[xong] bieu-do")
    return cac_hinh


def ghi_tom_tat(
    cau_hinh: CauHinh,
    bang_tho: pd.DataFrame,
    bang_sach: pd.DataFrame,
    thong_ke: dict[str, int],
    ket_qua: dict[str, object],
    cac_hinh: list[Path],
    cac_bang: list[Path],
    thoi_gian: float,
) -> Path:
    """Ghi tom tat cua mot lan chay day du ra JSON UTF-8."""
    tom_tat = {
        "nhom": cau_hinh.muc("nhom"),
        "thanh_vien": cau_hinh.muc("thanh_vien"),
        "cau_hoi": cau_hinh.muc("cau_hoi"),
        "nguon_du_lieu": cau_hinh.muc("nguon_du_lieu"),
        "so_dong_tho": len(bang_tho),
        "so_dong_sach": len(bang_sach),
        "thong_ke_lam_sach": thong_ke,
        "ket_qua": ket_qua,
        "hinh": [tep.relative_to(THU_MUC_GOC).as_posix() for tep in cac_hinh],
        "bang": [tep.relative_to(THU_MUC_GOC).as_posix() for tep in cac_bang],
        "seed": cau_hinh.seed,
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(thoi_gian, 3),
    }
    tep = cau_hinh.duong_dan("tom_tat")
    tep.parent.mkdir(parents=True, exist_ok=True)
    with tep.open("w", encoding="utf-8") as luong:
        json.dump(tom_tat, luong, ensure_ascii=False, indent=2, allow_nan=False)
    nhat_ky.info("Da ghi tom tat tai %s.", tep)
    return tep


def main() -> int:
    """Doc tham so, chay giai doan duoc chon va tra ma ket thuc."""
    tham_so = doc_tham_so()
    bat_dau = time.perf_counter()

    try:
        cau_hinh = CauHinh.tu_tep(tham_so.cau_hinh)
        cau_hinh_nhat_ky(cau_hinh)
        giai_doan = tham_so.giai_doan
        if giai_doan == "nap":
            chay_nap(cau_hinh)
        elif giai_doan == "lam-sach":
            bang_tho = doc_bang_hop_nhat(cau_hinh)
            chay_lam_sach(cau_hinh, bang_tho)
        elif giai_doan in ("phan-tich", "bieu-do"):
            bo_lam_sach = LamSachDonHang(cau_hinh)
            bang_sach = bo_lam_sach.doc_bang_sach(tep_bang_sach(cau_hinh))
            if giai_doan == "phan-tich":
                chay_phan_tich(cau_hinh, bang_sach)
            else:
                chay_bieu_do(cau_hinh, bang_sach)
        else:
            bang_tho = chay_nap(cau_hinh)
            bang_sach, thong_ke = chay_lam_sach(cau_hinh, bang_tho)
            ket_qua, cac_bang = chay_phan_tich(cau_hinh, bang_sach)
            cac_hinh = chay_bieu_do(cau_hinh, bang_sach)
            thoi_gian = time.perf_counter() - bat_dau
            ghi_tom_tat(
                cau_hinh,
                bang_tho,
                bang_sach,
                thong_ke,
                ket_qua,
                cac_hinh,
                cac_bang,
                thoi_gian,
            )
    except (LoiDuAn, OSError, pd.errors.ParserError, pd.errors.EmptyDataError) as loi:
        nhat_ky.error("%s", loi)
        print(f"[loi] {loi}", file=sys.stderr)
        return 1
    except Exception:  # noqa: BLE001
        nhat_ky.exception("Loi bat ngo khi chay chuong trinh.")
        print(
            "[loi] Da xay ra loi bat ngo. "
            "Hay xem file nhat ky de biet chi tiet.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
