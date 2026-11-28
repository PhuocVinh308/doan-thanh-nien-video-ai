FROM python:3.11-slim-trixie

# Cài uv để cài Python dependencies nhanh và ổn định
COPY --from=ghcr.io/astral-sh/uv:0.12.12 /uv /usr/local/bin/uv

# Cài các gói hệ thống cần thiết cho xử lý video & font tiếng Việt
RUN apt-get update && \
    apt-get install -y --no-install-recommends git ffmpeg && \
    rm -rf /var/lib/apt/lists/*

# Tạo user không phải root (bắt buộc trên Hugging Face Spaces, uid=1000)
RUN useradd -m -u 1000 user
ENV HOME=/home/user \
    PATH="/home/user/.local/bin:$PATH" \
    MPT_DIR="/app/MoneyPrinterTurbo" \
    PYTHONPATH="/app/MoneyPrinterTurbo" \
    UV_HTTP_TIMEOUT=120 \
    UV_HTTP_RETRIES=3

WORKDIR /app

# Tải động cơ MoneyPrinterTurbo và cài đặt thư viện vào Python hệ thống
RUN git clone --depth 1 https://github.com/harry0703/MoneyPrinterTurbo.git /app/MoneyPrinterTurbo && \
    cd /app/MoneyPrinterTurbo && \
    uv pip install --system --no-cache --overrides requirements-security.txt \
        -r requirements.txt 'setuptools>=82.0.1' 'wheel>=0.46.2' && \
    cp -n config.example.toml config.toml || true

# Copy mã nguồn ứng dụng Đoàn Thanh niên
COPY --chown=user:user app.py engine.py make_clip.py ./
COPY --chown=user:user templates/ ./templates/

# Cấp quyền ghi cho user (uid=1000) trên thư mục lưu video & storage
RUN mkdir -p /app/output_clips /app/MoneyPrinterTurbo/storage && \
    chown -R user:user /app

USER user

# Hugging Face Spaces mặc định sử dụng cổng 7860
EXPOSE 7860

CMD ["streamlit", "run", "/app/app.py", \
     "--server.address=0.0.0.0", \
     "--server.port=7860", \
     "--server.headless=true", \
     "--server.enableCORS=false", \
     "--server.enableXsrfProtection=false", \
     "--browser.gatherUsageStats=false", \
     "--client.toolbarMode=minimal", \
     "--server.showEmailPrompt=false"]
