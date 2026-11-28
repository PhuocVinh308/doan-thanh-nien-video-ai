#!/usr/bin/env python3
"""
Module AI tự sinh 100% video chuyển động thật (Text-to-Video) từ kịch bản tiếng Việt:
1. Chế độ Miễn phí 100% trên GPU (Google Colab T4 15GB VRAM): dùng Wan-AI/Wan2.1-T2V-1.3B-Diffusers.
2. Chế độ API nhanh (Google Gemini Veo): dùng google-genai SDK với API key người dùng nhập.
"""

import os
import re
import time
import unicodedata
from pathlib import Path
from typing import Callable, List, Optional, Tuple

# Bản đồ từ khóa tuyên truyền Đoàn Thanh niên -> mô tả cảnh quay điện ảnh tiếng Anh
TOPIC_VISUAL_HINTS = [
    (
        r"chuyển đổi số|vneid|dịch vụ công|công nghệ|thanh toán|điện thoại|mạng",
        "Vietnamese youth volunteers in blue Youth Union shirts teaching local citizens to use smartphones and digital services in a bright community center, warm sunlight, cinematic documentary video, smooth camera movement",
    ),
    (
        r"lừa đảo|an ninh mạng|otp|link lạ|cảnh giác|tội phạm",
        "Close-up of a young Vietnamese person looking cautiously at a smartphone screen with glowing digital security shield graphics, modern office lighting, cinematic shallow depth of field, realistic video",
    ),
    (
        r"môi trường|chủ nhật xanh|cây xanh|rác thải|xanh|sạch|đẹp",
        "Energetic Vietnamese youth volunteers wearing blue shirts planting young green trees and cleaning a sunny village road together, lush green trees, natural daylight, cinematic documentary footage",
    ),
    (
        r"giao thông|mũ bảo hiểm|rượu bia|lái xe|đường bộ|an toàn",
        "Orderly city street in Vietnam with young riders wearing helmets stopping safely at a crosswalk, clear sunny morning, bright realistic cinematic traffic scene, smooth tracking shot",
    ),
    (
        r"mùa hè xanh|tình nguyện|thắp sáng|thiếu nhi|sẻ chia|thanh xuân|gia đình chính sách",
        "Joyful Vietnamese youth volunteers in iconic blue Youth Union uniforms helping elderly villagers and playing with local children in a peaceful Vietnamese countryside, golden hour sunlight, cinematic video",
    ),
    (
        r"bác hồ|hồ chí minh|truyền thống|tổ quốc|đạo đức|học tập|cờ đỏ",
        "Inspiring sunrise over a vibrant Vietnamese town with red national flags waving gently in the breeze, young Vietnamese students studying and working enthusiastically together, warm cinematic lighting",
    ),
]

DEFAULT_YOUTH_SCENE = (
    "Inspiring documentary video of energetic Vietnamese youth volunteers wearing blue Youth Union shirts "
    "working together happily in a bright modern Vietnamese community, natural sunlight, smooth cinematic camera motion"
)

NEGATIVE_PROMPT = (
    "blurry, distorted, low quality, watermark, text overlay, deformed hands, ugly, static image, flickering"
)


def split_script_to_scene_prompts(script: str, num_scenes: int = 4, custom_style: str = "") -> List[str]:
    """Tách kịch bản tiếng Việt thành N cảnh và sinh prompt Text-to-Video phù hợp bối cảnh Đoàn Thanh niên."""
    norm = unicodedata.normalize("NFC", script).strip()
    sentences = [s.strip() for s in re.split(r"[.!?\n]+", norm) if s.strip()]
    if not sentences:
        sentences = [norm]

    # Gom câu thành num_scenes nhóm
    num_scenes = max(1, min(num_scenes, len(sentences) if len(sentences) >= 1 else 1))
    chunks = []
    step = max(1, len(sentences) / num_scenes)
    for i in range(num_scenes):
        start = int(round(i * step))
        end = int(round((i + 1) * step)) if i < num_scenes - 1 else len(sentences)
        chunk = " ".join(sentences[start:end]).strip()
        if chunk:
            chunks.append(chunk)

    camera_angles = [
        "wide establishing shot, slow smooth dolly forward",
        "medium shot of smiling Vietnamese youth in action, gentle pan",
        "close-up cinematic shot showing teamwork and dedication, soft bokeh",
        "uplifting wide angle shot with warm golden sunlight, slow cinematic zoom",
        "dynamic tracking shot capturing vibrant community energy",
        "inspiring panoramic shot of a bright green Vietnamese community",
    ]

    prompts = []
    for idx, chunk in enumerate(chunks):
        low = chunk.lower()
        base_visual = DEFAULT_YOUTH_SCENE
        for pattern, visual in TOPIC_VISUAL_HINTS:
            if re.search(pattern, low):
                base_visual = visual
                break
        angle = camera_angles[idx % len(camera_angles)]
        extra = f", {custom_style.strip()}" if custom_style.strip() else ""
        prompts.append(f"{base_visual}, {angle}{extra}, high quality realistic video")

    return prompts


def check_gpu_available() -> Tuple[bool, str]:
    """Kiểm tra có GPU CUDA khả dụng không (ví dụ Google Colab T4)."""
    try:
        import torch
        if torch.cuda.is_available():
            name = torch.cuda.get_device_name(0)
            vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
            return True, f"{name} ({vram_gb:.1f} GB VRAM)"
        return False, "Không phát hiện GPU CUDA (hiện đang chạy CPU)."
    except Exception as e:
        return False, f"Chưa cài PyTorch CUDA ({e})"


def generate_videos_wan21_local(
    prompts: List[str],
    out_dir: Path,
    aspect: str = "9:16",
    num_frames: int = 49,
    num_inference_steps: int = 25,
    progress_cb: Optional[Callable[[int, int, str], None]] = None,
) -> Tuple[bool, List[str], str]:
    """
    Sinh video chuyển động thật 100% miễn phí trên GPU bằng Wan2.1-T2V-1.3B-Diffusers.
    Tối ưu bộ nhớ cho GPU T4 15GB VRAM của Google Colab (float16 + model_cpu_offload).
    """
    has_gpu, gpu_msg = check_gpu_available()
    if not has_gpu:
        return (
            False,
            [],
            f"{gpu_msg} Để AI tự sinh video miễn phí bằng Wan2.1, trên Google Colab hãy vào: "
            "Runtime → Change runtime type → chọn T4 GPU rồi chạy lại.",
        )

    try:
        import torch
        from diffusers import AutoencoderKLWan, WanPipeline
        from diffusers.utils import export_to_video
    except ImportError as e:
        return (
            False,
            [],
            f"Thiếu thư viện diffusers/torch để chạy Wan2.1 ({e}). Hãy chạy lại Bước 1 trên Colab.",
        )

    # Kích thước chia hết cho 16, tối ưu cho Wan2.1-1.3B trên T4 15GB VRAM
    if aspect == "9:16":
        width, height = 480, 832
    elif aspect == "16:9":
        width, height = 832, 480
    else:
        width, height = 576, 576

    out_dir.mkdir(parents=True, exist_ok=True)
    model_id = "Wan-AI/Wan2.1-T2V-1.3B-Diffusers"

    try:
        if progress_cb:
            progress_cb(0, len(prompts), f"Đang tải mô hình Wan2.1-1.3B lên {gpu_msg} (lần đầu mất ~1-2 phút)...")

        vae = AutoencoderKLWan.from_pretrained(model_id, subfolder="vae", torch_dtype=torch.float32)
        pipe = WanPipeline.from_pretrained(model_id, vae=vae, torch_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16)
        pipe.enable_model_cpu_offload()
        if hasattr(pipe, "vae") and hasattr(pipe.vae, "enable_tiling"):
            pipe.vae.enable_tiling()

        video_paths: List[str] = []
        for idx, prompt in enumerate(prompts, 1):
            if progress_cb:
                progress_cb(idx, len(prompts), f"Đang sinh video AI cảnh {idx}/{len(prompts)}...")

            output = pipe(
                prompt=prompt,
                negative_prompt=NEGATIVE_PROMPT,
                height=height,
                width=width,
                num_frames=num_frames,
                guidance_scale=5.0,
                num_inference_steps=num_inference_steps,
            ).frames[0]

            out_file = out_dir / f"ai_scene_{idx:02d}.mp4"
            export_to_video(output, str(out_file), fps=16)
            video_paths.append(str(out_file))

            torch.cuda.empty_cache()

        return True, video_paths, f"Đã sinh thành công {len(video_paths)} cảnh video AI bằng Wan2.1!"
    except Exception as e:
        return False, [], f"Lỗi khi sinh video Wan2.1: {e}"


def generate_videos_gemini_veo(
    prompts: List[str],
    out_dir: Path,
    api_key: str,
    aspect: str = "9:16",
    model_name: str = "veo-2.0-generate-001",
    progress_cb: Optional[Callable[[int, int, str], None]] = None,
) -> Tuple[bool, List[str], str]:
    """
    Sinh video chuyển động thật 100% tốc độ nhanh qua Google Gemini Veo API.
    """
    if not api_key or not api_key.strip():
        return False, [], "Vui lòng nhập Google Gemini API Key để dùng chế độ Veo."

    try:
        from google import genai
        from google.genai import types
    except ImportError as e:
        return False, [], f"Thiếu thư viện google-genai ({e}). Hãy cài: pip install google-genai"

    out_dir.mkdir(parents=True, exist_ok=True)
    veo_aspect = aspect if aspect in ("9:16", "16:9") else "9:16"

    try:
        client = genai.Client(api_key=api_key.strip())
        video_paths: List[str] = []

        for idx, prompt in enumerate(prompts, 1):
            if progress_cb:
                progress_cb(idx, len(prompts), f"Đang gọi Google Veo sinh cảnh {idx}/{len(prompts)}...")

            operation = client.models.generate_videos(
                model=model_name,
                prompt=prompt,
                config=types.GenerateVideosConfig(
                    aspect_ratio=veo_aspect,
                    person_generation="allow_adult",
                ),
            )
            while not operation.done:
                time.sleep(8)
                operation = client.operations.get(operation)

            if not operation.response or not operation.response.generated_videos:
                return False, video_paths, f"Google Veo không trả về video cho cảnh {idx}."

            gen_vid = operation.response.generated_videos[0]
            client.files.download(file=gen_vid.video)
            out_file = out_dir / f"veo_scene_{idx:02d}.mp4"
            gen_vid.video.save(str(out_file))
            video_paths.append(str(out_file))

        return True, video_paths, f"Đã sinh thành công {len(video_paths)} cảnh video AI bằng Google Veo!"
    except Exception as e:
        return False, [], f"Lỗi khi gọi Google Veo API: {e}"
