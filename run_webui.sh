#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"

if [ -f "$DIR/MoneyPrinterTurbo/.venv/bin/python" ]; then
  PY="$DIR/MoneyPrinterTurbo/.venv/bin/python"
elif [ -f "$DIR/../MoneyPrinterTurbo/.venv/bin/python" ]; then
  PY="$DIR/../MoneyPrinterTurbo/.venv/bin/python"
else
  echo "❌ Chưa cài đặt môi trường. Hãy chạy ./setup.sh trước!"
  exit 1
fi

echo "🔵 Đang khởi động Giao diện Tạo Clip Tuyên Truyền Đoàn Thanh Niên..."
echo "🌐 Truy cập tại: http://127.0.0.1:8502"
exec "$PY" -m streamlit run "$DIR/app.py" --server.port 8502 --browser.gatherUsageStats false
