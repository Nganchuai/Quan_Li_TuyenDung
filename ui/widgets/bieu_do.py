"""``FunnelCanvas`` và ``SourceBarCanvas`` – biểu đồ vẽ bằng ``tk.Canvas``."""

from __future__ import annotations

import tkinter as tk

import cau_hinh


def _blend(mau_a: str, mau_b: str, ratio: float) -> str:
    """Trộn hai màu hex theo tỉ lệ 0..1."""
    ratio = max(0.0, min(1.0, ratio))
    a = tuple(int(mau_a[index: index + 2], 16) for index in (1, 3, 5))
    b = tuple(int(mau_b[index: index + 2], 16) for index in (1, 3, 5))
    mixed = tuple(round(a[i] + (b[i] - a[i]) * ratio) for i in range(3))
    return "#%02X%02X%02X" % mixed


class BieuDoPhieu(tk.Canvas):
    """Biểu đồ funnel (phễu) tuyển dụng – tự vẽ lại khi co giãn cửa sổ."""

    def __init__(self, master, **kwargs) -> None:
        kwargs.setdefault("bg", "white")
        kwargs.setdefault("highlightthickness", 1)
        kwargs.setdefault("highlightbackground", "#D5DBDB")
        super().__init__(master, **kwargs)
        self._du_lieu: list[dict] = []
        self._tiers: list[tuple[float, float, dict]] = []
        self.bind("<Configure>", lambda _su_kien: self.ve_lai())
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", lambda _su_kien: self.delete("tooltip"))

    # ------------------------------------------------------------------
    def dat_du_lieu(self, phieu: list[dict]) -> None:
        self._du_lieu = list(phieu or [])
        self.ve_lai()

    @property
    def du_lieu(self) -> list[dict]:
        return list(self._du_lieu)

    # ------------------------------------------------------------------
    def ve_lai(self) -> None:
        self.delete("all")
        self._tiers = []
        width = self.winfo_width()
        height = self.winfo_height()
        if width <= 1 or height <= 1:
            width, height = 560, 340

        if not self._du_lieu or max((row.get("count", 0) for row in self._du_lieu), default=0) <= 0:
            self.create_text(
                width / 2, height / 2,
                text="Chưa có dữ liệu thống kê",
                fill=cau_hinh.MAU_NHAT,
                font=(cau_hinh.HO_CHU, 12),
            )
            return

        cac_so_luong = [max(0, int(row.get("count", 0))) for row in self._du_lieu]
        toi_da_dem = max(cac_so_luong[0], max(cac_so_luong), 1)
        toi_da_width = max(160.0, width * 0.48)  # chừa chỗ cho nhãn bên phải
        tren = 18.0
        gap = 7.0
        tiers = len(self._du_lieu)
        tier_height = max(16.0, (height - 2 * tren - gap * (tiers - 1)) / tiers)
        canh_giua_x = width * 0.42  # lệch trái để nhãn bên phải không bị cắt
        nhan_x = canh_giua_x + toi_da_width / 2 + 12

        for index, row in enumerate(self._du_lieu):
            count = cac_so_luong[index]
            ratio_tren = count / toi_da_dem
            next_dem = cac_so_luong[index + 1] if index + 1 < tiers else None
            ratio_bottom = (
                next_dem / toi_da_dem if next_dem is not None else ratio_tren * 0.78
            )
            width_tren = max(3.0, toi_da_width * ratio_tren)
            width_bottom = max(2.0, toi_da_width * ratio_bottom)
            y_tren = tren + index * (tier_height + gap)
            y_bottom = y_tren + tier_height

            tien_trinh = index / max(1, tiers - 1)
            color = _blend("#1F4E79", "#7FB3D5", tien_trinh)
            self.create_polygon(
                canh_giua_x - width_tren / 2, y_tren,
                canh_giua_x + width_tren / 2, y_tren,
                canh_giua_x + width_bottom / 2, y_bottom,
                canh_giua_x - width_bottom / 2, y_bottom,
                fill=color, outline="white", width=1,
            )

            if width_tren >= 175:
                van_ban_mau = "white" if tien_trinh < 0.62 else "#1B2631"
                # Gộp tên giai đoạn và số lượng trên một dòng để chữ không chồng nhau.
                self.create_text(
                    canh_giua_x, (y_tren + y_bottom) / 2,
                    text=f"{row['stage']} ({count})", fill=van_ban_mau,
                    font=(cau_hinh.HO_CHU, 9, "bold"),
                )
            elif width_tren >= 46:
                self.create_text(
                    canh_giua_x, (y_tren + y_bottom) / 2,
                    text=str(count), fill="white",
                    font=(cau_hinh.HO_CHU, 9, "bold"),
                )

            self.create_text(
                nhan_x, (y_tren + y_bottom) / 2,
                text=f"{row['stage']}: {count}  ({row.get('conversion', 0):.0f}%)",
                anchor="w", fill="#566573",
                font=(cau_hinh.HO_CHU, 8),
            )
            self._tiers.append((y_tren, y_bottom, row))

    # ------------------------------------------------------------------
    def _on_motion(self, su_kien) -> None:
        self.delete("tooltip")
        for y_tren, y_bottom, row in self._tiers:
            if y_tren <= su_kien.y <= y_bottom:
                text = (
                    f"{row['stage']}: {row['count']} hồ sơ\n"
                    f"Tỷ lệ trên tổng: {row.get('rate', 0):.1f}%\n"
                    f"Chuyển đổi từ vòng trước: {row.get('conversion', 0):.1f}%"
                )
                x = min(su_kien.x + 14, max(10, self.winfo_width() - 210))
                y = max(10, su_kien.y - 54)
                muc = self.create_text(
                    x, y, text=text, anchor="nw", fill="#1B2631",
                    font=(cau_hinh.HO_CHU, 8), tags="tooltip",
                )
                bbox = self.bbox(muc)
                if bbox:
                    rect = self.create_rectangle(
                        bbox[0] - 6, bbox[1] - 4, bbox[2] + 6, bbox[3] + 4,
                        fill="#FEF9E7", outline="#B7950B", tags="tooltip",
                    )
                    self.tag_lower(rect, muc)
                break


class BieuDoNguon(tk.Canvas):
    """Biểu đồ cột ngang: số hồ sơ và số tuyển được theo nguồn ứng viên."""

    def __init__(self, master, **kwargs) -> None:
        kwargs.setdefault("bg", "white")
        kwargs.setdefault("highlightthickness", 1)
        kwargs.setdefault("highlightbackground", "#D5DBDB")
        super().__init__(master, **kwargs)
        self._cac_dong: list[dict] = []
        self.bind("<Configure>", lambda _su_kien: self.ve_lai())

    def dat_du_lieu(self, cac_dong: list[dict]) -> None:
        self._cac_dong = [row for row in (cac_dong or []) if row.get("applied")]
        self.ve_lai()

    def ve_lai(self) -> None:
        self.delete("all")
        width = self.winfo_width()
        height = self.winfo_height()
        if width <= 1 or height <= 1:
            width, height = 560, 200

        if not self._cac_dong:
            self.create_text(
                width / 2, height / 2, text="Chưa có dữ liệu nguồn ứng viên",
                fill=cau_hinh.MAU_NHAT, font=(cau_hinh.HO_CHU, 11),
            )
            return

        # Vẽ cột đứng: chiều ngang rộng nên đủ chỗ cho tên nguồn, khung thấp vẫn không chồng chữ.
        cac_dong = self._cac_dong[:8]
        padding = 12
        legend_w = 150  # cột chú thích bên phải
        toi_da_da_ung_tuyen = max(row["applied"] for row in cac_dong) or 1
        o_rong = (width - 2 * padding - legend_w) / len(cac_dong)
        cot_rong = max(14.0, min(60.0, o_rong * 0.45))
        day = height - padding - 16          # chừa dòng tên nguồn ở dưới
        cao_toi_da = max(20.0, day - padding - 16)  # chừa dòng số liệu ở trên

        for index, row in enumerate(cac_dong):
            x_giua = padding + o_rong * (index + 0.5)
            cao = max(2.0, cao_toi_da * row["applied"] / toi_da_da_ung_tuyen)
            self.create_rectangle(
                x_giua - cot_rong / 2, day - cao, x_giua + cot_rong / 2, day,
                fill="#AED6F1", outline="",
            )
            if row["hired"]:
                cao_tuyen = cao * row["hired"] / row["applied"]
                self.create_rectangle(
                    x_giua - cot_rong / 2, day - cao_tuyen, x_giua + cot_rong / 2, day,
                    fill=cau_hinh.MAU_THANH_CONG, outline="",
                )
            self.create_text(
                x_giua, day - cao - 8,
                text=f"{row['applied']} HS · {row['hired']} tuyển ({row['rate']:.0f}%)",
                fill="#566573", font=(cau_hinh.HO_CHU, 8),
            )
            self.create_text(
                x_giua, day + 9, text=row["source"],
                fill="#1B2631", font=(cau_hinh.HO_CHU, 8),
            )

        legend_x = width - legend_w + 10
        self.create_rectangle(legend_x, padding + 2, legend_x + 10, padding + 12,
                              fill="#AED6F1", outline="")
        self.create_text(legend_x + 16, padding + 7, text="Số hồ sơ", anchor="w",
                         fill="#566573", font=(cau_hinh.HO_CHU, 8))
        self.create_rectangle(legend_x, padding + 22, legend_x + 10, padding + 32,
                              fill=cau_hinh.MAU_THANH_CONG, outline="")
        self.create_text(legend_x + 16, padding + 27, text="Đã tuyển", anchor="w",
                         fill="#566573", font=(cau_hinh.HO_CHU, 8))
