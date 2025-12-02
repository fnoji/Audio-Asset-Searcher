@echo off
cd /d "%~dp0"
echo Starting Audio Asset Manager Backend...
echo Ensuring dependencies...
call .venv\Scripts\activate
uv pip install fastapi uvicorn python-multipart openai-whisper torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
uv pip install faster-whisper transformers librosa scipy
uvicorn main:app --reload
pause
