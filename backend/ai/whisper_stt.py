import whisper

model = whisper.load_model("base")

def transcribe_audio(file_path):
    if not file_path or file_path == "dummy_audio.wav":
        return ""
    result = model.transcribe(file_path)
    return result["text"]