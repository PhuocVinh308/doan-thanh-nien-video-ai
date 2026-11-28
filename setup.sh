#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

echo "🔵 === CÀI ĐẶT TRỢ LÝ AI TẠO CLIP TUYÊN TRUYỀN ĐOÀN THANH NIÊN ==="

# Kiểm tra xem MoneyPrinterTurbo đã có ở thư mục hiện tại hoặc thư mục cha chưa
if [ -f "$DIR/MoneyPrinterTurbo/cli.py" ]; then
  MPT_PATH="$DIR/MoneyPrinterTurbo"
  echo "✅ Đã tìm thấy MoneyPrinterTurbo tại: $MPT_PATH"
elif [ -f "$DIR/../MoneyPrinterTurbo/cli.py" ]; then
  MPT_PATH="$(cd "$DIR/../MoneyPrinterTurbo" && pwd)"
  echo "✅ Đã tìm thấy MoneyPrinterTurbo có sẵn tại: $MPT_PATH"
else
  echo "📥 Đang tải động cơ MoneyPrinterTurbo..."
  git clone --depth 1 https://github.com/harry0703/MoneyPrinterTurbo.git "$DIR/MoneyPrinterTurbo"
  MPT_PATH="$DIR/MoneyPrinterTurbo"
fi

# Cài môi trường ảo nếu chưa có
if [ ! -d "$MPT_PATH/.venv" ]; then
  echo "📦 Đang cài đặt môi trường Python ảo cho MoneyPrinterTurbo..."
  cd "$MPT_PATH"
  if command -v uv >/dev/null 2>&1; then
    uv sync
  else
    python3 -m venv .venv
    .venv/bin/pip install --upgrade pip
    .venv/bin/pip install -r requirements.txt
  fi
fi

# Tạo config.toml nếu chưa có
if [ ! -f "$MPT_PATH/config.toml" ] && [ -f "$MPT_PATH/config.example.toml" ]; then
  cp "$MPT_PATH/config.example.toml" "$MPT_PATH/config.toml"
fi

echo ""
echo "🎉 Cài đặt hoàn tất!"
echo "👉 Chạy giao diện Web bằng lệnh: ./run_webui.sh"
