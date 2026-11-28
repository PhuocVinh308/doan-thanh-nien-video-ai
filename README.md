# 🔵 Trợ lý AI Tạo Clip Tuyên Truyền Đoàn Thanh Niên

Công cụ biến **MoneyPrinterTurbo** thành trợ lý dựng video tuyên truyền chuyên biệt cho **Đoàn Thanh niên** — **chỉ cần nhập kịch bản là tự động xuất ngay video hoàn chỉnh** có giọng đọc AI tiếng Việt, phụ đề đẹp, nhạc nền và ảnh/video hoạt động Đoàn.

---

## ✨ Tính năng nổi bật

- **✍️ Nhập kịch bản → Tự ra clip luôn (Không cần API key LLM):** Dùng trực tiếp kịch bản của bạn hoặc chọn nhanh từ **6 mẫu kịch bản tuyên truyền Đoàn có sẵn** (*Chuyển đổi số cộng đồng*, *Ngày Chủ nhật xanh*, *Phòng chống lừa đảo mạng*, *An toàn giao thông*, *Chiến dịch Thanh niên tình nguyện Hè*, *Học tập và làm theo Bác*).
- **🖼️ Ghép ảnh/video hoạt động thực tế của Chi đoàn (Miễn phí 100%):** Kéo thả ảnh hoạt động (Mùa hè xanh, tình nguyện, hỗ trợ VNeID...) → tự động tạo hiệu ứng phóng to mượt (Ken Burns) khớp với lời đọc, không cần API key Pexels/Pixabay.
- **🎙️ Giọng đọc tiếng Việt AI miễn phí (Edge-TTS):** Giọng nữ Hoài My và giọng nam Nam Minh tự nhiên, tùy chỉnh tốc độ đọc.
- **🎨 Phụ đề chuẩn màu xanh Đoàn Thanh niên:** Tự động căn chỉnh phụ đề tiếng Việt (font `BeVietnamPro-Bold`), chữ trắng trên nền xanh Đoàn (`#005BAC`) bo góc hoặc chữ vàng viền đen nổi bật.
- **📝 Tự động tạo Caption & Hashtag:** Xuất sẵn file `_caption.txt` chuẩn truyền thông Đoàn để đăng ngay lên Facebook Reels, TikTok, YouTube Shorts.

---

## 🚀 Cài đặt & Sử dụng nhanh

### Bước 1: Tải repo và cài đặt (chỉ làm 1 lần)
```bash
git clone https://github.com/PhuocVinh308/doan-thanh-nien-video-ai.git
cd doan-thanh-nien-video-ai
chmod +x setup.sh run_webui.sh make_clip.py
./setup.sh
```
*(Nếu trên máy đã có sẵn thư mục `MoneyPrinterTurbo` nằm cạnh thư mục repo này, `setup.sh` sẽ tự nhận diện và dùng lại ngay không cần tải lại!)*

### Bước 2: Mở giao diện Web (Khuyên dùng)
```bash
./run_webui.sh
```
Mở trình duyệt tại **`http://127.0.0.1:8502`**:
1. Chọn **kịch bản mẫu** ở thanh bên trái hoặc tự gõ kịch bản tuyên truyền.
2. Kéo thả **3–8 ảnh/video hoạt động Đoàn** từ máy tính (hoặc chọn kho video online).
3. Bấm **🎬 TẠO VIDEO TUYÊN TRUYỀN NGAY** → Xem trước và tải về file `.mp4` cùng caption đăng bài!

### Cách 2: Chạy nhanh bằng dòng lệnh (CLI)
```bash
# Tạo clip từ kịch bản trực tiếp + thư mục ảnh hoạt động
./make_clip.py \
  --title "Tuổi trẻ xung kích chuyển đổi số" \
  --script "Chuyển đổi số bắt đầu từ những hành động thiết thực tại địa phương..." \
  --materials ./anh_hoat_dong \
  --voice nu \
  --aspect 9:16 \
  --unit "Đoàn Thanh niên xã Tam Bình"
```

Video hoàn chỉnh sẽ được lưu trong thư mục `output_clips/YYYY-MM-DD/`.

---

## 📁 Cấu trúc dự án

```text
doan-thanh-nien-video-ai/
├── app.py                      # Giao diện Web Streamlit màu xanh Đoàn Thanh niên
├── engine.py                   # Động cơ kết nối MoneyPrinterTurbo (--video-script)
├── make_clip.py                # Công cụ dòng lệnh tạo clip nhanh
├── templates/
│   └── kich_ban_mau.json       # 6 mẫu kịch bản tuyên truyền Đoàn có sẵn
├── setup.sh                    # Script cài đặt 1-click
├── run_webui.sh                # Script mở giao diện Web 1-click
└── output_clips/               # Nơi lưu video .mp4 và caption .txt (tự tạo khi chạy)
```

---

## Giấy phép

Phát hành theo giấy phép [MIT](LICENSE). Xây dựng dựa trên mã nguồn mở [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo).
