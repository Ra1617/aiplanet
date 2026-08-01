# AI Math Mentor - Multimodal JEE Math Tutor

A production-grade multimodal AI math tutor that solves JEE-style math problems using a multi-agent architecture, RAG, and human-in-the-loop safeguards.

## Features

- **Multimodal Input**: Text, Image (OCR), and Audio (ASR/Whisper)
- **Multi-Agent Architecture**: 5 specialized agents (Parser, Router, Solver, Verifier, Explainer)
- **RAG Pipeline**: Retrieval-augmented generation with math knowledge base
- **Human-in-the-Loop**: Safeguards for low confidence and ambiguous inputs
- **Memory-Based Learning**: Stores and retrieves similar problems without retraining
- **Streamlit UI**: Interactive interface with agent traces and feedback

## Architecture

```
┌─────────────┐
│   Input     │ (Text/Image/Audio)
└──────┬──────┘
       │
┌──────▼─────────────────────────────────────────┐
│        Multimodal Input Handler                │
│  (OCR/ASR with confidence scoring)             │
└──────┬─────────────────────────────────────────┘
       │
┌──────▼─────────────────────────────────────────┐
│           ParserAgent                          │
│  (Clean text, detect ambiguity)                │
└──────┬─────────────────────────────────────────┘
       │
┌──────▼─────────────────────────────────────────┐
│        IntentRouterAgent                       │
│  (Classify problem type, select strategy)      │
└──────┬─────────────────────────────────────────┘
       │
┌──────▼─────────────────────────────────────────┐
│          SolverAgent                           │
│  (Solve using RAG + Python tools)              │
└──────┬─────────────────────────────────────────┘
       │
┌──────▼─────────────────────────────────────────┐
│         VerifierAgent                          │
│  (Check correctness, confidence)               │
└──────┬─────────────────────────────────────────┘
       │
┌──────▼─────────────────────────────────────────┐
│        ExplainerAgent                          │
│  (Generate step-by-step explanation)           │
└────────────────────────────────────────────────┘
```

## Setup

1. **Clone the repository**
```bash
git clone <repository-url>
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

4. **Install Tesseract OCR** (if using Tesseract)
- Windows: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
- macOS: `brew install tesseract`
- Linux: `sudo apt-get install tesseract-ocr`

5. **Configure environment**

   **Detailed instructions: See [SETUP_ENVIRONMENT.md](SETUP_ENVIRONMENT.md) for complete guide**
   
   Quick setup:
   ```bash
   # Create .env file (Windows PowerShell)
   New-Item -ItemType File -Name ".env"
   
   # Or manually create a file named .env in the project root
   ```
   
   Then add your OpenAI API key to `.env`:
   ```env
   OPENAI_API_KEY=sk-proj-your-api-key-here
   ```
   
   To get an API key:
   1. Go to [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
   2. Create a new secret key
   3. Copy and paste it into your `.env` file

6. **Initialize knowledge base**
```bash
python scripts/initialize_kb.py
```

## Running the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage

1. **Select Input Mode**: Choose Text, Image, or Audio
2. **Provide Input**: Enter text, upload image, or record/upload audio
3. **Review Extraction**: Check and edit OCR/ASR results if needed
4. **Solve**: Click "Solve Problem" to process
5. **Review Solution**: Check the step-by-step explanation
6. **Provide Feedback**: Mark as correct/incorrect to improve system

## Project Structure

```
aiplanet/
├── app.py                 # Streamlit entry point
├── agents/                # Agent implementations
│   ├── __init__.py
│   ├── base.py
│   ├── parser.py
│   ├── router.py
│   ├── solver.py
│   ├── verifier.py
│   └── explainer.py
├── multimodal/            # Input handlers
│   ├── __init__.py
│   ├── ocr.py
│   └── asr.py
├── rag/                   # RAG pipeline
│   ├── __init__.py
│   ├── knowledge_base.py
│   ├── embeddings.py
│   └── retrieval.py
├── memory/                # Memory layer
│   ├── __init__.py
│   └── store.py
├── hitl/                  # Human-in-the-loop
│   ├── __init__.py
│   └── triggers.py
├── utils/                 # Utilities
│   ├── __init__.py
│   └── config.py
├── knowledge_base/        # Math knowledge base files
├── data/                  # Data storage
│   └── memory.db         # SQLite database
└── scripts/              # Utility scripts
    └── initialize_kb.py
```

## Deployment

### Streamlit Cloud

1. Push code to GitHub
2. Connect repository to Streamlit Cloud
3. Set environment variables in Streamlit Cloud settings
4. Deploy!

### HuggingFace Spaces

1. Create a new Space
2. Upload code files
3. Set secrets (API keys) in Space settings
4. Deploy!

## Configuration

See `.env.example` for all configuration options.

## License

MIT License

