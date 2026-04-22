import whisper

print("Loading model...")
model = whisper.load_model("base")

print("Transcribing...")
result = model.transcribe("test.mp4")  # put any audio file here

print("Result:")
print(result["text"])