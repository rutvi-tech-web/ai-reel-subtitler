# Auto-Subtitler & Reel Generator

An open-source, free-to-use Python automation tool that extracts audio from videos, transcribes it using **Faster-Whisper**, and burns subtitles directly onto the video using **FFmpeg**.

## Features
- Automatic audio extraction from `.mp4` videos
- Fast local AI transcription with Faster-Whisper (no paid API required)
- Automatic `.srt` subtitle generation and video burning

## Tech Stack
- **Python**
- **FFmpeg**
- **Faster-Whisper**

## Setup & Usage
1. Clone the repository:
   ```bash
   git clone [https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git](git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git)
   cd YOUR_REPO_NAME
## Recent Improvements
- Added Streamlit resource caching for faster Whisper model loading.
- Added tuning defaults for VAD filtering, beam size, and no-speech threshold.
- Updated .gitignore to exclude local media and cache directories.

## Upcoming Features
- 9:16 Vertical Auto-Crop toggle in Streamlit UI
- Dynamic Karaoke word-by-word highlight presets
- Direct .SRT export alongside burned-in MP4
