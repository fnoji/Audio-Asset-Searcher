import os

try:
    from faster_whisper import WhisperModel
    # Using large-v3 model with faster-whisper for GPU acceleration
    # This is significantly faster and more memory efficient than original whisper
    print("Loading faster-whisper model (large-v3)...")
    # device="cuda" forces GPU usage. compute_type="float16" is standard for GPU.
    model = WhisperModel("large-v3", device="cuda", compute_type="float16")
    HAS_WHISPER = True
except ImportError:
    print("faster-whisper not found. Please install it.")
    HAS_WHISPER = False
    model = None
except Exception as e:
    print(f"Failed to load faster-whisper model: {e}")
    print("Falling back to CPU if possible (or check CUDA installation)")
    try:
        model = WhisperModel("large-v3", device="cpu", compute_type="int8")
        HAS_WHISPER = True
    except:
        HAS_WHISPER = False
        model = None

def transcribe_audio(file_path: str) -> str:
    """
    Transcribes the given audio file using faster-whisper.
    Returns the transcribed text.
    """
    if not os.path.exists(file_path):
        return "Error: File not found."

    if not HAS_WHISPER:
        return "Error: 'faster-whisper' not installed or failed to load."

    try:
        print(f"Transcribing file: {file_path}")
        
        # Transcribe
        # language='ja' for Japanese
        print(f"Transcribing {file_path} in Japanese (faster-whisper large-v3)...")
        segments, info = model.transcribe(file_path, language="ja", beam_size=5)
        
        # faster-whisper returns a generator, so we iterate to get the text
        text = "".join([segment.text for segment in segments])
        
        print(f"Transcription result: {text}")
        return text
    except Exception as e:
        print(f"Transcription error: {e}")
        return f"Error during transcription: {str(e)}"
