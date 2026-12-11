"""``BaseManager`` – lớp cha trừu tượng cho các lớp quản lý nghiệp vụ."""

from __future__ import annotations

from abc import ABC

from models.thuc_the_co_so import ThucTheCoSo
from storage.kho_du_lieu_json import KhoDuLieuJson
from utils.ngoai_le import LoiTrungLap, LoiKhongTimThay, TuChoiQuyen
from utils.nhat_ky import lay_logger, ghi_nhat_ky
from utils.kiem_tra_du_lieu import chuan_hoa_van_ban


class QuanLiCoSo(ABC):
    """Cài đặt sẵn CRUD, tìm kiếm và kiểm tra quyền cho các Manager con."""

    MO_HINH: type[ThucTheCoSo] | None = None
    TIEN_TO_MA = "ENT"
    NHAN_THUC_THE = "bản ghi"
    QUYEN_TAO: str | None = None
    QUYEN_SUA: str | None = None
    QUYEN_XOA: str | None = None

    def __init__(self, kho: KhoDuLieuJson, xac_thuc=None) -> None:
        self._kho = kho
        self._cac_muc: list[ThucTheCoSo] = []
        self._xac_thuc = xac_thuc
        self._nhat_ky = lay_logger(self.__class__.__name__)
        self.load()

    # ------------------------------------------------------------------
    @property
    def kho(self) -> KhoDuLieuJson:
        return self._kho

    @property
    def items(self) -> list:
        """Bản ghi người dùng hiện tại được xem (đã lọc theo phạm vi)."""
        loc = self._bo_loc()
        if loc is None:
            return list(self._cac_muc)
        return [muc for muc in self._cac_muc if loc(muc)]

    def __len__(self) -> int:
        return len(self.items)

    # ------------------------------------------------------------------
    # Phạm vi dữ liệu: nhân viên tuyển dụng chỉ thấy phần việc được giao
    # ------------------------------------------------------------------
    def _ten_pham_vi(self) -> str | None:
        """Tên đăng nhập cần giới hạn phạm vi, hoặc ``None`` nếu được xem tất cả."""
        ham = getattr(self._xac_thuc, "ten_pham_vi", None)
        return ham() if ham else None

    def _bo_loc(self):
        """Hàm ``muc -> bool`` lọc theo phạm vi; ``None`` = không giới hạn. Lớp con ghi đè."""
        return None

    def kiem_tra_pham_vi(self, muc) -> None:
        """Chặn thao tác trên bản ghi nằm ngoài phạm vi được giao."""
        loc = self._bo_loc()
        if loc is not None and not loc(muc):
            raise TuChoiQuyen(
                f"{self.NHAN_THUC_THE.capitalize()} “{muc.id}” không thuộc phạm vi được giao "
                "cho bạn. Liên hệ quản trị viên nếu cần xử lý."
            )

    # ------------------------------------------------------------------
    def load(self) -> list:
        """Đọc dữ liệu từ file JSON; bỏ qua bản ghi hỏng thay vì làm sập ứng dụng."""
        raw = self._kho.load()
        items: list[ThucTheCoSo] = []
        for o_nhap in raw:
            if not isinstance(o_nhap, dict):
                self._nhat_ky.warning("Bỏ qua bản ghi không phải object trong %s", self._kho.name)
                continue
            try:
                items.append(self.MO_HINH.tu_dict(o_nhap))
            except (KeyError, TypeError, ValueError) as exc:
                self._nhat_ky.warning(
                    "Bỏ qua bản ghi hỏng trong %s: %s", self._kho.name, exc
                )
        self._cac_muc = items
        return self.items

    def tai_lai(self) -> list:
        return self.load()

    def _luu(self) -> None:
        self._kho.luu([muc.sang_dict() for muc in self._cac_muc])

    # ------------------------------------------------------------------
    def chuan_hoa_id(self, ma_thuc_the: str) -> str:
        return (ma_thuc_the or "").strip().upper()

    def tim(self, ma_thuc_the: str):
        """Trả về bản ghi hoặc ``None`` nếu không có."""
        khoa = self.chuan_hoa_id(ma_thuc_the)
        for muc in self._cac_muc:
            if muc.id == khoa:
                return muc
        return None

    def get(self, ma_thuc_the: str):
        muc = self.tim(ma_thuc_the)
        if muc is None:
            raise LoiKhongTimThay(
                f"Không tìm thấy {self.NHAN_THUC_THE} có mã “{ma_thuc_the}”. "
                "Có thể bản ghi đã bị xóa, hãy làm mới danh sách."
            )
        return muc

    def exists(self, ma_thuc_the: str) -> bool:
        return self.tim(ma_thuc_the) is not None

    def ma_tiep_theo(self) -> str:
        return self._kho.ma_tiep_theo(self.TIEN_TO_MA)

    # ------------------------------------------------------------------
    def add(self, muc, he_thong: bool = False):
        """Thêm bản ghi mới (tự sinh mã nếu chưa có).

        ``system=True`` dành cho luồng công khai (cổng ứng tuyển): dữ liệu đã được
        kiểm tra ở tầng dịch vụ nên bỏ qua bước kiểm tra quyền.
        """
        if not he_thong:
            self._yeu_cau(self.QUYEN_TAO)
        if muc is None:
            raise LoiTrungLap(f"Dữ liệu {self.NHAN_THUC_THE} rỗng.")
        if not muc.id:
            muc.id = self.ma_tiep_theo()
        if self.tim(muc.id) is not None:
            raise LoiTrungLap(
                f"Mã {self.NHAN_THUC_THE} “{muc.id}” đã tồn tại. Vui lòng dùng mã khác."
            )
        muc.kiem_tra_hop_le()
        self._cac_muc.append(muc)
        self._luu()
        self._ghi_log("THÊM", muc)
        return muc

    def them_nhieu(self, items: list, he_thong: bool = False) -> list:
        """Thêm nhiều bản ghi và chỉ ghi file một lần (dùng cho dữ liệu mẫu).

        ``he_thong=True``: bộ sinh dữ liệu mẫu đã tự kiểm tra quyền ``sample.generate``.
        """
        if not he_thong:
            self._yeu_cau(self.QUYEN_TAO)
        staged = list(self._cac_muc)
        existing_ids = {muc.id for muc in staged}
        added = []
        for muc in items:
            if not muc.id:
                muc.id = self._next_id_from(staged)
            if muc.id in existing_ids:
                raise LoiTrungLap(f"Mã “{muc.id}” đã tồn tại.")
            muc.kiem_tra_hop_le()
            staged.append(muc)
            existing_ids.add(muc.id)
            added.append(muc)
        if added:
            self._cac_muc = staged
            self._luu()
            self._nhat_ky.info("Thêm %d %s", len(added), self.NHAN_THUC_THE)
        return added

    def _next_id_from(self, items: list) -> str:
        """Sinh mã kế tiếp dựa trên danh sách đang giữ (kể cả phần vừa thêm)."""
        tien_to = self.TIEN_TO_MA
        toi_da_so = 0
        for muc in items:
            raw = str(muc.id or "").upper()
            if raw.startswith(tien_to) and raw[len(tien_to):].isdigit():
                toi_da_so = max(toi_da_so, int(raw[len(tien_to):]))
        return f"{tien_to}{toi_da_so + 1:03d}"

    def update(self, muc, he_thong: bool = False):
        """Cập nhật bản ghi (khớp theo ``id``)."""
        if not he_thong:
            self._yeu_cau(self.QUYEN_SUA)
        khoa = self.chuan_hoa_id(muc.id)
        for index, hien_tai in enumerate(self._cac_muc):
            if hien_tai.id == khoa:
                muc.kiem_tra_hop_le()
                self._cac_muc[index] = muc
                self._luu()
                self._ghi_log("SỬA", muc)
                return muc
        raise LoiKhongTimThay(
            f"Không tìm thấy {self.NHAN_THUC_THE} có mã “{muc.id}” để cập nhật."
        )

    def delete(self, ma_thuc_the: str) -> None:
        """Xóa bản ghi theo mã."""
        self._yeu_cau(self.QUYEN_XOA)
        muc = self.get(ma_thuc_the)
        self._cac_muc.remove(muc)
        self._luu()
        self._ghi_log("XÓA", muc)

    def clear(self) -> None:
        """Xóa toàn bộ bản ghi trong bộ nhớ và ghi file rỗng (dùng khi sinh lại dữ liệu)."""
        self._cac_muc = []
        self._luu()

    # ------------------------------------------------------------------
    def search(self, **criteria) -> list:
        """Tìm kiếm theo nhiều tiêu chí (so khớp chứa, không phân biệt dấu/hoa thường)."""
        cac_ket_qua = []
        for muc in self.items:
            if self._matches(muc, criteria):
                cac_ket_qua.append(muc)
        return cac_ket_qua

    @staticmethod
    def _matches(muc, criteria: dict) -> bool:
        for khoa, expected in criteria.items():
            if expected is None or expected == "" or expected == []:
                continue
            actual = getattr(muc, khoa, None)
            if callable(actual):
                actual = actual()
            if isinstance(actual, set):
                expected_cac_muc = (
                    [expected] if isinstance(expected, str) else list(expected)
                )
                normalized = {chuan_hoa_van_ban(gia_tri) for gia_tri in actual}
                if not all(chuan_hoa_van_ban(gia_tri) in normalized for gia_tri in expected_cac_muc):
                    return False
            elif isinstance(actual, str):
                if chuan_hoa_van_ban(expected) not in chuan_hoa_van_ban(actual):
                    return False
            elif isinstance(expected, (list, tuple, set)):
                if actual not in expected:
                    return False
            elif actual != expected:
                return False
        return True

    # ------------------------------------------------------------------
    def _yeu_cau(self, quyen: str | None) -> None:
        """Kiểm tra quyền ở tầng nghiệp vụ (không chỉ dựa vào giao diện)."""
        if not quyen or self._xac_thuc is None:
            return
        nguoi_dung = getattr(self._xac_thuc, "nguoi_dung_hien_tai", None)
        if nguoi_dung is None:
            raise TuChoiQuyen("Vui lòng đăng nhập để thực hiện thao tác này.")
        if not nguoi_dung.co_quyen(quyen):
            raise TuChoiQuyen(
                f"Tài khoản “{nguoi_dung.ten_dang_nhap}” ({nguoi_dung.nhan_vai_tro}) không có quyền "
                f"thực hiện thao tác này (yêu cầu quyền: {quyen})."
            )

    def _ghi_log(self, action: str, muc) -> None:
        nguoi_dung = getattr(getattr(self._xac_thuc, "nguoi_dung_hien_tai", None), "ten_dang_nhap", "system")
        ghi_nhat_ky(
            nguoi_dung,
            f"{action} {self.NHAN_THUC_THE.upper()}",
            f"{muc.id} – {muc.ten_hien_thi}",
        )
