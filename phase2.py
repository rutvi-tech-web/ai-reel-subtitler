import os
import argparse
import subprocess
from faster_whisper import WhisperModel

# --- STYLE PRESETS (BGR hex format for ASS subtitles: &H00BBGGRR) ---
STYLES = {
    "hormozi": {
        "primary": "&H0000FFFF",  # Bright Yellow
        "outline": "&H00000000",  # Black
        "fontsize": 72,
        "margin_v": 220,
        "bold": 1,
    },
    "clean": {
        "primary": "&H00FFFFFF",  # Crisp White
        "outline": "&H00000000",  # Black
        "fontsize": 62,
        "margin_v": 160,
        "bold": 1,
    },
    "cyan": {
        "primary": "&H00FFFF00",  # Neon Cyan
        "outline": "&H00000000",  # Black
        "fontsize": 70,
        "margin_v": 220,
        "bold": 1,
    },
}

def format_ass_time(seconds):
    """Seconds ko ASS timestamp format (H:MM:SS.cc) mein convert karta hai."""
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    centis = int((seconds - int(seconds)) * 100)
    return f"{hrs}:{mins:02d}:{secs:02d}.{centis:02d}"

def extract_audio(video_path, audio_path):
    print("1/3 -> Video se audio nikal rahe hain...")
    command = [
        "ffmpeg", "-y", "-i", video_path,
        "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
        audio_path
    ]
    subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print("✅ Audio extract ho gayi!")

def generate_ass_subtitles(audio_path, ass_path, model_size, language, style_name, max_words):
    print(f"2/3 -> AI model '{model_size}' load ho raha hai (word-level timestamps ke saath)...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    transcribe_kwargs = {"beam_size": 5, "word_timestamps": True}
    if language:
        transcribe_kwargs["language"] = language

    segments, info = model.transcribe(audio_path, **transcribe_kwargs)
    print(f"Detected Language: {info.language}")

    style = STYLES[style_name]

    # ASS File Header (1080x1920 reference resolution; FFmpeg automatically scales to video)
    header = f"""[Script Info]
Title: Auto-Subtitler AI
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,{style['fontsize']},{style['primary']},&H000000FF,{style['outline']},&H80000000,{style['bold']},0,0,0,100,100,0,0,1,5,2,2,40,40,{style['margin_v']},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    lines = [header]
    for segment in segments:
        words = segment.words or []
        if not words:
            continue

        # Short snappy chunks (2-3 words at a time)
        for i in range(0, len(words), max_words):
            chunk = words[i:i + max_words]
            start_t = format_ass_time(chunk[0].start)
            end_t = format_ass_time(chunk[-1].end)
            text = " ".join(w.word.strip() for w in chunk).upper()
            lines.append(f"Dialogue: 0,{start_t},{end_t},Default,,0,0,0,,{text}\n")
            print(f"[{start_t} -> {end_t}] {text}")

    with open(ass_path, "w", encoding="utf-8") as f:
        f.writelines(lines)

    print(f"✅ Stylish ASS subtitles saved: {ass_path}")

def burn_subtitles(video_path, ass_path, output_path):
    print("3/3 -> Video par stylish subtitles burn ho rahe hain...")
    ass_fixed_path = ass_path.replace("\\", "/")
    command = [
        "ffmpeg", "-y", "-i", video_path,
        "-vf", f"ass={ass_fixed_path}",
        "-c:a", "copy",
        output_path
    ]
    subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print(f"🎉 BOOM! Tumhari stylish video ready hai: {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Auto-Subtitler AI (Phase 2) - Stylish Reels Subtitles")
    parser.add_argument("--input", "-i", default="input/test.mp4", help="Input video path")
    parser.add_argument("--output", "-o", default="output/final_video_v2.mp4", help="Output video path")
    parser.add_argument("--model", "-m", default="base", choices=["tiny", "base", "small", "medium"], help="Whisper model size")
    parser.add_argument("--lang", "-l", default=None, help="Language code (e.g., en, hi). Leave empty for auto-detect")
    parser.add_argument("--style", "-s", default="hormozi", choices=list(STYLES.keys()), help="Subtitle style preset")
    parser.add_argument("--words", "-w", type=int, default=3, help="Max words shown on screen at once")
    parser.add_argument("--clean", action="store_true", help="Delete temp files after processing")

    args = parser.parse_args()

    os.makedirs("temp", exist_ok=True)
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)

    audio_path = "temp/audio.wav"
    ass_path = "temp/subtitles.ass"

    if not os.path.exists(args.input):
        print(f"❌ Error: '{args.input}' nahi mili!")
        return

    extract_audio(args.input, audio_path)
    generate_ass_subtitles(audio_path, ass_path, args.model, args.lang, args.style, args.words)
    burn_subtitles(args.input, ass_path, args.output)

    if args.clean:
        for path in (audio_path, ass_path):
            if os.path.exists(path):
                os.remove(path)
        print("🧹 Temp files cleaned up!")

if __name__ == "__main__":
    main()
# --- Accuracy & Performance Tuning Defaults ---
DEFAULT_BEAM_SIZE = 5
DEFAULT_VAD_FILTER = True
DEFAULT_NO_SPEECH_THRESHOLD = 0.6
DEFAULT_CONDITION_ON_PREV_TEXT = False

import re

def clean_subtitle_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text).strip()
    text = re.sub(r'\s+([.,!?])', r'\1', text)
    return text

LANGUAGE_PROMPTS = {
    'hi': 'Yeh ek Hindi aur Hinglish conversational video hai.',
    'en': 'This is a clear, well-punctuated English video transcript.',
    'gu': 'Aa ek Gujarati conversational video che.',
    'auto': 'Multilingual conversational subtitles with proper punctuation.',
}

def clamp_word_timing(start: float, end: float, min_duration: float = 0.12) -> tuple:
    if end - start < min_duration:
        end = start + min_duration
    return round(start, 2), round(end, 2)

def get_vertical_crop_filter(target_w: int = 1080, target_h: int = 1920) -> str:
    return f'crop=ih*9/16:ih,scale={target_w}:{target_h}'

KARAOKE_HIGHLIGHT = {
    'active_color': '&H0000FFFF&',
    'inactive_color': '&H00FFFFFF&',
    'pop_scale': 115,
}

def sanitize_filename(name: str) -> str:
    return re.sub(r'[^a-zA-Z0-9._-]', '_', name)
