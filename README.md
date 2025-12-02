# AI Audio Asset Manager

AI-powered tool to manage, transcribe, and analyze audio assets for game development.
This tool helps you organize your voice lines and sound effects (SFX) by automatically generating metadata using state-of-the-art AI models.

## Features

- **Voice Transcription**: Automatically transcribe voice assets using **faster-whisper** (large-v3 model) with GPU acceleration.
- **SFX Analysis**: Classify sound effects using **CLAP** (laion/clap-htsat-fused) with game-dev specific tags (e.g., "footsteps on wood", "sci-fi weapon").
- **Smart Search**: Search files by filename, transcribed text, or AI-detected sound content.
- **Confidence Sorting**: Sort SFX results by AI confidence score to find the best matches.
- **Modern UI**: Dark mode, card-based layout, and responsive design.

## Prerequisites

- **Windows 10/11**
- **Python 3.10+** (Recommended: 3.10 or 3.11)
- **Node.js 16+**
- **NVIDIA GPU** (Recommended for fast transcription/analysis) with CUDA installed.

## Installation

### 1. Clone the repository
```bash
git clone <repository-url>
cd audio_asset_manager
```

### 2. Backend Setup
The backend uses `uv` for fast package management (automatically handled by the script).

1.  Navigate to the `backend` folder.
2.  Run **`start_backend.bat`**.
    *   This script will create a virtual environment, install all dependencies (including PyTorch with CUDA support), and start the server.
    *   **Note**: The first run will download large AI models (several GB). Please wait until you see `Uvicorn running on http://127.0.0.1:8000`.

### 3. Frontend Setup
1.  Open a new terminal.
2.  Navigate to the `frontend` folder.
3.  Install dependencies:
    ```bash
    npm install
    ```

## Usage

### 1. Start the Application
1.  Run `backend/start_backend.bat` to start the API server.
2.  In the `frontend` directory, run:
    ```bash
    npm run dev
    ```
3.  Open the URL shown (usually `http://localhost:5173`) in your browser.

### 2. Prepare Assets
*   Place your audio files (`.wav`, `.mp3`, `.ogg`) in the **`test_assets`** folder in the project root.
*   Create subfolders `voice` and `sfx` inside `test_assets` to organize them automatically (optional but recommended).
    *   `test_assets/voice/`: For voice lines (transcription target).
    *   `test_assets/sfx/`: For sound effects (analysis target).

### 3. Analyze Assets
*   **Voice Assets**: Switch to the "Voice Assets" tab and click **"Transcribe All Voices"**. The AI will generate text for each file.
*   **SFX Assets**: Switch to the "SFX Assets" tab and click **"Analyze All SFX"**. The AI will tag your sound effects.

### 4. Search & Sort
*   Type in the search bar to filter files.
*   You can search by:
    *   File name
    *   Transcribed text (e.g., "hello")
    *   Sound content (e.g., "explosion", "footsteps")
*   In the SFX tab, use the **"Confidence"** button to sort results by how confident the AI is about the match.

## Troubleshooting

### "Uvicorn not found" or Python errors
*   Ensure you are running `start_backend.bat` from the `backend` directory.
*   Try deleting the `.venv` folder in `backend` and running the script again.

### Slow Performance
*   Ensure you have an NVIDIA GPU and CUDA drivers installed.
*   The tool is configured to use `cuda` by default. If no GPU is found, it may fall back to CPU, which is significantly slower.

## License
[MIT License]
