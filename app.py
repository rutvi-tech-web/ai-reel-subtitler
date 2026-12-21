import os
import streamlit as st
from phase2 import STYLES, extract_audio, generate_ass_subtitles, burn_subtitles

st.set_page_config(page_title="Auto-Subtitler AI", page_icon="🎬", layout="centered")

st.title("🎬 Auto-Subtitler & Reel Generator")
st.write("Video upload karo, style aur model choose karo, aur AI se automatic stylish subtitles lagwao.")

# --- Sidebar Settings ---
st.sidebar.header("⚙️ Settings")
style_name = st.sidebar.selectbox("Subtitle Style", list(STYLES.keys()), index=0)
model_size = st.sidebar.selectbox("Whisper Model", ["tiny", "base", "small", "medium"], index=1)
max_words = st.sidebar.slider("Words per screen", min_value=1, max_value=6, value=3)
language = st.sidebar.text_input("Language Code (optional, e.g. en, hi)", value="").strip() or None

# --- Main Upload UI ---
uploaded_file = st.file_uploader("Apni video upload karo (.mp4)", type=["mp4", "mov", "mkv"])

if uploaded_file is not None:
    os.makedirs("input", exist_ok=True)
    os.makedirs("temp", exist_ok=True)
    os.makedirs("output", exist_ok=True)

    input_path = os.path.join("input", uploaded_file.name)
    with open(input_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    st.video(input_path)

    if st.button("🚀 Generate Subtitled Video", type="primary"):
        audio_path = "temp/audio.wav"
        ass_path = "temp/subtitles.ass"
        output_filename = f"subtitled_{uploaded_file.name}"
        output_path = os.path.join("output", output_filename)

        try:
            with st.status("Video process ho rahi hai...", expanded=True) as status:
                st.write("1/3 -> Audio extract ho rahi hai...")
                extract_audio(input_path, audio_path)

                st.write(f"2/3 -> AI model '{model_size}' subtitles generate kar raha hai...")
                generate_ass_subtitles(audio_path, ass_path, model_size, language, style_name, max_words)

                st.write("3/3 -> Video par stylish subtitles burn ho rahe hain...")
                burn_subtitles(input_path, ass_path, output_path)

                # Cleanup temp files
                for path in (audio_path, ass_path):
                    if os.path.exists(path):
                        os.remove(path)

                status.update(label="🎉 BOOM! Video ready hai!", state="complete", expanded=False)

            st.success(f"Output saved: `{output_path}`")
            st.video(output_path)

            with open(output_path, "rb") as file:
                st.download_button(
                    label="⬇️ Download Subtitled Video",
                    data=file,
                    file_name=output_filename,
                    mime="video/mp4",
                )

        except Exception as e:
            st.error(f"Kuch error aa gayi: {e}")