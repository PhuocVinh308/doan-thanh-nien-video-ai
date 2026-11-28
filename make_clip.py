#!/usr/bin/env python3
"""
CLI tạo nhanh clip tuyên truyền Đoàn Thanh niên từ file kịch bản .txt hoặc chuỗi văn bản.
"""

import argparse
import glob
import sys
from pathlib import Path

from engine import SUBTITLE_PRESETS, VOICES, build_video_from_script

VOICE_SHORT = {
    "nu": "vi-VN-HoaiMyNeural",
    "nam": "vi-VN-NamMinhNeural",
}


def main():
    parser = argparse.ArgumentParser(
        description="Tạo clip tuyên truyền Đoàn Thanh niên tự động từ kịch bản (không cần API key LLM)."
    )
    parser.add_argument("--title", "-t", required=True, help="Tiêu đề clip tuyên truyền")
    script_group = parser.add_mutually_exclusive_group(required=True)
    script_group.add_argument("--script", "-s", help="Nội dung kịch bản trực tiếp")
    script_group.add_argument("--script-file", "-f", help="Đường dẫn tới file .txt chứa kịch bản")

    parser.add_argument(
        "--materials",
        "-m",
        help="Thư mục hoặc danh sách ảnh/video cục bộ cách nhau dấu phẩy (khuyên dùng)",
    )
    parser.add_argument(
        "--source",
        default="local",
        choices=["local", "coverr", "pexels", "pixabay"],
        help="Nguồn video nền (mặc định: local)",
    )
    parser.add_argument("--terms", default="", help="Từ khóa tìm video nền (nếu dùng nguồn online)")
    parser.add_argument("--voice", "-v", default="nu", choices=["nu", "nam"], help="Giọng đọc: nu hoặc nam")
    parser.add_argument("--rate", type=float, default=1.05, help="Tốc độ đọc (mặc định: 1.05)")
    parser.add_argument("--aspect", "-a", default="9:16", choices=["9:16", "16:9", "1:1"], help="Tỉ lệ khung hình")
    parser.add_argument("--bgm", default="random", choices=["random", "none", "custom"], help="Nhạc nền")
    parser.add_argument("--bgm-file", default=None, help="Đường dẫn file .mp3 nếu --bgm custom")
    parser.add_argument("--unit", default="", help="Tên đơn vị Đoàn (hiển thị trong caption)")

    args = parser.parse_args()

    if args.script_file:
        p = Path(args.script_file)
        if not p.exists():
            print(f"❌ Không tìm thấy file kịch bản: {p}", file=sys.stderr)
            sys.exit(1)
        script_text = p.read_text(encoding="utf-8")
    else:
        script_text = args.script

    local_materials = []
    if args.materials:
        m_path = Path(args.materials)
        if m_path.is_dir():
            for ext in ("*.jpg", "*.jpeg", "*.png", "*.mp4", "*.mov"):
                local_materials.extend(sorted(glob.glob(str(m_path / ext))))
        else:
            local_materials = [x.strip() for x in args.materials.split(",") if x.strip()]

    print(f"🔵 Đang tạo clip tuyên truyền: {args.title}")
    ok, info = build_video_from_script(
        title=args.title,
        script=script_text,
        voice_name=VOICE_SHORT[args.voice],
        voice_rate=args.rate,
        aspect=args.aspect,
        video_source=args.source,
        local_materials=local_materials,
        video_terms=args.terms,
        bgm_type=args.bgm,
        bgm_file=args.bgm_file,
        unit_name=args.unit,
    )

    if not ok:
        print(f"❌ Thất bại: {info.get('error')}", file=sys.stderr)
        if info.get("stderr"):
            print(info["stderr"], file=sys.stderr)
        sys.exit(1)

    print("✅ THÀNH CÔNG!")
    print(f"   🎥 Video:   {info['video_path']}")
    print(f"   📝 Caption: {info['caption_path']}")


if __name__ == "__main__":
    main()
