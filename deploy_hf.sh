#!/usr/bin/env bash
set -e

echo "🤗 === ĐẨY CODE LÊN HUGGING FACE SPACES (CHẠY 24/7 MIỄN PHÍ) ==="
echo ""
read -rp "Nhập tên Space (dạng username/doan-thanh-nien-video-ai): " HF_SPACE_REPO
read -rsp "Nhập Hugging Face Write Token (hf_...): " HF_TOKEN
echo ""

if [ -z "$HF_SPACE_REPO" ] || [ -z "$HF_TOKEN" ]; then
  echo "❌ Thiếu tên Space hoặc Token."
  exit 1
fi

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

git push --force "https://oauth2:${HF_TOKEN}@huggingface.co/spaces/${HF_SPACE_REPO}" main
echo ""
echo "🎉 Đã đẩy code lên thành công!"
echo "🌐 Theo dõi build và mở ứng dụng tại: https://huggingface.co/spaces/${HF_SPACE_REPO}"
