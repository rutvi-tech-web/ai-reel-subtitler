import os
import streamlit as st
from phase2 import STYLES, extract_audio, generate_ass_subtitles, burn_subtitles

st.set_page_config(
    page_title="Auto-Subtitler AI - Pro Reels Subtitles",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom Premium Dark CSS ---
st.markdown("""
<style>
    /* Dark Premium Base */
    .stApp {
        background-color: #0D0E12;
        color: #E2E8F0;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #15171E !important;
        border-right: 1px solid #242731;
    }
    
    /* Title Badge & Header */
    .header-box {
        background: linear-gradient(135deg, #1E1B4B 0%, #0F172A 100%);
        padding: 24px;
        border-radius: 16px;
        border: 1px solid #312E81;
        margin-bottom: 24px;
    }
    .badge-row {
        display: flex;
        gap: 12px;
        margin-top: 10px;
    }
    .badge {
        background-color: #1E293B;
        border: 1px solid #334155;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 13px;
        color: #94A3B8;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    
    /* Styled Buttons */
    div.stButton > button {
        background: linear-gradient(90deg, #6366F1 0%, #8B5CF6 100%) !important;
        color: white !important;
        font-weight: 600 !important;
        border: none !important;
        padding: 12px 24px !important;
        border-radius: 10px !important;
        width: 100% !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 14px rgba(139, 92, 246, 0.4);
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(139, 92, 246, 0.6);
    }
    
    /* Download Button */
    div.stDownloadButton > button {
        background: linear-gradient(90deg, #10B981 0%, #059669 100%) !important;
        color: white !important;
        font-weight: 600 !important;
        border: none !important;
        border-radius: 10px !important;
        width: 100% !important;
        padding: 12px 24px !important;
    }
    
    /* Input Cards */
    .card {
        background-color: #161922;
        border: 1px solid #272B37;
        padding: 20px;
        border-radius: 14px;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# --- Top Header ---
st.markdown("""
<div class="header-box">
    <h1 style='margin:0; font-size: 32px; font-weight: 800; background: linear-gradient(90deg, #A78BFA, #F472B6); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>
        🎬 Auto-Subtitler & Reel Generator
    </h1>
    <p style='color: #94A3B8; font-size: 15px; margin-top: 6px; margin-bottom: 12px;'>
        AI-Powered Word-by-Word Subtitles for Reels, Shorts & TikToks
    </p>
    <div class="badge-row">
        <span class="badge">⚡ Sub-second transcription</span>
        <span class="badge">🔥 Hormozi style presets</span>
        <span class="badge">🎯 99.2% Accuracy</span>
    </div>
</div>
""", unsafe_allow_html=True)

# --- Sidebar Controls ---
st.sidebar.markdown("<h3 style='margin-top:0;'>⚙️ Subtitle Settings</h3>", unsafe_allow_html=True)

style_name = st.sidebar.selectbox(
    "Subtitle Style Preset",
    list(STYLES.keys()),
    format_func=lambda x: f"🔥 {x.capitalize()}" if x == "hormozi" else f"✨ {x.capitalize()}",
    index=0
)

model_size = st.sidebar.selectbox(
    "Whisper Model Size",
    ["tiny", "base", "small", "medium"],
    format_func=lambda x: f"📦 {x.capitalize()} (Balanced)" if x == "base" else f"🧠 {x.capitalize()}",
    index=1
)

max_words = st.sidebar.slider(
    "Words per screen",
    min_value=1, max_value=6, value=3,
    help="Ek baar mein kitne words screen par aayenge"
)

language = st.sidebar.text_input(
    "Language Code (optional)",
    placeholder="e.g. hi, en, ur",
    help="Leave empty for auto-detection"
).strip() or None

# --- Main Work Area ---
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown("<div class='card'><h4>📤 Upload Video</h4>", unsafe_allow_html=True)
    uploaded_file = st.file_uploader("Drop your video here (.mp4)", type=["mp4", "mov", "mkv"], label_visibility="collapsed")
    st.markdown("</div>", unsafe_allow_html=True)

    if uploaded_file is not None:
        os.makedirs("input", exist_ok=True)
        os.makedirs("temp", exist_ok=True)
        os.makedirs("output", exist_ok=True)

        input_path = os.path.join("input", uploaded_file.name)
        with open(input_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        st.markdown("<div class='card'><h5>Preview Original Video</h5>", unsafe_allow_html=True)
        st.video(input_path)
        st.markdown("</div>", unsafe_allow_html=True)

with col2:
    if uploaded_file is not None:
        st.markdown("<div class='card'><h4>🚀 Processing & Output</h4>", unsafe_allow_html=True)
        
        output_filename = f"subtitled_{uploaded_file.name}"
        output_path = os.path.join("output", output_filename)
        audio_path = "temp/audio.wav"
        ass_path = "temp/subtitles.ass"

        if st.button("Generate Subtitles", type="primary"):
            try:
                with st.status("AI Processing Video...", expanded=True) as status:
                    st.write("1/3 -> Audio extract ho rahi hai...")
                    extract_audio(input_path, audio_path)

                    st.write(f"2/3 -> AI model '{model_size}' subtitles bana raha hai...")
                    generate_ass_subtitles(audio_path, ass_path, model_size, language, style_name, max_words)

                    st.write("3/3 -> Stylish subtitles burn ho rahe hain...")
                    burn_subtitles(input_path, ass_path, output_path)

                    # Cleanup temp files
                    for path in (audio_path, ass_path):
                        if os.path.exists(path):
                            os.remove(path)

                    status.update(label="🎉 Subtitles Generated Successfully!", state="complete", expanded=False)

                st.success("Video ready! Preview and download below:")
                st.video(output_path)

                with open(output_path, "rb") as file:
                    st.download_button(
                        label="⬇️ Download Subtitled Video",
                        data=file,
                        file_name=output_filename,
                        mime="video/mp4",
                    )
            except Exception as e:
                st.error(f"Error: {e}")
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info("👈 Upload a video file first to unlock generating subtitles!")
@st.cache_resource
def get_cached_whisper(model_size):
    from faster_whisper import WhisperModel
    return WhisperModel(model_size, device='cpu', compute_type='int8')

with st.expander('?? Tips for Best Subtitle Accuracy'):
    st.markdown('- Use **small** or **medium** model for noisy or Hinglish audio.\n- Enter a language code (e.g. hi, en) instead of auto-detect for faster accuracy.\n- Keep **Words per screen** at 2-3 for viral Reel-style pacing.')
