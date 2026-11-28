#!/usr/bin/env python3
"""
Engine tạo clip tuyên truyền Đoàn Thanh niên sử dụng MoneyPrinterTurbo.
Hỗ trợ nhập kịch bản trực tiếp (--video-script) -> tự động lồng tiếng Việt (Edge-TTS),
tạo phụ đề tiếng Việt, ghép ảnh/video hoạt động Đoàn hoặc video nền stock -> xuất MP4.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output_clips"

VOICES = {
    "Nữ miền Bắc/Chuẩn (Hoài My - Edge TTS miễn phí)": "vi-VN-HoaiMyNeural",
    "Nam chuẩn (Nam Minh - Edge TTS miễn phí)": "vi-VN-NamMinhNeural",
}

SUBTITLE_PRESETS = {
    "Nền xanh Đoàn - Chữ trắng (Khuyên dùng)": {
        "text_fore_color": "#FFFFFF",
        "stroke_color": "#003B73",
        "stroke_width": "1.5",
        "subtitle_background_enabled": True,
        "subtitle_background_color": "#005BAC",
        "rounded_subtitle_background": True,
    },
    "Chữ vàng - Viền đen (Nổi bật TikTok/Reels)": {
        "text_fore_color": "#FFF200",
        "stroke_color": "#000000",
        "stroke_width": "2.2",
        "subtitle_background_enabled": False,
        "subtitle_background_color": "#000000",
        "rounded_subtitle_background": False,
    },
    "Chữ trắng - Viền đen tối giản": {
        "text_fore_color": "#FFFFFF",
        "stroke_color": "#000000",
        "stroke_width": "2.0",
        "subtitle_background_enabled": False,
        "subtitle_background_color": "#000000",
        "rounded_subtitle_background": False,
    },
}

DEFAULT_HASHTAGS = (
    "#TuoiTreVietNam #DoanThanhNien #ThanhNienTinhNguyen "
    "#XungKichSangTao #TuyenTruyen #Reels #Shorts"
)


def find_mpt_dir() -> Optional[Path]:
    """Tự động tìm thư mục MoneyPrinterTurbo (ưu tiên biến môi trường, cục bộ, hoặc thư mục cha)."""
    env_dir = os.environ.get("MPT_DIR")
    candidates = []
    if env_dir:
        candidates.append(Path(env_dir))
    candidates.extend([
        BASE_DIR / "MoneyPrinterTurbo",
        BASE_DIR.parent / "MoneyPrinterTurbo",
    ])
    for cand in candidates:
        if (cand / "cli.py").exists():
            return cand.resolve()
    return None


def find_python_bin(mpt_dir: Path) -> Path:
    """Tìm Python trong .venv của MoneyPrinterTurbo."""
    for rel in [".venv/bin/python", ".venv/Scripts/python.exe"]:
        p = mpt_dir / rel
        if p.exists():
            return p
    return Path(sys.executable)


def ensure_config(mpt_dir: Path) -> None:
    config_file = mpt_dir / "config.toml"
    example_file = mpt_dir / "config.example.toml"
    if not config_file.exists() and example_file.exists():
        shutil.copy(example_file, config_file)


def slugify_filename(text: str, max_len: int = 50) -> str:
    text = unicodedata.normalize("NFC", text).strip()
    text = re.sub(r'[\\/:*?"<>|]', "", text)
    text = re.sub(r"\s+", "_", text)
    return text[:max_len] or "clip_tuyen_truyen"


def generate_youth_caption(title: str, script: str, unit_name: str = "", custom_hashtags: str = "") -> str:
    """Tạo caption & hashtag chuẩn truyền thông Đoàn Thanh niên để đăng Facebook / TikTok / YouTube."""
    tags = custom_hashtags.strip() or DEFAULT_HASHTAGS
    unit_line = f"📌 Đơn vị thực hiện: {unit_name.strip()}\n" if unit_name.strip() else ""
    summary = script.strip().splitlines()[0] if script.strip() else title
    if len(summary) > 180:
        summary = summary[:177].rstrip() + "..."

    return (
        f"🔵 {title.upper()}\n\n"
        f"{summary}\n\n"
        f"{unit_line}"
        f"👉 Hãy cùng chia sẻ để lan tỏa thông điệp tích cực đến đông đảo đoàn viên, thanh niên và nhân dân!\n\n"
        f"{tags}\n"
    )


def build_video_from_script(
    title: str,
    script: str,
    voice_name: str = "vi-VN-HoaiMyNeural",
    voice_rate: float = 1.0,
    aspect: str = "9:16",
    video_source: str = "local",
    local_materials: Optional[List[str]] = None,
    video_terms: str = "",
    subtitle_preset: str = "Nền xanh Đoàn - Chữ trắng (Khuyên dùng)",
    subtitle_enabled: bool = True,
    font_size: int = 56,
    bgm_type: str = "random",
    bgm_file: Optional[str] = None,
    bgm_volume: float = 0.15,
    clip_duration: int = 5,
    unit_name: str = "",
    custom_hashtags: str = "",
    output_dir: Path = OUTPUT_DIR,
) -> Tuple[bool, Dict]:
    """
    Gọi MoneyPrinterTurbo/cli.py với --video-script để xuất clip tuyên truyền.
    Trả về (success, info_dict).
    """
    mpt_dir = find_mpt_dir()
    if not mpt_dir:
        return False, {
            "error": (
                "Không tìm thấy thư mục MoneyPrinterTurbo. "
                "Hãy chạy ./setup.sh hoặc đặt biến môi trường MPT_DIR."
            )
        }

    ensure_config(mpt_dir)
    python_bin = find_python_bin(mpt_dir)

    script_clean = script.strip()
    if not script_clean:
        return False, {"error": "Nội dung kịch bản không được để trống."}

    if video_source == "local" and not local_materials:
        return False, {
            "error": "Bạn đang chọn nguồn tư liệu cục bộ nhưng chưa cung cấp ảnh/video nào."
        }

    style = SUBTITLE_PRESETS.get(
        subtitle_preset, SUBTITLE_PRESETS["Nền xanh Đoàn - Chữ trắng (Khuyên dùng)"]
    )

    cmd = [
        str(python_bin),
        "cli.py",
        "--video-subject", title.strip() or "Tuyên truyền Đoàn Thanh niên",
        "--video-script", script_clean,
        "--video-language", "vi-VN",
        "--video-source", video_source,
        "--video-aspect", aspect,
        "--video-concat-mode", "sequential" if video_source == "local" else "random",
        "--image-motion", "zoom",
        "--video-clip-duration", str(clip_duration),
        "--voice-name", voice_name,
        "--voice-rate", str(voice_rate),
        "--bgm-type", bgm_type,
        "--bgm-volume", str(bgm_volume),
        "--font-name", "BeVietnamPro-Bold.ttf",
        "--font-size", str(font_size),
        "--subtitle-position", "two_thirds_bottom",
        "--text-fore-color", style["text_fore_color"],
        "--stroke-color", style["stroke_color"],
        "--stroke-width", style["stroke_width"],
    ]

    if subtitle_enabled:
        cmd.append("--subtitle-enabled")
        if style["subtitle_background_enabled"]:
            cmd.extend([
                "--subtitle-background-enabled",
                "--subtitle-background-color", style["subtitle_background_color"],
            ])
            if style["rounded_subtitle_background"]:
                cmd.append("--rounded-subtitle-background")
    else:
        cmd.append("--no-subtitle-enabled")

    if video_source == "local" and local_materials:
        cmd.extend(["--video-materials", ",".join(str(p) for p in local_materials)])
    elif video_terms.strip():
        cmd.extend(["--video-terms", video_terms.strip()])

    if bgm_type == "custom" and bgm_file:
        cmd.extend(["--bgm-file", str(bgm_file)])

    proc = subprocess.Popen(
        cmd,
        cwd=str(mpt_dir),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    stdout, stderr = proc.communicate()

    if proc.returncode != 0:
        return False, {
            "error": f"MoneyPrinterTurbo lỗi (mã {proc.returncode})",
            "stderr": stderr[-1500:] if stderr else "",
            "stdout": stdout[-1000:] if stdout else "",
        }

    # Parse task_id from stdout JSON
    task_id = None
    for line in stdout.splitlines():
        line = line.strip()
        if line.startswith("{") and line.endswith("}"):
            try:
                data = json.loads(line)
                if "task_id" in data:
                    task_id = data["task_id"]
                    break
            except Exception:
                continue

    target_video = None
    if task_id:
        cand = mpt_dir / "storage" / "tasks" / task_id / "final-1.mp4"
        if cand.exists():
            target_video = cand

    if not target_video:
        tasks_dir = mpt_dir / "storage" / "tasks"
        if tasks_dir.exists():
            candidates = list(tasks_dir.glob("*/final-1.mp4"))
            if candidates:
                target_video = max(candidates, key=os.path.getmtime)

    if not target_video or not target_video.exists():
        return False, {
            "error": "Chạy xong nhưng không tìm thấy file final-1.mp4.",
            "stdout": stdout[-1000:],
            "stderr": stderr[-1000:],
        }

    today_str = datetime.now().strftime("%Y-%m-%d")
    out_folder = Path(output_dir) / today_str
    out_folder.mkdir(parents=True, exist_ok=True)

    ts = datetime.now().strftime("%H%M%S")
    slug = slugify_filename(title)
    dest_video = out_folder / f"{ts}_{slug}.mp4"
    dest_caption = out_folder / f"{ts}_{slug}_caption.txt"

    shutil.copy(target_video, dest_video)
    caption = generate_youth_caption(title, script_clean, unit_name, custom_hashtags)
    dest_caption.write_text(caption, encoding="utf-8")

    return True, {
        "video_path": str(dest_video),
        "caption_path": str(dest_caption),
        "caption": caption,
        "task_id": task_id,
    }
