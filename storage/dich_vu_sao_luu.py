"""``BackupService`` – sao lưu và khôi phục thư mục ``data/``."""

from __future__ import annotations

import os
import zipfile
from datetime import datetime

import cau_hinh
from utils.ngoai_le import LoiLuuTru
from utils.nhat_ky import lay_logger, ghi_nhat_ky


class DichVuSaoLuu:
    """Sao lưu toàn bộ file JSON trong ``data/`` thành một file .zip có dấu thời gian."""

    def __init__(self, thu_muc_du_lieu: str | None = None, thu_muc_sao_luu: str | None = None) -> None:
        self._du_lieu_dir = os.path.abspath(thu_muc_du_lieu or cau_hinh.THU_MUC_DU_LIEU)
        self._sao_luu_dir = os.path.abspath(thu_muc_sao_luu or cau_hinh.THU_MUC_SAO_LUU)
        self._nhat_ky = lay_logger("backup")

    @property
    def thu_muc_sao_luu(self) -> str:
        return self._sao_luu_dir

    # ------------------------------------------------------------------
    def tao_ban_sao_luu(self, label: str = "") -> str:
        """Tạo bản sao lưu mới; trả về đường dẫn file .zip."""
        os.makedirs(self._sao_luu_dir, exist_ok=True)
        os.makedirs(self._du_lieu_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        suffix = f"_{label}" if label else ""
        muc_tieu = os.path.join(self._sao_luu_dir, f"backup_{timestamp}{suffix}.zip")
        bo_dem = 1
        while os.path.exists(muc_tieu):
            muc_tieu = os.path.join(
                self._sao_luu_dir, f"backup_{timestamp}{suffix}_{bo_dem}.zip"
            )
            bo_dem += 1

        cac_tep = sorted(
            name for name in os.listdir(self._du_lieu_dir) if name.endswith(".json")
        )
        if not cac_tep:
            raise LoiLuuTru("Chưa có file dữ liệu nào để sao lưu.")

        try:
            with zipfile.ZipFile(muc_tieu, "w", compression=zipfile.ZIP_DEFLATED) as luu_tru:
                for name in cac_tep:
                    luu_tru.write(os.path.join(self._du_lieu_dir, name), arcname=f"data/{name}")
                thu_muc_cv = os.path.join(self._du_lieu_dir, "cv")  # kèm các tệp CV đã lưu
                if os.path.isdir(thu_muc_cv):
                    for name in sorted(os.listdir(thu_muc_cv)):
                        if os.path.isfile(os.path.join(thu_muc_cv, name)):
                            luu_tru.write(os.path.join(thu_muc_cv, name), arcname=f"data/cv/{name}")
        except OSError as exc:
            raise LoiLuuTru(f"Không tạo được bản sao lưu: {exc}") from exc

        ghi_nhat_ky("system", "BACKUP", f"{os.path.basename(muc_tieu)} ({len(cac_tep)} file)")
        self._nhat_ky.info("Sao lưu %d file vào %s", len(cac_tep), muc_tieu)
        return muc_tieu

    # ------------------------------------------------------------------
    def danh_sach_cac_ban_sao_luu(self) -> list[dict]:
        """Danh sách bản sao lưu, mới nhất trước."""
        if not os.path.isdir(self._sao_luu_dir):
            return []
        items = []
        for name in os.listdir(self._sao_luu_dir):
            if not (name.lower().startswith("backup_") and name.lower().endswith(".zip")):
                continue
            path = os.path.join(self._sao_luu_dir, name)
            try:
                thong_ke_ngan = os.stat(path)
            except OSError:
                continue
            items.append(
                {
                    "name": name,
                    "path": path,
                    "size_kb": round(thong_ke_ngan.st_size / 1024, 1),
                    "created_at": datetime.fromtimestamp(thong_ke_ngan.st_mtime).strftime(
                        "%d/%m/%Y %H:%M:%S"
                    ),
                    "mtime": thong_ke_ngan.st_mtime,
                }
            )
        items.sort(key=lambda muc: muc["mtime"], reverse=True)
        return items

    def ban_sao_luu_moi_nhat(self) -> str | None:
        cac_ban_sao_luu = self.danh_sach_cac_ban_sao_luu()
        return cac_ban_sao_luu[0]["path"] if cac_ban_sao_luu else None

    # ------------------------------------------------------------------
    def khoi_phuc(self, duong_dan_sao_luu: str) -> int:
        """Khôi phục dữ liệu từ file .zip. Trả về số file đã phục hồi."""
        if not os.path.exists(duong_dan_sao_luu):
            raise LoiLuuTru("File sao lưu không tồn tại. Vui lòng chọn lại.")

        try:
            luu_tru = zipfile.ZipFile(duong_dan_sao_luu, "r")
        except (zipfile.BadZipFile, OSError) as exc:
            raise LoiLuuTru(f"File sao lưu bị hỏng hoặc không đọc được: {exc}") from exc

        with luu_tru:
            members = [
                info
                for info in luu_tru.infolist()
                if not info.is_dir() and info.filename.replace("\\", "/").startswith("data/")
            ]
            if not members:
                raise LoiLuuTru("File sao lưu không chứa dữ liệu hợp lệ (thiếu thư mục data/).")

            # Sao lưu trạng thái hiện tại trước khi ghi đè để có thể hoàn tác.
            try:
                self.tao_ban_sao_luu(label="before_restore")
            except LoiLuuTru:
                self._nhat_ky.warning("Không tạo được bản sao lưu tạm trước khi khôi phục.")

            os.makedirs(self._du_lieu_dir, exist_ok=True)
            restored = 0
            try:
                for info in members:
                    name = os.path.basename(info.filename)  # basename: chặn đường dẫn "../" trong zip
                    if info.filename.replace("\\", "/").startswith("data/cv/") and name:
                        os.makedirs(os.path.join(self._du_lieu_dir, "cv"), exist_ok=True)
                        muc_tieu = os.path.join(self._du_lieu_dir, "cv", name)
                    elif name.endswith(".json"):
                        muc_tieu = os.path.join(self._du_lieu_dir, name)
                    else:
                        continue
                    with luu_tru.open(info) as nguon, open(muc_tieu, "wb") as dich_den:
                        dich_den.write(nguon.read())
                    restored += 1
            except (OSError, zipfile.BadZipFile) as exc:
                raise LoiLuuTru(f"Lỗi khi khôi phục dữ liệu: {exc}") from exc

        ghi_nhat_ky("system", "RESTORE", f"{os.path.basename(duong_dan_sao_luu)} ({restored} file)")
        self._nhat_ky.info("Khôi phục %d file từ %s", restored, duong_dan_sao_luu)
        return restored
