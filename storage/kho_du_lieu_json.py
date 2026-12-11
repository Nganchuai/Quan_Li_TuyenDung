"""``JsonRepository`` – đọc/ghi file JSON an toàn (mục 6.3).

Đặc điểm:
- Dùng ``with`` để quản lý file.
- File chưa tồn tại → tạo file rỗng ``[]``.
- File rỗng → trả về ``[]``.
- JSON sai định dạng → ném ``StorageError`` kèm gợi ý khôi phục.
- Ghi an toàn: sao lưu ``.bak`` → ghi file tạm → ``os.replace`` (nguyên tử).
"""

from __future__ import annotations

import json
import os
import shutil

from hang_so import JSON_ENCODING
from utils.ngoai_le import LoiLuuTru
from utils.nhat_ky import lay_logger


class KhoDuLieuJson:
    """Bọc một file JSON chứa danh sách bản ghi."""

    so_lan_ghi = 0  # tăng sau mỗi lần ghi (mọi kho): giao diện biết dữ liệu đã đổi để làm mới tab

    def __init__(self, duong_dan_tep: str, name: str = "") -> None:
        self._tep_duong_dan = os.path.abspath(duong_dan_tep)
        self._ten = name or os.path.basename(duong_dan_tep)
        self._nhat_ky = lay_logger("storage")

    # ------------------------------------------------------------------
    @property
    def duong_dan_tep(self) -> str:
        return self._tep_duong_dan

    @property
    def name(self) -> str:
        return self._ten

    @property
    def duong_dan_sao_luu(self) -> str:
        return self._tep_duong_dan + ".bak"

    def exists(self) -> bool:
        return os.path.exists(self._tep_duong_dan)

    # ------------------------------------------------------------------
    def load(self) -> list:
        """Đọc và trả về danh sách bản ghi."""
        if not os.path.exists(self._tep_duong_dan):
            self._ensure_cha_dir()
            self._ghi_raw([])
            self._nhat_ky.info("Đã tạo mới file dữ liệu %s", self._ten)
            return []

        try:
            with open(self._tep_duong_dan, "r", encoding=JSON_ENCODING) as handle:
                noi_dung = handle.read()
        except FileNotFoundError:
            return []
        except PermissionError as exc:
            raise LoiLuuTru(
                f"Không có quyền đọc file dữ liệu “{self._ten}”.\n"
                "Vui lòng đóng ứng dụng đang mở file này hoặc chạy bằng quyền phù hợp."
            ) from exc
        except OSError as exc:
            raise LoiLuuTru(
                f"Không đọc được file dữ liệu “{self._ten}”: {exc}"
            ) from exc

        noi_dung = noi_dung.strip()
        if not noi_dung:
            return []

        try:
            du_lieu = json.loads(noi_dung)
        except json.JSONDecodeError as exc:
            raise LoiLuuTru(
                f"File “{self._ten}” bị sai định dạng JSON "
                f"(dòng {exc.lineno}, cột {exc.colno}).\n"
                f"Bản sao lưu gần nhất: {self.duong_dan_sao_luu}\n"
                "Hãy dùng chức năng Khôi phục dữ liệu hoặc phục hồi từ file .bak."
            ) from exc

        if not isinstance(du_lieu, list):
            raise LoiLuuTru(
                f"File “{self._ten}” phải chứa một danh sách JSON (bắt đầu bằng “[]”)."
            )
        return du_lieu

    def luu(self, du_lieu: list) -> None:
        """Ghi danh sách bản ghi xuống file một cách an toàn."""
        if not isinstance(du_lieu, list):
            raise LoiLuuTru(f"Dữ liệu ghi vào “{self._ten}” phải là một danh sách.")

        self._ensure_cha_dir()
        KhoDuLieuJson.so_lan_ghi += 1

        if os.path.exists(self._tep_duong_dan):
            try:
                shutil.copy2(self._tep_duong_dan, self.duong_dan_sao_luu)
            except OSError as exc:  # không chặn việc ghi nếu chỉ lỗi sao lưu
                self._nhat_ky.warning("Không tạo được file .bak cho %s: %s", self._ten, exc)

        tmp_duong_dan = self._tep_duong_dan + ".tmp"
        try:
            with open(tmp_duong_dan, "w", encoding=JSON_ENCODING, newline="\n") as handle:
                json.dump(du_lieu, handle, ensure_ascii=False, indent=2)
            os.replace(tmp_duong_dan, self._tep_duong_dan)
        except PermissionError as exc:
            self._safe_xoa(tmp_duong_dan)
            raise LoiLuuTru(
                f"Không có quyền ghi file “{self._ten}”.\n"
                "Dữ liệu cũ vẫn được giữ nguyên. Vui lòng kiểm tra quyền thư mục."
            ) from exc
        except OSError as exc:
            self._safe_xoa(tmp_duong_dan)
            raise LoiLuuTru(
                f"Lỗi khi ghi file “{self._ten}”: {exc}\nDữ liệu cũ vẫn được giữ nguyên."
            ) from exc

        self._nhat_ky.info("Đã lưu %d bản ghi vào %s", len(du_lieu), self._ten)

    # ------------------------------------------------------------------
    def ma_tiep_theo(self, tien_to: str, width: int = 3) -> str:
        """Sinh mã kế tiếp dạng ``POS001`` dựa trên dữ liệu đã có."""
        tien_to = (tien_to or "").strip().upper()
        toi_da_so = 0
        for ban_ghi in self.load():
            if not isinstance(ban_ghi, dict):
                continue
            raw = str(ban_ghi.get("id") or ban_ghi.get("username") or "").strip().upper()
            if not raw.startswith(tien_to):
                continue
            suffix = raw[len(tien_to):]
            if suffix.isdigit():
                toi_da_so = max(toi_da_so, int(suffix))
        return f"{tien_to}{toi_da_so + 1:0{width}d}"

    # ------------------------------------------------------------------
    def _ensure_cha_dir(self) -> None:
        parent = os.path.dirname(self._tep_duong_dan)
        if parent:
            os.makedirs(parent, exist_ok=True)

    def _ghi_raw(self, du_lieu: list) -> None:
        try:
            with open(self._tep_duong_dan, "w", encoding=JSON_ENCODING, newline="\n") as handle:
                json.dump(du_lieu, handle, ensure_ascii=False, indent=2)
        except PermissionError as exc:
            raise LoiLuuTru(
                f"Không có quyền tạo file dữ liệu “{self._ten}”. "
                "Vui lòng kiểm tra quyền thư mục dữ liệu."
            ) from exc

    @staticmethod
    def _safe_xoa(path: str) -> None:
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            pass
