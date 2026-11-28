---
title: Trợ lý AI Tạo Clip Tuyên Truyền Đoàn Thanh Niên
emoji: 🔵
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
license: mit
---

# 🔵 Trợ lý AI Tạo Clip Tuyên Truyền Đoàn Thanh Niên

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/PhuocVinh308/doan-thanh-nien-video-ai/blob/main/Chay_Tren_Google_Colab.ipynb)

Công cụ biến **MoneyPrinterTurbo** thành trợ lý dựng video tuyên truyền chuyên biệt cho **Đoàn Thanh niên** — **chỉ cần nhập kịch bản là tự động xuất ngay video hoàn chỉnh** có giọng đọc AI tiếng Việt, phụ đề đẹp, nhạc nền và ảnh/video hoạt động Đoàn.

---

## 🌐 Cách 1: Chạy Public MIỄN PHÍ 100% trên Google Colab (Khuyên dùng — 12 GB RAM, không cần cài đặt)

1. Bấm nút **Open in Colab** ở ngay đầu trang này (hoặc mở trực tiếp: https://colab.research.google.com/github/PhuocVinh308/doan-thanh-nien-video-ai/blob/main/Chay_Tren_Google_Colab.ipynb).
2. Trên thanh menu chọn **Runtime → Run all** (hoặc nhấn `Ctrl + F9`).
3. Chờ ~1–2 phút để tự động cài đặt → bấm vào đường link **`https://xxxx.trycloudflare.com`** hiện ra ở cuối để dùng ngay và chia sẻ cho cả Chi đoàn!

---

## ✨ Tính năng nổi bật

- **✍️ Nhập kịch bản → Tự ra clip luôn (Không cần API key LLM):** Dùng trực tiếp kịch bản của bạn hoặc chọn nhanh từ **6 mẫu kịch bản tuyên truyền Đoàn có sẵn** (*Chuyển đổi số cộng đồng*, *Ngày Chủ nhật xanh*, *Phòng chống lừa đảo mạng*, *An toàn giao thông*, *Chiến dịch Thanh niên tình nguyện Hè*, *Học tập và làm theo Bác*).
- **🖼️ Ghép ảnh/video hoạt động thực tế của Chi đoàn (Miễn phí 100%):** Kéo thả ảnh hoạt động (Mùa hè xanh, tình nguyện, hỗ trợ VNeID...) → tự động tạo hiệu ứng phóng to mượt (Ken Burns) khớp với lời đọc, không cần API key Pexels/Pixabay.
- **🎙️ Giọng đọc tiếng Việt AI miễn phí (Edge-TTS):** Giọng nữ Hoài My và giọng nam Nam Minh tự nhiên, tùy chỉnh tốc độ đọc.
- **🎨 Phụ đề chuẩn màu xanh Đoàn Thanh niên:** Tự động căn chỉnh phụ đề tiếng Việt (font `BeVietnamPro-Bold`), chữ trắng trên nền xanh Đoàn (`#005BAC`) bo góc hoặc chữ vàng viền đen nổi bật.
- **📝 Tự động tạo Caption & Hashtag:** Xuất sẵn file `_caption.txt` chuẩn truyền thông Đoàn để đăng ngay lên Facebook Reels, TikTok, YouTube Shorts.

---

## 🌐 Deploy chạy Public 24/7 MIỄN PHÍ trên Hugging Face Spaces (2 vCPU, 16 GB RAM)

Repo đã cấu hình sẵn `Dockerfile` chuẩn cổng `7860` và metadata Hugging Face Spaces. Bạn chỉ cần làm đúng **3 bước (mất 2 phút)**:

1. Tạo tài khoản (hoặc đăng nhập) tại **[huggingface.co/spaces](https://huggingface.co/spaces)** → bấm **Create new Space**:
   - **Space name**: `doan-thanh-nien-video-ai`
   - **Select the Space SDK**: chọn **Docker** → mẫu **Blank**
   - **Hardware**: **CPU basic (Free - 2 vCPU, 16 GB RAM)**
   - **Visibility**: **Public** → bấm **Create Space**.
2. Vào **[huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)** → tạo 1 token có quyền **Write** (`hf_...`).
3. Chọn **1 trong 2 cách đẩy code**:
   - **Cách A — Chạy 1 lệnh trên máy:**
     ```bash
     ./deploy_hf.sh
     ```
     Nhập `<username>/doan-thanh-nien-video-ai` và token `hf_...` là xong!
   - **Cách B — Tự động đồng bộ mỗi khi push GitHub:**
     Vào GitHub Repo → **Settings → Secrets and variables → Actions** → thêm 2 secret:
     - `HF_TOKEN`: token `hf_...` của bạn
     - `HF_SPACE_REPO`: `<username>/doan-thanh-nien-video-ai`  
     Sau đó vào tab **Actions → Sync to Hugging Face Space → Run workflow**.

Chờ Hugging Face build Docker khoảng 3–5 phút là có ngay link public chạy 24/7:  
`https://huggingface.co/spaces/<username>/doan-thanh-nien-video-ai`

---

## 💻 Chạy trên máy tính cá nhân

### Bước 1: Tải repo và cài đặt (chỉ làm 1 lần)
```bash
git clone https://github.com/PhuocVinh308/doan-thanh-nien-video-ai.git
cd doan-thanh-nien-video-ai
chmod +x setup.sh run_webui.sh make_clip.py deploy_hf.sh
./setup.sh
```
*(Nếu trên máy đã có sẵn thư mục `MoneyPrinterTurbo` nằm cạnh thư mục repo này, `setup.sh` sẽ tự nhận diện và dùng lại ngay không cần tải lại!)*

### Bước 2: Mở giao diện Web
```bash
./run_webui.sh
```
Mở trình duyệt tại **`http://127.0.0.1:8502`**.

### Hoặc chạy nhanh bằng dòng lệnh (CLI)
```bash
./make_clip.py \
  --title "Tuổi trẻ xung kích chuyển đổi số" \
  --script "Chuyển đổi số bắt đầu từ những hành động thiết thực tại địa phương..." \
  --materials ./anh_hoat_dong \
  --voice nu \
  --aspect 9:16 \
  --unit "Đoàn Thanh niên xã Tam Bình"
```

---

## 📁 Cấu trúc dự án

```text
doan-thanh-nien-video-ai/
├── Dockerfile                  # Cấu hình Docker chuẩn Hugging Face Spaces (cổng 7860)
├── .github/workflows/
│   └── sync-hf-space.yml       # Tự động đồng bộ từ GitHub lên Hugging Face Spaces
├── deploy_hf.sh                # Script đẩy code lên Hugging Face Spaces bằng 1 lệnh
├── app.py                      # Giao diện Web Streamlit màu xanh Đoàn Thanh niên
├── engine.py                   # Động cơ kết nối MoneyPrinterTurbo (--video-script)
├── make_clip.py                # Công cụ dòng lệnh tạo clip nhanh
├── templates/
│   └── kich_ban_mau.json       # 6 mẫu kịch bản tuyên truyền Đoàn có sẵn
├── setup.sh                    # Script cài đặt 1-click trên máy cá nhân
└── run_webui.sh                # Script mở giao diện Web 1-click
```

---

## Giấy phép

Phát hành theo giấy phép [MIT](LICENSE). Xây dựng dựa trên mã nguồn mở [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo).
