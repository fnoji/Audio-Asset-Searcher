from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Audio Asset Manager Backend is running"}

from scanner import scan_directory
from fastapi.responses import FileResponse
import os

# Configuration (In a real app, this would be in a config file or env var)
# For prototype, we'll scan the current user's Music directory or a specific test dir
# Let's default to a "test_assets" folder in the project root for safety
TARGET_DIRECTORY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "test_assets")

import json

METADATA_FILE = "metadata.json"

def load_metadata():
    metadata_path = os.path.join(TARGET_DIRECTORY, METADATA_FILE)
    if os.path.exists(metadata_path):
        with open(metadata_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_metadata(metadata):
    metadata_path = os.path.join(TARGET_DIRECTORY, METADATA_FILE)
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

VOICE_DIR = os.path.join(TARGET_DIRECTORY, "voice")
SFX_DIR = os.path.join(TARGET_DIRECTORY, "sfx")

# Ensure subdirectories exist
if not os.path.exists(VOICE_DIR):
    os.makedirs(VOICE_DIR, exist_ok=True)
if not os.path.exists(SFX_DIR):
    os.makedirs(SFX_DIR, exist_ok=True)

@app.get("/files")
async def list_files():
    """List all audio files in voice and sfx directories with metadata."""
    files = []
    
    # Scan Voice Directory
    voice_files = scan_directory(VOICE_DIR)
    for f in voice_files:
        f["category"] = "voice"
        files.append(f)
        
    # Scan SFX Directory
    sfx_files = scan_directory(SFX_DIR)
    for f in sfx_files:
        f["category"] = "sfx"
        files.append(f)
    
    metadata = load_metadata()
    
    # Merge metadata into file list
    for file in files:
        # Use relative path as key to avoid collisions
        try:
            rel_path = os.path.relpath(file["path"], TARGET_DIRECTORY)
        except ValueError:
            rel_path = file["name"] # Fallback

        if rel_path in metadata:
            file["transcription"] = metadata[rel_path].get("transcription", "")
            file["sfx_tags"] = metadata[rel_path].get("sfx_tags", "")
            
    return files

@app.get("/audio")
async def get_audio(path: str):
    """Stream an audio file. Path must be absolute (for now)."""
    if not os.path.exists(path):
        return {"error": "File not found"}
    return FileResponse(path)

from transcriber import transcribe_audio
from sfx_analyzer import analyze_sfx

def get_metadata_key(path):
    try:
        return os.path.relpath(path, TARGET_DIRECTORY)
    except ValueError:
        return os.path.basename(path)

@app.post("/transcribe")
async def transcribe_endpoint(path: str):
    """Transcribe a single file and save to metadata."""
    if not os.path.exists(path):
        return {"error": "File not found"}

    print(f"Processing transcription for: {path}")
    text = transcribe_audio(path)
    
    key = get_metadata_key(path)
    metadata = load_metadata()
    if key not in metadata:
        metadata[key] = {}
    metadata[key]["transcription"] = text
    save_metadata(metadata)
    
    return {"text": text}

@app.post("/analyze_sfx")
async def analyze_sfx_endpoint(path: str):
    """Analyze SFX for a single file and save to metadata."""
    if not os.path.exists(path):
        return {"error": "File not found"}
    
    print(f"Processing SFX analysis for: {path}")
    tags = analyze_sfx(path)
    
    key = get_metadata_key(path)
    metadata = load_metadata()
    if key not in metadata:
        metadata[key] = {}
    metadata[key]["sfx_tags"] = tags
    save_metadata(metadata)
    
    return {"tags": tags}

@app.post("/transcribe_voices")
async def transcribe_voices_endpoint():
    """Transcribe all files in the VOICE directory."""
    print("Starting batch voice transcription...")
    files = scan_directory(VOICE_DIR)
    metadata = load_metadata()
    results = {}
    count = 0
    
    for file in files:
        full_path = file["path"]
        key = get_metadata_key(full_path)
        
        if key not in metadata:
            metadata[key] = {}
            
        if not metadata[key].get("transcription"):
            print(f"Batch Transcribing Voice: {file['name']}")
            try:
                metadata[key]["transcription"] = transcribe_audio(full_path)
                count += 1
                # Save periodically or after each to prevent data loss on crash
                save_metadata(metadata) 
            except Exception as e:
                print(f"Error transcribing {file['name']}: {e}")
            
        results[key] = metadata[key]
        
    print(f"Batch voice transcription complete. Processed {count} files.")
    return {"message": f"Voice transcription complete. Processed {count} files.", "results": results}

@app.post("/analyze_sfx_batch")
async def analyze_sfx_batch_endpoint():
    """Analyze all files in the SFX directory."""
    print("Starting batch SFX analysis...")
    files = scan_directory(SFX_DIR)
    metadata = load_metadata()
    results = {}
    count = 0
    
    for file in files:
        full_path = file["path"]
        key = get_metadata_key(full_path)
        
        if key not in metadata:
            metadata[key] = {}
            
        if not metadata[key].get("sfx_tags"):
            print(f"Batch Analyzing SFX: {file['name']}")
            try:
                metadata[key]["sfx_tags"] = analyze_sfx(full_path)
                count += 1
                save_metadata(metadata)
            except Exception as e:
                print(f"Error analyzing {file['name']}: {e}")
            
        results[key] = metadata[key]
        
    print(f"Batch SFX analysis complete. Processed {count} files.")
    return {"message": f"SFX analysis complete. Processed {count} files.", "results": results}
