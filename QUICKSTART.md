# Quick Start Guide

## Prerequisites

- Python 3.8 or higher
- OpenAI API key
- (Optional) Tesseract OCR installed for image processing
- (Optional) FFmpeg for audio processing

## Installation

1. **Clone and navigate to the project**
   ```bash
   cd aiplanet
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Copy the example file
   cp .env.example .env
   
   # Edit .env and add your OpenAI API key
   # OPENAI_API_KEY=your_key_here
   ```

5. **Verify setup**
   ```bash
   python scripts/verify_setup.py
   ```

6. **Initialize knowledge base** (optional, will auto-create on first run)
   ```bash
   python scripts/initialize_kb.py
   ```

## Running the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage Examples

### Text Input
Simply type or paste your math problem in the text area and click "Solve Problem".

Example: `Solve for x: 2x² + 5x - 3 = 0`

### Image Input
1. Select "Image (OCR)" mode
2. Upload an image containing the math problem
3. Click "Extract Text from Image"
4. Review and edit the extracted text if needed
5. Click "Solve Problem"

### Audio Input
1. Select "Audio (ASR)" mode
2. Upload or record an audio file with the problem
3. Click "Transcribe Audio"
4. Review and edit the transcribed text if needed
5. Click "Solve Problem"

## Troubleshooting

### OCR/ASR not working
- For OCR: Install Tesseract OCR on your system
- For ASR: Whisper will download models automatically on first use

### Low confidence warnings
- The system will prompt you to review extracted text if confidence is low
- Always verify OCR/ASR results before solving

### API errors
- Verify your OpenAI API key is correct in `.env`
- Check your API quota and billing status

### Memory database errors
- The database will be created automatically on first run
- Delete `data/memory.db` to reset the memory store

