# Detailed Environment Setup Guide

This guide will walk you through setting up your environment for the AI Math Mentor application, including API keys and optional components.

## Step 2: Set Up Environment Variables

### Part A: Create the `.env` File

The `.env` file stores your configuration and API keys securely. It should **never** be committed to git (it's already in `.gitignore`).

#### Option 1: Manual Creation (Windows)

1. **Open a text editor** (Notepad, VS Code, or any text editor)

2. **Navigate to your project directory**
   - The file should be created in: `C:\Users\seeth\OneDrive\Desktop\aiplanet\`

3. **Create a new file named `.env`**
   - **Important**: The filename should be exactly `.env` (not `.env.txt` or `env.txt`)
   - In Windows Explorer, you may need to show file extensions first:
     - Go to View → Show → File name extensions
     - Create a new text file
     - Rename it to `.env` (Windows will warn you about changing the extension - click Yes)
   - Or use PowerShell:
     ```powershell
     cd C:\Users\seeth\OneDrive\Desktop\aiplanet
     New-Item -ItemType File -Name ".env"
     ```

4. **Open the `.env` file** in your text editor

#### Option 2: Copy from Template

1. **Check if `.env.example` exists** (it might be in the project)

2. **Copy it to `.env`**:
   ```powershell
   # In PowerShell, from project root:
   Copy-Item .env.example .env
   ```

   Or manually:
   - Create `.env` file
   - Copy the contents from `.env.example` if it exists
   - Or use the template below

### Part B: Get Your OpenAI API Key

#### Step 1: Sign Up / Log In to OpenAI

1. Go to [https://platform.openai.com/](https://platform.openai.com/)
2. Sign up for an account (if you don't have one) or log in
3. You'll need to provide payment information (OpenAI charges based on usage)

#### Step 2: Create an API Key

1. **Navigate to API Keys section**:
   - Click on your profile icon (top right)
   - Select "API keys" from the dropdown menu
   - Or go directly to: [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)

2. **Create a new API key**:
   - Click "+ Create new secret key" button
   - Give it a name (e.g., "Math Mentor App")
   - Click "Create secret key"

3. **Copy the API key immediately**:
   - ⚠️ **IMPORTANT**: You can only see the key once!
   - Copy it to your clipboard
   - Save it securely (password manager, etc.)

4. **Note the key format**:
   - It should look like: `sk-proj-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

#### Step 3: Add API Key to `.env` File

1. **Open your `.env` file** in a text editor

2. **Add your API key** using this format:
   ```env
   OPENAI_API_KEY=sk-proj-your-actual-api-key-here
   ```

   **Example** (DO NOT USE THIS - it's just an example format):
   ```env
   OPENAI_API_KEY=sk-proj-abc123def456ghi789jkl012mno345pqr678stu901vwx234yz
   ```

3. **Important Notes**:
   - No spaces around the `=` sign
   - No quotes around the key (unless specified)
   - The key should be on one line
   - Make sure there are no extra spaces or line breaks

4. **Save the file**

### Part C: Complete `.env` File Template

Here's a complete `.env` file with all configurable options. You can customize these values:

```env
# OpenAI API Configuration (REQUIRED)
OPENAI_API_KEY=sk-proj-your-api-key-here

# Optional: Configure which embedding model to use
EMBEDDING_MODEL=text-embedding-ada-002

# Optional: Configure which LLM to use (gpt-4-turbo-preview, gpt-4, gpt-3.5-turbo)
LLM_MODEL=gpt-4-turbo-preview

# OCR Configuration
OCR_ENGINE=tesseract  # Options: tesseract or easyocr
OCR_CONFIDENCE_THRESHOLD=0.7  # Trigger HITL if confidence below this

# ASR Configuration (Whisper model size)
ASR_MODEL=base  # Options: tiny, base, small, medium, large (larger = better accuracy, slower)
ASR_CONFIDENCE_THRESHOLD=0.7  # Trigger HITL if confidence below this

# RAG Configuration
RAG_TOP_K=5  # Number of knowledge chunks to retrieve
RAG_SIMILARITY_THRESHOLD=0.7  # Minimum similarity to include a chunk

# Verification Configuration
VERIFIER_CONFIDENCE_THRESHOLD=0.8  # Minimum confidence for solution verification

# Memory Configuration
MEMORY_SIMILARITY_THRESHOLD=0.8  # Minimum similarity to find similar past problems
```

**Minimum Required**: Just the `OPENAI_API_KEY` line - everything else has defaults!

### Part D: Verify Your Setup

1. **Check file location**:
   ```powershell
   # From project root
   Get-ChildItem .env
   ```
   Should show the `.env` file exists

2. **Verify it's not tracked by git**:
   ```powershell
   git status
   ```
   `.env` should NOT appear in the list (it's in `.gitignore`)

3. **Test the configuration** (optional):
   ```powershell
   python scripts/verify_setup.py
   ```
   This will check if your API key is set correctly

## Step 2 (Optional): Install Tesseract OCR

Tesseract OCR is needed for image-to-text conversion. This is **optional** - the app will work with text input even without it.

### For Windows:

#### Option 1: Using Installer (Recommended)

1. **Download Tesseract**:
   - Go to: [https://github.com/UB-Mannheim/tesseract/wiki](https://github.com/UB-Mannheim/tesseract/wiki)
   - Download the Windows installer (e.g., `tesseract-ocr-w64-setup-5.x.x.exe`)

2. **Run the installer**:
   - Double-click the downloaded `.exe` file
   - Follow the installation wizard
   - **Important**: Note the installation path (usually `C:\Program Files\Tesseract-OCR`)

3. **Add to PATH** (if not done automatically):
   - Right-click "This PC" → Properties
   - Click "Advanced system settings"
   - Click "Environment Variables"
   - Under "System variables", find "Path" and click "Edit"
   - Click "New" and add: `C:\Program Files\Tesseract-OCR`
   - Click OK on all dialogs

4. **Verify installation**:
   ```powershell
   tesseract --version
   ```
   Should show version information

#### Option 2: Using Chocolatey (If you have it)

```powershell
choco install tesseract
```

### For macOS:

```bash
brew install tesseract
```

### For Linux (Ubuntu/Debian):

```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

### Verify OCR Works:

After installation, you can test:

```python
import pytesseract
from PIL import Image
print("Tesseract path:", pytesseract.pytesseract.tesseract_cmd)
```

If you get an error about the tesseract path, you may need to set it manually:

```python
# In your code or before running the app
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

## Step 2 (Optional): Install FFmpeg (for Audio Processing)

FFmpeg is sometimes needed for audio file format conversion with Whisper.

### For Windows:

1. **Download FFmpeg**:
   - Go to: [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html)
   - Or use: [https://www.gyan.dev/ffmpeg/builds/](https://www.gyan.dev/ffmpeg/builds/)
   - Download the Windows build

2. **Extract and add to PATH**:
   - Extract to a folder (e.g., `C:\ffmpeg`)
   - Add `C:\ffmpeg\bin` to your system PATH (same process as Tesseract)

3. **Verify**:
   ```powershell
   ffmpeg -version
   ```

### For macOS:

```bash
brew install ffmpeg
```

### For Linux:

```bash
sudo apt-get install ffmpeg
```

## Troubleshooting

### Problem: `.env` file not being read

**Solutions**:
1. Make sure the file is named exactly `.env` (not `.env.txt`)
2. Make sure it's in the project root directory
3. Make sure `python-dotenv` is installed: `pip install python-dotenv`
4. Restart your terminal/IDE after creating the file

### Problem: "OPENAI_API_KEY not set" error

**Solutions**:
1. Check the `.env` file exists in the project root
2. Verify the key is on a single line with no extra spaces
3. Check the format: `OPENAI_API_KEY=sk-proj-...` (no quotes needed)
4. Restart the application/terminal

### Problem: Tesseract not found

**Solutions**:
1. Verify Tesseract is installed: `tesseract --version`
2. Check if it's in PATH: `where tesseract` (Windows) or `which tesseract` (Mac/Linux)
3. If not in PATH, add it or set manually in code:
   ```python
   import pytesseract
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

### Problem: API Key Invalid

**Solutions**:
1. Check you copied the entire key (starts with `sk-proj-` or `sk-`)
2. Verify the key hasn't been revoked on OpenAI's website
3. Make sure you have credits/quota on your OpenAI account
4. Check for any extra spaces or characters in the `.env` file

### Problem: Permission Denied

**Solutions**:
- Make sure you have write permissions in the project directory
- On Windows, you might need to run your terminal as Administrator for some installations

## Security Notes

⚠️ **IMPORTANT SECURITY REMINDERS**:

1. **Never commit `.env` to git** - It's already in `.gitignore`, but double-check!
2. **Never share your API key** - Anyone with your key can use your OpenAI credits
3. **Rotate keys periodically** - If you suspect a key is compromised, create a new one
4. **Use environment variables in production** - For deployed apps, use platform-specific secret management

## Quick Checklist

Before running the app, verify:

- [ ] `.env` file exists in project root
- [ ] `OPENAI_API_KEY` is set in `.env`
- [ ] API key is valid (tested on OpenAI website)
- [ ] (Optional) Tesseract OCR installed (for image input)
- [ ] (Optional) FFmpeg installed (for audio processing)
- [ ] All Python packages installed: `pip install -r requirements.txt`

## Next Steps

Once your environment is set up:

1. Run the verification script:
   ```powershell
   python scripts/verify_setup.py
   ```

2. If everything passes, start the app:
   ```powershell
   streamlit run app.py
   ```

3. The app will open in your browser automatically!

