"""Hộp thoại lấy việc làm từ API/Crawl và nhập thành vị trí (F12)."""

from __future__ import annotations

import queue
import threading
import tkinter as tk
import webbrowser
from tkinter import ttk

import cau_hinh
from ui.dung_chung import canh_giua_cua_so, xac_nhan, hien_loi, showinfo, showwarning
from ui.widgets.o_nhap_co_nhan import tao_van_ban_cuon, dat_van_ban
from ui.widgets.bang import BangDuLieu
from utils.ngoai_le import LoiTuyenDung
from utils.kiem_tra_du_lieu import chuan_hoa_van_ban


class HopThoaiNhapCongViec(tk.Toplevel):
    """Xem trước dữ liệu việc làm lấy từ API (hoặc offline) rồi nhập thành vị trí."""

    CAC_COT = [
        ("title", "Tên công việc", 230),
        ("company", "Công ty", 140),
        ("location", "Địa điểm", 120),
        ("category", "Nhóm ngành", 130),
        ("salary", "Lương", 120),
    ]

    def __init__(self, master, ngu_can) -> None:
        super().__init__(master)
        self.ngu_can = ngu_can
        self.da_nhap_dem = 0
        self.cac_cong_viec: list[dict] = []
        self._queue: queue.Queue = queue.Queue()
        self._loading = False
        self._alive = True

        self.title("Lấy việc làm từ API / Crawl dữ liệu")
        self.configure(bg=cau_hinh.MAU_NEN)
        self.geometry("1010x650")
        self.minsize(900, 560)
        self.protocol("WM_DELETE_WINDOW", self._close)

        self._build()
        canh_giua_cua_so(self, 1010, 650)
        self.transient(master)
        self.grab_set()
        self.bind("<Escape>", lambda _su_kien: self._close())
        self.after(150, self._tai_da_luu_dem)

    # ------------------------------------------------------------------
    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)
        self.rowconfigure(4, weight=1)

        tieu_de_cot = ttk.Frame(self, style="Header.TFrame", padding=(14, 10))
        tieu_de_cot.grid(row=0, column=0, sticky="ew")
        tieu_de_cot.columnconfigure(0, weight=1)
        ttk.Label(tieu_de_cot, text="Lấy việc làm từ API / Crawl", style="HeaderTitle.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            tieu_de_cot,
            text="Nguồn: Remotive (không từ khóa) · Jobicy (có từ khóa)",
            style="Header.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        thanh_cong_cu = ttk.Frame(self, padding=(10, 8, 10, 4))
        thanh_cong_cu.grid(row=1, column=0, sticky="ew")
        thanh_cong_cu.columnconfigure(5, weight=1)

        ttk.Label(thanh_cong_cu, text="Từ khóa:").grid(row=0, column=0, padx=(0, 4))
        self.bien_tim_kiem = tk.StringVar()
        tim_kiem_o_nhap = ttk.Entry(thanh_cong_cu, textvariable=self.bien_tim_kiem, width=24)
        tim_kiem_o_nhap.grid(row=0, column=1, padx=(0, 10))
        tim_kiem_o_nhap.bind("<Return>", lambda _su_kien: self._fetch_api())

        ttk.Label(thanh_cong_cu, text="Số tin:").grid(row=0, column=2, padx=(0, 4))
        self.limit_bien = tk.StringVar(value=str(cau_hinh.GIOI_HAN_NHAP))
        ttk.Spinbox(
            thanh_cong_cu, from_=1, to=50, textvariable=self.limit_bien, width=5,
        ).grid(row=0, column=3, padx=(0, 12))

        self.api_nut = ttk.Button(
            thanh_cong_cu, text="Lấy từ API", style="Accent.TButton", command=self._fetch_api
        )
        self.api_nut.grid(row=0, column=4, padx=2)
        self.offline_nut = ttk.Button(
            thanh_cong_cu, text="Dùng dữ liệu offline", command=self._tai_offline
        )
        self.offline_nut.grid(row=0, column=5, sticky="w", padx=2)

        ttk.Button(thanh_cong_cu, text="Đóng", command=self._close).grid(
            row=0, column=6, sticky="e", padx=(8, 0)
        )

        khung_bang = ttk.Frame(self, padding=(10, 0))
        khung_bang.grid(row=2, column=0, sticky="nsew")
        khung_bang.columnconfigure(0, weight=1)
        khung_bang.rowconfigure(1, weight=1)

        self.nhan_trang_thai = ttk.Label(khung_bang, text="", style="Hint.TLabel")
        self.nhan_trang_thai.grid(row=0, column=0, sticky="w", pady=(0, 4))

        self.bang = BangDuLieu(khung_bang, self.CAC_COT, height=9, selectmode="extended")
        self.bang.grid(row=1, column=0, sticky="nsew")
        self.bang.gan_chon(lambda _su_kien: self._on_chon())
        self.bang.gan_click_doi(lambda _su_kien: self._mo_nguon())

        chi_tiet_box = ttk.LabelFrame(self, text="Chi tiết tin tuyển dụng", padding=8)
        chi_tiet_box.grid(row=4, column=0, sticky="nsew", padx=10, pady=(8, 0))
        chi_tiet_box.columnconfigure(0, weight=1)
        chi_tiet_box.rowconfigure(0, weight=1)
        khung, self.chi_tiet_van_ban = tao_van_ban_cuon(
            chi_tiet_box, height=6, width=100, chi_doc=True
        )
        khung.grid(row=0, column=0, sticky="nsew")

        chan_trang = ttk.Frame(self, padding=(10, 8, 10, 10))
        chan_trang.grid(row=5, column=0, sticky="ew")
        chan_trang.columnconfigure(1, weight=1)

        self.chon_all_bien = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            chan_trang, text="Chọn tất cả", variable=self.chon_all_bien,
            command=self._chuyen_doi_chon_all,
        ).grid(row=0, column=0, sticky="w")

        self.dem_nhan = ttk.Label(chan_trang, text="Chưa có dữ liệu", style="Hint.TLabel")
        self.dem_nhan.grid(row=0, column=1, sticky="w", padx=12)

        self.nhap_nut = ttk.Button(
            chan_trang, text="Nhập thành vị trí", style="Accent.TButton",
            command=self._nhap_da_chon, state="disabled",
        )
        self.nhap_nut.grid(row=0, column=2, padx=(0, 6))
        ttk.Button(chan_trang, text="Hủy", command=self._close).grid(row=0, column=3)

        ttk.Label(
            self,
            text="Mẹo: chọn một hoặc nhiều dòng (Ctrl/Shift) rồi bấm “Nhập thành vị trí”. "
                 "Nhấp đúp để mở tin gốc trên trình duyệt.",
            style="Hint.TLabel",
        ).grid(row=6, column=0, sticky="w", padx=12, pady=(0, 8))

    # ------------------------------------------------------------------
    # Nạp dữ liệu
    # ------------------------------------------------------------------
    def _tai_da_luu_dem(self) -> None:
        """Hiển thị dữ liệu đã lưu trước đó (nếu có) để người dùng xem ngay."""
        try:
            da_luu_dem = self.ngu_can.importer.tai_da_luu_dem()
        except LoiTuyenDung:
            da_luu_dem = []
        if da_luu_dem:
            self._hien_thi_cac_cong_viec(da_luu_dem[: cau_hinh.GIOI_HAN_NHAP], "dữ liệu đã lưu")
        else:
            self.nhan_trang_thai.configure(
                text="Chưa có dữ liệu. Bấm “Lấy từ API” hoặc “Dùng dữ liệu offline”."
            )

    def _doc_limit(self) -> int:
        try:
            limit = int(self.limit_bien.get())
        except (TypeError, ValueError):
            limit = cau_hinh.GIOI_HAN_NHAP
        return max(1, min(50, limit))

    def _dat_loading(self, loading: bool, thong_bao: str = "") -> None:
        self._loading = loading
        state = "disabled" if loading else "normal"
        self.api_nut.configure(state=state)
        self.offline_nut.configure(state=state)
        self.nhap_nut.configure(
            state="normal" if (not loading and self.cac_cong_viec) else "disabled"
        )
        if thong_bao:
            self.nhan_trang_thai.configure(text=thong_bao)

    def _fetch_api(self) -> None:
        if self._loading:
            return
        limit = self._doc_limit()
        search = self.bien_tim_kiem.get().strip()
        self._dat_loading(True, "Đang gọi API, vui lòng chờ…")
        worker = threading.Thread(
            target=self._fetch_worker, args=(limit, search), daemon=True
        )
        worker.start()
        self.after(120, self._poll_queue)

    def _fetch_worker(self, limit: int, search: str) -> None:
        """Chạy ở luồng nền; chỉ đẩy kết quả vào queue, không chạm vào Tkinter."""
        try:
            cac_cong_viec, nguon = self.ngu_can.importer.lay_du_lieu(limit=limit, search=search)
        except LoiTuyenDung as exc:
            self._queue.put(("error", exc))
        except Exception as exc:  # noqa: BLE001 - luôn báo lại cho giao diện
            self._queue.put(("error", LoiTuyenDung(f"Lỗi không xác định: {exc}")))
        else:
            self._queue.put(("ok", cac_cong_viec, nguon))

    def _poll_queue(self) -> None:
        if not self._alive or not self.winfo_exists():
            return
        try:
            thong_bao = self._queue.get_nowait()
        except queue.Empty:
            if self._loading:
                self.after(120, self._poll_queue)
            return

        self._dat_loading(False)
        if thong_bao[0] == "ok":
            cac_cong_viec, nguon = thong_bao[1], thong_bao[2]
            self._hien_thi_cac_cong_viec(cac_cong_viec, nguon)
            if not cac_cong_viec:
                showwarning(
                    self,
                    "Không tìm thấy tin tuyển dụng phù hợp với từ khóa.",
                    "Không có kết quả",
                )
            return

        error = thong_bao[1]
        self.nhan_trang_thai.configure(
            text="Không lấy được dữ liệu từ API. Bạn có thể dùng dữ liệu offline."
        )
        hien_loi(self, error, "Không lấy được dữ liệu")
        if xac_nhan(
            self,
            "Không kết nối được nguồn dữ liệu.\nDùng dữ liệu offline có sẵn trong ứng dụng?",
            "Dùng dữ liệu offline",
        ):
            self._tai_offline()

    def _tai_offline(self) -> None:
        if self._loading:
            return
        try:
            cac_cong_viec, nguon = self.ngu_can.importer.lay_du_lieu(
                limit=self._doc_limit(),
                use_offline=True,
                search=self.bien_tim_kiem.get().strip(),
            )
        except LoiTuyenDung as exc:
            hien_loi(self, exc, "Không đọc được dữ liệu offline")
            return
        self._hien_thi_cac_cong_viec(cac_cong_viec, nguon)

    # ------------------------------------------------------------------
    def _hien_thi_cac_cong_viec(self, cac_cong_viec: list[dict], nguon: str) -> None:
        self.cac_cong_viec = list(cac_cong_viec)
        self.bang.clear()
        self.chon_all_bien.set(False)
        for index, cong_viec in enumerate(self.cac_cong_viec):
            self.bang.insert(
                (
                    cong_viec.get("title", ""),
                    cong_viec.get("company", ""),
                    cong_viec.get("location", "") or "—",
                    cong_viec.get("category", "") or "—",
                    cong_viec.get("salary", "") or "Thỏa thuận",
                ),
                iid=str(index),
                tags=("even" if index % 2 == 0 else "odd",),
            )

        tong = len(self.cac_cong_viec)
        self.nhan_trang_thai.configure(
            text=f"Nguồn: {nguon} · {tong} tin tuyển dụng" if tong
            else f"Nguồn: {nguon} · không có tin nào"
        )
        self.nhap_nut.configure(state="normal" if tong else "disabled")
        self._cap_nhat_dem()
        dat_van_ban(self.chi_tiet_van_ban, "", chi_doc=True)
        if tong:
            dau_tien = self.bang.cay.get_children("")[0]
            self.bang.cay.selection_set(dau_tien)
            self.bang.cay.focus(dau_tien)
            self._on_chon()

    # ------------------------------------------------------------------
    def _da_chon_cac_cong_viec(self) -> list[dict]:
        da_chon = self.bang.cac_id_da_chon()
        if not da_chon:
            return list(self.cac_cong_viec)
        return [self.cac_cong_viec[int(iid)] for iid in da_chon if iid.isdigit()]

    def _on_chon(self) -> None:
        self._cap_nhat_dem()
        cong_viec = self._hien_tai_cong_viec()
        if cong_viec is None:
            dat_van_ban(self.chi_tiet_van_ban, "", chi_doc=True)
            return
        tags = ", ".join(str(nhan_the) for nhan_the in cong_viec.get("tags") or []) or "—"
        cac_dong_van_ban = [
            f"{cong_viec.get('title', '')}",
            f"Công ty: {cong_viec.get('company', '')}",
            f"Địa điểm: {cong_viec.get('location', '') or '—'}",
            f"Nhóm ngành: {cong_viec.get('category', '') or '—'}",
            f"Lương: {cong_viec.get('salary', '') or 'Thỏa thuận'}",
            f"Kỹ năng: {tags}",
            "",
            str(cong_viec.get("description", "") or "(Không có mô tả)"),
        ]
        if cong_viec.get("url"):
            cac_dong_van_ban.extend(["", f"Tin gốc: {cong_viec['url']}"])
        dat_van_ban(self.chi_tiet_van_ban, "\n".join(cac_dong_van_ban), chi_doc=True)

    def _hien_tai_cong_viec(self) -> dict | None:
        da_chon = self.bang.cac_id_da_chon()
        if not da_chon or not da_chon[-1].isdigit():
            return None
        index = int(da_chon[-1])
        if 0 <= index < len(self.cac_cong_viec):
            return self.cac_cong_viec[index]
        return None

    def _cap_nhat_dem(self) -> None:
        da_chon = len(self.bang.cac_id_da_chon())
        if not self.cac_cong_viec:
            self.dem_nhan.configure(text="Chưa có dữ liệu")
        elif da_chon:
            self.dem_nhan.configure(text=f"Đã chọn {da_chon}/{len(self.cac_cong_viec)} tin")
        else:
            self.dem_nhan.configure(
                text=f"{len(self.cac_cong_viec)} tin · chưa chọn dòng nào (sẽ nhập tất cả)"
            )

    def _chuyen_doi_chon_all(self) -> None:
        if self.chon_all_bien.get():
            self.bang.cay.selection_set(self.bang.cay.get_children(""))
        else:
            self.bang.cay.selection_remove(self.bang.cay.selection())
        self._cap_nhat_dem()

    def _mo_nguon(self) -> None:
        cong_viec = self._hien_tai_cong_viec()
        if cong_viec and cong_viec.get("url"):
            webbrowser.open(str(cong_viec["url"]))

    # ------------------------------------------------------------------
    def _nhap_da_chon(self) -> None:
        cac_cong_viec = self._da_chon_cac_cong_viec()
        if not cac_cong_viec:
            showwarning(self, "Chưa có tin tuyển dụng nào để nhập.", "Chưa có dữ liệu")
            return
        if not xac_nhan(
            self,
            f"Nhập {len(cac_cong_viec)} tin đã chọn thành vị trí tuyển dụng?\n"
            "Các tin trùng tên với vị trí đang tuyển sẽ được bỏ qua.",
            "Nhập thành vị trí",
        ):
            return

        existing = {
            chuan_hoa_van_ban(vi_tri.title) for vi_tri in self.ngu_can.cac_vi_tri.items
        }
        added = 0
        skipped = 0
        dau_tien_loi = ""
        for cong_viec in cac_cong_viec:
            title = str(cong_viec.get("title") or "").strip()
            if not title or chuan_hoa_van_ban(title) in existing:
                skipped += 1
                continue
            try:
                vi_tri = self.ngu_can.importer.to_vi_tri(cong_viec)
                self.ngu_can.cac_vi_tri.add(vi_tri)
            except LoiTuyenDung as exc:
                skipped += 1
                if not dau_tien_loi:
                    dau_tien_loi = str(exc)
                continue
            existing.add(chuan_hoa_van_ban(title))
            added += 1

        self.da_nhap_dem += added
        if not added:
            thong_bao = "Không có vị trí nào được thêm mới."
            if skipped:
                thong_bao += f"\n{skipped} tin bị bỏ qua vì trùng tên hoặc dữ liệu không hợp lệ."
            if dau_tien_loi:
                thong_bao += f"\nChi tiết: {dau_tien_loi}"
            showwarning(self, thong_bao, "Không nhập được vị trí")
            return

        showinfo(
            self,
            f"Đã nhập {added} vị trí mới từ dữ liệu việc làm."
            + (f"\nBỏ qua {skipped} tin trùng tên/không hợp lệ." if skipped else "")
            + "\nHạn nộp mặc định là 30 ngày kể từ hôm nay.",
            "Nhập thành công",
        )
        self._close()

    # ------------------------------------------------------------------
    def _close(self) -> None:
        if self._loading and not xac_nhan(
            self, "Đang tải dữ liệu. Đóng hộp thoại?", "Đang tải dữ liệu"
        ):
            return
        self._alive = False
        self.destroy()
