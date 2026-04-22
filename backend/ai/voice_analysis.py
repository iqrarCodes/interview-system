import librosa
import numpy as np
import os
import subprocess

def analyze_voice_confidence(video_path):
    """
    Extract audio from video using ffmpeg, then analyze with librosa.
    Returns voice confidence score (0-100).
    """
    if not video_path or not os.path.exists(video_path):
        return 50

    # Temporary audio file
    audio_path = video_path.replace('.webm', '.wav').replace('.mp4', '.wav')
    
    # Use ffmpeg to extract audio (imageio_ffmpeg is already installed)
    try:
        # Find ffmpeg executable (provided by imageio_ffmpeg)
        import imageio_ffmpeg
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    except:
        ffmpeg_exe = 'ffmpeg'  # fallback to system PATH

    cmd = [ffmpeg_exe, '-i', video_path, '-acodec', 'pcm_s16le', '-ar', '16000', '-ac', '1', '-y', audio_path]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0 or not os.path.exists(audio_path):
        print("FFmpeg extraction failed:", result.stderr)
        return 50

    # Analyze with librosa
    try:
        y, sr = librosa.load(audio_path, sr=16000)
        duration = len(y) / sr
        if duration < 1.0:
            return 50

        # Speech rate (words per second approximation)
        onset_frames = librosa.onset.onset_detect(y=y, sr=sr, backtrack=True)
        word_count = len(onset_frames)
        rate = word_count / duration

        # Pitch stability
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
        pitch_values = pitches[magnitudes > np.median(magnitudes)]
        pitch_std = np.std(pitch_values) if len(pitch_values) else 30

        # Energy
        energy = librosa.feature.rms(y=y)[0]
        avg_energy = np.mean(energy)

        # Pauses (number of non‑silent segments)
        non_silent = librosa.effects.split(y, top_db=20)
        pause_count = len(non_silent)

        # Scoring
        score = 0
        if 2 <= rate <= 3:
            score += 30
        elif 1.5 <= rate < 2 or 3 < rate <= 4:
            score += 20
        else:
            score += 10

        if pitch_std < 20:
            score += 25
        elif pitch_std < 40:
            score += 15
        else:
            score += 5

        if avg_energy > 0.02:
            score += 25
        elif avg_energy > 0.01:
            score += 15
        else:
            score += 5

        if pause_count < 3:
            score += 20
        elif pause_count < 6:
            score += 10
        else:
            score += 5

        # Cleanup
        os.remove(audio_path)
        return min(100, max(0, score))
    except Exception as e:
        print(f"Voice analysis error: {e}")
        return 50