import os
import subprocess
from faster_whisper import WhisperModel

# --- SETTINGS (Paths) ---
VIDEO_PATH = "input/test.mp4"          # Tumhari original video
AUDIO_PATH = "temp/audio.wav"          # Alag ki hui audio yahan save hogi
SRT_PATH = "temp/subtitles.srt"        # Generated subtitles yahan save honge
OUTPUT_VIDEO = "output/final_video.mp4" # Final subtitle wali video

# Helper function: Seconds ko SRT time format (HH:MM:SS,mmm) mein badalne ke liye
def format_timestamp(seconds):
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"

# --- STEP 1: Video se Audio Alag Karna ---
def extract_audio(video_path, audio_path):
    print("1/3 -> Video se audio nikal rahe hain...")
    command = [
        "ffmpeg", "-y", "-i", video_path,
        "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
        audio_path
    ]
    subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print("✅ Audio extract ho gayi!")

# --- STEP 2: AI se Subtitles (.srt) Banana ---
def generate_subtitles(audio_path, srt_path):
    print("2/3 -> AI model load ho raha hai aur audio sun raha hai (Pehli baar 1-2 min lag sakte hain)...")
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio_path, beam_size=5)
    print(f"Detected Language: {info.language}")

    with open(srt_path, "w", encoding="utf-8") as f:
        for i, segment in enumerate(segments, start=1):
            start_time = format_timestamp(segment.start)
            end_time = format_timestamp(segment.end)
            text = segment.text.strip()
            f.write(f"{i}\n{start_time} --> {end_time}\n{text}\n\n")
            print(f"[{start_time} -> {end_time}] {text}")
            
    print(f"✅ Subtitles save ho gaye: {srt_path}")

# --- STEP 3: Subtitles ko Video par Burn (Chipka) Dena ---
def burn_subtitles(video_path, srt_path, output_path):
    print("3/3 -> Video par subtitles lagaye ja rahe hain...")
    srt_fixed_path = srt_path.replace("\\", "/")
    command = [
        "ffmpeg", "-y", "-i", video_path,
        "-vf", f"subtitles={srt_fixed_path}",
        "-c:a", "copy",
        output_path
    ]
    subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print(f"🎉 BOOM! Tumhari video ready hai: {output_path}")

# --- MAIN PROGRAM ---
if __name__ == "__main__":
    os.makedirs("temp", exist_ok=True)
    os.makedirs("output", exist_ok=True)

    if not os.path.exists(VIDEO_PATH):
        print(f"❌ Error: '{VIDEO_PATH}' nahi mili! Pehle 'input' folder mein test.mp4 daalo.")
    else:
        extract_audio(VIDEO_PATH, AUDIO_PATH)
        generate_subtitles(AUDIO_PATH, SRT_PATH)
        burn_subtitles(VIDEO_PATH, SRT_PATH, OUTPUT_VIDEO)