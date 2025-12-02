import os

SUPPORTED_EXTENSIONS = {".wav", ".mp3", ".ogg", ".flac", ".m4a"}

def scan_directory(directory: str):
    """
    Recursively scans the directory for audio files.
    Returns a list of dictionaries containing file info.
    """
    audio_files = []
    
    if not os.path.exists(directory):
        return audio_files

    for root, _, files in os.walk(directory):
        for filename in files:
            ext = os.path.splitext(filename)[1].lower()
            if ext in SUPPORTED_EXTENSIONS:
                full_path = os.path.join(root, filename)
                # Create a relative path for display if needed, or just use filename
                # For now, let's keep name as filename, but maybe add a 'folder' field?
                # Or just append the relative path to the name?
                # Let's keep it simple: name is filename, path is full path.
                
                audio_files.append({
                    "name": filename,
                    "path": full_path,
                    "folder": os.path.basename(root) # Add folder name for context
                })
                
    return audio_files
