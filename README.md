# ReelCraft AI

ReelCraft AI is a professional desktop application for macOS (Apple Silicon optimized) that automates the video-to-reel creation process.

## Features
- **Smart Editing**: Automatically creates short-form videos from long content.
- **AI Powered**: Uses local LLMs (Phi-3) and Whisper for content understanding.
- **Native Performance**: Built with AVFoundation and Metal via PyObjC.
- **Modern UI**: Clean, dark-mode interface built with PyQt6.

## Installation

1. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application:
```bash
python main.py
```

## Project Structure
- `Core/`: Backend logic (Video processing, AI, Editing).
- `UI/`: PyQt6 widgets and windows.
- `Assets/`: Resources (B-roll, Music, etc.).
- `Models/`: AI models (Whisper, Phi-3).
- `Utilities/`: Helper scripts.
