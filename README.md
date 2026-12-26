---
title: UED Calculate
emoji: 🎓
colorFrom: blue
colorTo: yellow
sdk: docker
app_port: 7860
pinned: false
---

# UED Calculate – Trợ lý học tập thông minh cho sinh viên UED

> **Học tập thông minh. Quản lý chủ động. Tốt nghiệp đúng hạn.**

**UED Calculate** là ứng dụng Progressive Web App (PWA) **mobile-first, local-first**, được phát triển và nâng cấp toàn diện từ mã nguồn [`endenko/CaculateGradeUED`](https://github.com/endenko/CaculateGradeUED) dành cho sinh viên **Trường Đại học Sư phạm – Đại học Đà Nẵng (UED)**.

## Điểm nổi bật

- **Local-first & Không cần tài khoản**: Mọi dữ liệu học tập (bảng điểm, thời khóa biểu, lịch thi, nhắc nhở, kịch bản mô phỏng) lưu trực tiếp trong **IndexedDB** (`ued_calculate_db`, 11 stores) ngay trên thiết bị. SQLite trên server chỉ phục vụ danh mục học phần & CTĐT UED.
- **OCR đa loại có bước kiểm tra & xác nhận trước khi lưu**:
  - Thời khóa biểu (nhận diện thứ, tiết, **tuần học rời rạc**, phòng học).
  - Lịch thi (ngày thi, giờ, phòng, SBD, hình thức thi).
  - Bảng điểm học kỳ / tích lũy (đối chiếu danh mục UED & fuzzy matching).
  - Tóm tắt GPA/CPA (chỉ trích xuất chỉ số tổng kết — **không tự bịa môn học**).
  - Điểm thành phần học phần (chuyên cần, BP, GK, CK).
- **Trình chỉnh sửa ảnh tích hợp**: Cắt vùng chọn, xoay trái/phải 90° & xoay mịn, phóng to, chỉnh độ sáng/tương phản trực tiếp trên trình duyệt trước khi gửi OCR.
- **Thời khóa biểu đúng tuần học**: Lưới lịch Tuần / Ngày / Toàn học kỳ, thanh cột giờ học theo tuần, phát hiện trùng lịch học (có xét tuần học rời rạc), đường giờ hiện tại và xuất `.ics` chuẩn RFC 5545.
- **Lịch thi & Hạn có đếm ngược**: 4 chế độ xem (Danh sách, Đếm ngược, Tuần, Tháng), cảnh báo trùng giờ với thời khóa biểu, nhắc nhiều mốc (7 ngày, 3 ngày, 1 ngày, 3 giờ, 30 phút).
- **Quản lý nhiều học kỳ & Tính GPA / CPA chuẩn quy chế UED**:
  - Tách biệt rõ **GPA học kỳ** vs **CPA tích lũy** (luôn tính theo trọng số tín chỉ, **không** lấy trung bình cộng GPA các kỳ).
  - Chọn nhiều học kỳ tùy ý để tính CPA theo phạm vi.
  - Hỗ trợ đúng quy chế theo khóa: **QĐ 1473** (khóa ≤ 2020), **QĐ 1586** (khóa 2021–2024), **QĐ 1586 + QĐ 1498** (khóa 2025+).
  - Tính toán bằng `Decimal` (backend) & số nguyên tỷ lệ `×10000` (offline client-side).
- **Mô phỏng What-If (4 chế độ)**: Mục tiêu CPA, Thử điểm từng môn (không làm đổi bảng điểm gốc), Học cải thiện, Dự đoán tốt nghiệp (có xét quy tắc hạ bậc khi học lại > 5%).
- **Tiến độ CTĐT & Danh mục học phần**: Kết nối 68 chương trình đào tạo UED (`data/ke_hoach_dao_tao.json`) & tìm kiếm không dấu toàn bộ học phần.
- **PWA Offline-first**: Cài ra màn hình chính điện thoại, Service Worker v3 lưu sẵn app shell & biểu ngữ nhắc nhở không trùng lặp.
- **Sao lưu & Khôi phục**: Xuất/nhập JSON đầy đủ, xuất Excel (`.xlsx`), xuất lịch `.ics`, khôi phục bản chụp tạm, xóa toàn bộ dữ liệu.
- **Tiện ích UED bổ sung**: Tính Điểm rèn luyện (Thông tư 16/2015) & tin tức công khai `ued.udn.vn`.

## Chạy nhanh trên máy local

```bash
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate # macOS / Linux

pip install -r requirements.txt
python seed_db.py

set OCR_LIGHT=1             # Windows CMD (PowerShell: $env:OCR_LIGHT="1")
python app.py
```

Mở trình duyệt tại `http://127.0.0.1:5000`.

## Kiểm thử tự động

```bash
# Backend & OCR tests
$env:OCR_LIGHT="1"
.venv\Scripts\python.exe -m pytest -q --ignore=tests/test_queue_gunicorn.py -k "not test_consumer_survives_fork"
```

## Cấu trúc dự án

- `app.py` — Flask server, OCR queue, legacy routes (`/legacy` giữ giao diện cũ).
- `api_v2.py` — Blueprint API v2 (`/api/academic/*`, `/api/timetable/*`, `/api/examinations/*`, `/api/reminders/*`, `/api/calendar/ics`).
- `ocr_summary.py` — Parser OCR tóm tắt GPA/CPA & điểm thành phần.
- `schedule_ocr.py` — Parser OCR thời khóa biểu (tuần rời rạc & định dạng mobile) và lịch thi.
- `regulations.py`, `solver.py`, `advising.py`, `roadmap.py`, `db.py`, `calendar_feed.py`, `export_xlsx.py` — Core logic kế thừa từ `CaculateGradeUED`.
- `static/app/` — Frontend module ES6 local-first (`db.js`, `calc-engine.js`, `backup.js`, `ui.js`, `image-editor.js`, `main.js`, `views/*`).
- `static/css/uedcalculate.css` — Design system UED Calculate (`Be Vietnam Pro`, `#2455D6`, `#FFE45C`, Responsive Desktop/Mobile).
- `static/manifest.webmanifest`, `static/sw.js` — PWA Manifest & Service Worker v3.
- `docs/obsidian/` — Tài liệu kiến trúc chuẩn Obsidian Flavored Markdown.
- `graphify-out/` — Đồ thị phụ thuộc mã nguồn (Graphify AST).

## Triển khai

- **Vercel (Python Serverless, RapidOCR ONNX nhẹ)**: `vercel --prod` (dùng `requirements.txt` + `vercel.json` + `.vercelignore`).
- **Docker / Cloud Run / Hugging Face Spaces (Full PaddleOCR + VietOCR)**: `docker build -t uedcalculate . && docker run -p 7860:7860 uedcalculate`.
- **Android / iOS (Capacitor, Phase P3)**: Đã sẵn `package.json` & `capacitor.config.json` (xem `docs/obsidian/05-Capacitor-Mobile-Guide.md`).

## Bảo mật & Quyền riêng tư

- Ứng dụng **không** yêu cầu đăng ký tài khoản.
- Trên iOS/Android, ứng dụng chỉ xử lý ảnh bạn chọn từ thư viện ảnh hoặc camera (tuân thủ OS sandboxing, không tự đọc màn hình ứng dụng khác).
- Ảnh gốc OCR chỉ được lưu khi bạn chủ động tick chọn "Lưu giữ ảnh gốc trong lịch sử OCR trên máy".
