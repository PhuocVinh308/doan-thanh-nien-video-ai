import json
import tempfile
from pathlib import Path
import streamlit as st

from ai_video_gen import (
    check_gpu_available,
    generate_videos_gemini_veo,
    generate_videos_wan21_local,
    split_script_to_scene_prompts,
)
from engine import (
    BASE_DIR,
    DEFAULT_HASHTAGS,
    SUBTITLE_PRESETS,
    VOICES,
    build_video_from_script,
    find_mpt_dir,
)

st.set_page_config(
    page_title="Trợ lý AI Tạo Clip Tuyên Truyền Đoàn Thanh Niên",
    page_icon="🔵",
    layout="wide",
)

# Custom Youth Union Blue styling
st.markdown(
    """
    <style>
      .hero-box {
        background: linear-gradient(135deg, #005BAC 0%, #0077CC 100%);
        color: white;
        padding: 22px 28px;
        border-radius: 14px;
        margin-bottom: 20px;
      }
      .hero-box h1 {
        color: white !important;
        margin: 0 0 6px 0 !important;
        font-size: 1.75rem !important;
      }
      .hero-box p {
        margin: 0;
        opacity: 0.92;
        font-size: 0.98rem;
      }
      div.stButton > button[kind="primary"] {
        background-color: #005BAC;
        border-color: #005BAC;
        font-weight: 600;
        padding: 0.6rem 1.2rem;
      }
      div.stButton > button[kind="primary"]:hover {
        background-color: #004482;
        border-color: #004482;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-box">
      <h1>🔵 TRỢ LÝ AI TẠO CLIP TUYÊN TRUYỀN ĐOÀN THANH NIÊN</h1>
      <p>Chỉ cần nhập kịch bản → AI tự sinh 100% video chuyển động thật (hoặc ghép ảnh hoạt động Đoàn), tự lồng tiếng Việt AI, tạo phụ đề màu xanh Đoàn → Xuất ngay clip MP4!</p>
    </div>
    """,
    unsafe_allow_html=True,
)

mpt_dir = find_mpt_dir()
if not mpt_dir:
    st.error(
        "Chưa tìm thấy động cơ `MoneyPrinterTurbo`. "
        "Hãy chạy `./setup.sh` trong thư mục dự án trước khi mở giao diện."
    )
    st.stop()

# Load built-in templates
templates_path = BASE_DIR / "templates" / "kich_ban_mau.json"
templates = []
if templates_path.exists():
    templates = json.loads(templates_path.read_text(encoding="utf-8"))

if "title_val" not in st.session_state:
    st.session_state.title_val = templates[0]["title"] if templates else "Tuổi trẻ xung kích chuyển đổi số"
if "script_val" not in st.session_state:
    st.session_state.script_val = templates[0]["script"] if templates else ""
if "terms_val" not in st.session_state:
    st.session_state.terms_val = templates[0]["terms"] if templates else "youth volunteer, digital technology, community"

# Sidebar: Templates & Configuration
with st.sidebar:
    st.header("📚 Kho kịch bản mẫu Đoàn")
    template_names = ["-- Tự viết kịch bản mới --"] + [t["title"] for t in templates]
    chosen_tpl = st.selectbox("Chọn nhanh mẫu tuyên truyền:", template_names)
    if chosen_tpl != "-- Tự viết kịch bản mới --":
        if st.button("📋 Áp dụng kịch bản mẫu này", use_container_width=True):
            for t in templates:
                if t["title"] == chosen_tpl:
                    st.session_state.title_val = t["title"]
                    st.session_state.script_val = t["script"]
                    st.session_state.terms_val = t.get("terms", "")
                    st.rerun()

    st.divider()
    st.header("⚙️ Cấu hình video")
    unit_name = st.text_input("Tên đơn vị Đoàn (hiển thị trong caption)", value="Đoàn Thanh niên xã Tam Bình")
    voice_label = st.selectbox("🎙️ Giọng đọc AI tiếng Việt (Miễn phí)", list(VOICES.keys()))
    voice_rate = st.slider("Tốc độ đọc", min_value=0.8, max_value=1.3, value=1.05, step=0.05)

    aspect_label = st.selectbox(
        "📐 Khung hình video",
        [
            "9:16 (TikTok / Facebook Reels / YouTube Shorts)",
            "16:9 (Chiếu hội nghị / YouTube ngang)",
            "1:1 (Bài đăng Facebook vuông)",
        ],
    )
    aspect = aspect_label.split(" ")[0]

    subtitle_enabled = st.checkbox("Hiển thị phụ đề tiếng Việt tự động", value=True)
    subtitle_preset = st.selectbox("🎨 Kiểu phụ đề", list(SUBTITLE_PRESETS.keys()))
    font_size = st.slider("Cỡ chữ phụ đề", min_value=36, max_value=76, value=56, step=2)

    bgm_choice = st.selectbox(
        "🎵 Nhạc nền",
        ["Ngẫu nhiên có sẵn", "Tải file nhạc Đoàn / nhạc nền (.mp3)", "Không dùng nhạc nền"],
    )
    bgm_upload = None
    if bgm_choice == "Tải file nhạc Đoàn / nhạc nền (.mp3)":
        bgm_upload = st.file_uploader("Chọn file nhạc nền (.mp3)", type=["mp3"])
    bgm_volume = st.slider("Âm lượng nhạc nền", min_value=0.0, max_value=0.5, value=0.15, step=0.05)

    clip_duration = st.slider("Thời lượng mỗi cảnh/ảnh (giây)", min_value=3, max_value=10, value=5)

# Main workspace
col_left, col_right = st.columns([1.2, 1])

with col_left:
    st.subheader("✍️ Bước 1: Nhập kịch bản tuyên truyền")
    title = st.text_input("Tiêu đề clip", key="title_val")
    script = st.text_area(
        "Nội dung kịch bản (AI sẽ tự đọc và tự tạo video theo nội dung này)",
        height=240,
        key="script_val",
        help="Mỗi câu nên ngắn gọn, rõ ý, có dấu chấm/phẩy để giọng đọc ngắt nghỉ tự nhiên và phụ đề hiển thị đẹp.",
    )
    word_count = len(script.split())
    est_seconds = max(5, round(word_count / 2.6))
    st.caption(f"📊 Số từ: **{word_count}** • Thời lượng ước tính: **~{est_seconds} giây**")

    custom_hashtags = st.text_input("Hashtag đăng bài", value=DEFAULT_HASHTAGS)

with col_right:
    st.subheader("🎬 Bước 2: Chọn nguồn tạo video nền")
    source_mode = st.radio(
        "Cách tạo hình ảnh / video nền:",
        [
            "🤖 AI tự sinh 100% video thật (Wan2.1 - Miễn phí trên Colab T4 GPU)",
            "⚡ AI tự sinh 100% video thật siêu nhanh (Google Veo API)",
            "📸 Ảnh / Video hoạt động Đoàn từ máy tính (Miễn phí 100%)",
            "🌐 Tìm video nền stock miễn phí trên mạng (Coverr / Pexels)",
        ],
    )

    uploaded_materials = []
    video_source = "local"
    video_terms = ""
    ai_num_scenes = 4
    ai_custom_style = ""
    gemini_api_key = ""
    wan_steps = 20

    if source_mode.startswith("🤖 AI tự sinh"):
        has_gpu, gpu_info = check_gpu_available()
        if has_gpu:
            st.success(f"✅ Đã phát hiện GPU: **{gpu_info}** — sẵn sàng chạy Wan2.1 miễn phí!")
        else:
            st.warning(
                f"⚠️ {gpu_info}\n\n"
                "Trên **Google Colab**, hãy vào **Runtime → Change runtime type → T4 GPU**, rồi bấm **Run all** lại."
            )
        ai_num_scenes = st.slider("Số cảnh video AI cần sinh", min_value=2, max_value=6, value=3)
        wan_steps = st.slider("Số bước khử nhiễu (ít hơn = nhanh hơn)", min_value=15, max_value=35, value=20)
        ai_custom_style = st.text_input(
            "Phong cách hình ảnh bổ sung (tùy chọn, tiếng Anh)",
            placeholder="VD: bright documentary, vibrant Vietnam village",
        )
        st.caption("⏱️ Mỗi cảnh 3 giây trên Colab T4 GPU mất khoảng 2–3 phút (miễn phí 100%, không cần API key).")

    elif source_mode.startswith("⚡ AI tự sinh"):
        gemini_api_key = st.text_input("Nhập Google Gemini API Key (Veo)", type="password", placeholder="AIzaSy...")
        ai_num_scenes = st.slider("Số cảnh video AI cần sinh", min_value=2, max_value=6, value=3)
        ai_custom_style = st.text_input(
            "Phong cách hình ảnh bổ sung (tùy chọn, tiếng Anh)",
            placeholder="VD: cinematic documentary, Vietnamese youth volunteers",
        )
        st.caption("⚡ Google Veo sinh video 1080p chuyển động cực mượt (~30–60 giây/cảnh, yêu cầu Gemini API có quyền Veo).")

    elif source_mode.startswith("📸 Ảnh / Video"):
        video_source = "local"
        uploaded_materials = st.file_uploader(
            "Kéo thả nhiều ảnh (.jpg, .png) hoặc video (.mp4) hoạt động Đoàn",
            type=["jpg", "jpeg", "png", "mp4", "mov"],
            accept_multiple_files=True,
        )
        if uploaded_materials:
            st.success(f"Đã chọn **{len(uploaded_materials)}** tư liệu.")
        else:
            st.info("💡 Tải lên 3–8 ảnh/video hoạt động của chi đoàn để ghép thành clip.")
    else:
        online_provider = st.selectbox("Kho video nền online", ["coverr", "pexels", "pixabay"])
        video_source = online_provider
        video_terms = st.text_input(
            "Từ khóa tìm video nền (tiếng Anh, cách nhau bằng dấu phẩy)",
            key="terms_val",
        )

st.divider()

if st.button("🎬 TẠO VIDEO TUYÊN TRUYỀN NGAY", type="primary", use_container_width=True):
    if not script.strip():
        st.warning("Vui lòng nhập nội dung kịch bản trước khi tạo video.")
        st.stop()
    if source_mode.startswith("📸 Ảnh / Video") and not uploaded_materials:
        st.warning("Vui lòng tải lên ít nhất 1 ảnh hoặc video hoạt động Đoàn.")
        st.stop()

    status_box = st.status("🚀 Đang xử lý tạo video tuyên truyền...", expanded=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        local_paths = []
        actual_source = video_source

        # Bước A: Nếu chọn AI tự sinh 100% video thật
        if source_mode.startswith("🤖 AI tự sinh"):
            prompts = split_script_to_scene_prompts(script, num_scenes=ai_num_scenes, custom_style=ai_custom_style)
            status_box.write(f"🧠 Đã chia kịch bản thành **{len(prompts)} cảnh** để AI tự quay video...")

            def cb(cur, total, msg):
                status_box.write(f"🎬 {msg}")

            ok_gen, gen_paths, gen_msg = generate_videos_wan21_local(
                prompts=prompts,
                out_dir=tmp_path / "ai_scenes",
                aspect=aspect,
                num_frames=49,
                num_inference_steps=wan_steps,
                progress_cb=cb,
            )
            if not ok_gen:
                status_box.update(label="❌ Sinh video AI thất bại", state="error")
                st.error(gen_msg)
                st.stop()
            status_box.write(f"✅ {gen_msg}")
            local_paths = gen_paths
            actual_source = "local"

        elif source_mode.startswith("⚡ AI tự sinh"):
            prompts = split_script_to_scene_prompts(script, num_scenes=ai_num_scenes, custom_style=ai_custom_style)
            status_box.write(f"🧠 Đã chia kịch bản thành **{len(prompts)} cảnh** để Google Veo sinh video...")

            def cb_veo(cur, total, msg):
                status_box.write(f"⚡ {msg}")

            ok_gen, gen_paths, gen_msg = generate_videos_gemini_veo(
                prompts=prompts,
                out_dir=tmp_path / "veo_scenes",
                api_key=gemini_api_key,
                aspect=aspect,
                progress_cb=cb_veo,
            )
            if not ok_gen:
                status_box.update(label="❌ Sinh video Google Veo thất bại", state="error")
                st.error(gen_msg)
                st.stop()
            status_box.write(f"✅ {gen_msg}")
            local_paths = gen_paths
            actual_source = "local"

        elif source_mode.startswith("📸 Ảnh / Video") and uploaded_materials:
            for idx, uf in enumerate(uploaded_materials):
                ext = Path(uf.name).suffix or ".jpg"
                p = tmp_path / f"mat_{idx:02d}{ext}"
                p.write_bytes(uf.getvalue())
                local_paths.append(str(p))
            actual_source = "local"

        # Nhạc nền tùy chọn
        bgm_type = "random"
        bgm_file_path = None
        if bgm_choice == "Không dùng nhạc nền":
            bgm_type = "none"
        elif bgm_choice.startswith("Tải file") and bgm_upload is not None:
            bgm_type = "custom"
            p_bgm = tmp_path / "custom_bgm.mp3"
            p_bgm.write_bytes(bgm_upload.getvalue())
            bgm_file_path = str(p_bgm)

        # Bước B: Lồng tiếng Việt, tạo phụ đề màu xanh Đoàn và ghép thành MP4 hoàn chỉnh
        status_box.write("🎙️ Đang lồng tiếng Việt AI (Edge-TTS), tạo phụ đề và ghép video hoàn chỉnh...")
        ok, info = build_video_from_script(
            title=title,
            script=script,
            voice_name=VOICES[voice_label],
            voice_rate=voice_rate,
            aspect=aspect,
            video_source=actual_source,
            local_materials=local_paths,
            video_terms=video_terms,
            subtitle_preset=subtitle_preset,
            subtitle_enabled=subtitle_enabled,
            font_size=font_size,
            bgm_type=bgm_type,
            bgm_file=bgm_file_path,
            bgm_volume=bgm_volume,
            clip_duration=clip_duration,
            unit_name=unit_name,
            custom_hashtags=custom_hashtags,
        )

    if not ok:
        status_box.update(label="❌ Dựng video thất bại", state="error")
        st.error(f"❌ Tạo video thất bại: {info.get('error', 'Lỗi không xác định')}")
        if info.get("stderr"):
            with st.expander("Xem chi tiết lỗi kỹ thuật"):
                st.code(info["stderr"])
    else:
        status_box.update(label="✅ Đã tạo xong clip tuyên truyền!", state="complete")
        res_col1, res_col2 = st.columns([1, 1])
        video_path = Path(info["video_path"])
        with res_col1:
            st.video(str(video_path))
            st.download_button(
                "⬇️ Tải video MP4 về máy",
                data=video_path.read_bytes(),
                file_name=video_path.name,
                mime="video/mp4",
                use_container_width=True,
            )
            st.caption(f"📁 Đã lưu tự động tại: `{video_path}`")
        with res_col2:
            st.subheader("📝 Caption & Hashtag đăng Facebook / TikTok")
            st.text_area("Sao chép nội dung bên dưới:", value=info["caption"], height=260)
            st.caption(f"📄 File caption: `{info['caption_path']}`")
