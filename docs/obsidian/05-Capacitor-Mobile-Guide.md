---
title: Capacitor Android & iOS Packaging Guide
date: 2026-12-26
tags:
  - mobile
  - capacitor
  - android
  - ios
  - pwa
---

# Hướng dẫn đóng gói ứng dụng Android / iOS bằng Capacitor

> [!note] Kiến trúc đóng gói
> `UED Calculate` đã có sẵn PWA cài trực tiếp lên màn hình chính. Khi cần đưa lên Google Play / App Store, dự án sử dụng `capacitor.config.json` kết nối tới bản triển khai HTTPS `https://uedcalculate.vercel.app` (đảm bảo IndexedDB cục bộ và Service Worker hoạt động đầy đủ mà không cần đóng gói Python vào điện thoại).

## 1. Cài đặt dependency (chạy trên máy dev)

```bash
npm install
```

> [!important] Không ảnh hưởng Vercel Serverless
> `package.json`, `package-lock.json`, `capacitor.config.json`, `node_modules/`, `android/` và `ios/` đã được thêm vào `.vercelignore` để Vercel tiếp tục build thuần Python Flask siêu nhẹ.

## 2. Tạo dự án Android

```bash
npm run cap:add:android
npm run cap:sync
npm run cap:open:android
```

Quyền cần kiểm tra trong `android/app/src/main/AndroidManifest.xml`:
- `android.permission.CAMERA` (chụp ảnh thời khóa biểu / lịch thi / bảng điểm)
- `android.permission.READ_MEDIA_IMAGES` (chọn ảnh từ thư viện)
- `android.permission.POST_NOTIFICATIONS` (nhắc lịch học / lịch thi Android 13+)

## 3. Tạo dự án iOS (yêu cầu macOS + Xcode)

```bash
npm run cap:add:ios
npm run cap:sync
npm run cap:open:ios
```

Quyền cần kiểm tra trong `ios/App/App/Info.plist`:
- `NSCameraUsageDescription`: "Chụp ảnh thời khóa biểu, lịch thi và bảng điểm để quét OCR."
- `NSPhotoLibraryUsageDescription`: "Chọn ảnh chụp màn hình từ cổng thông tin sinh viên để quét OCR."

> [!caution] Giới hạn bảo mật iOS
> Không bao giờ yêu cầu quyền tự đọc màn hình ứng dụng khác trên iOS. Ứng dụng luôn nhận ảnh từ thư viện ảnh hoặc camera do sinh viên chủ động chọn.

Liên kết: [[00-Index]] · [[02-System-and-Data-Architecture]] · [[04-Test-Report-and-Deployment]]
