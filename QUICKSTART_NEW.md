# 🚀 Quick Start Guide - Get Running in 5 Minutes!

## Step 1: Install Dependencies (2 minutes)

```bash
cd /home/rivaldo/codes/ai_data_training

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install everything
pip install -r requirements.txt
```

## Step 2: Configure API Key (1 minute)

```bash
# Copy example environment file
cp .env.example .env

# Edit and add your Gemini API key
nano .env
```

Add this line to `.env`:
```
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

Get your API key here: https://makersuite.google.com/app/apikey

## Step 3: Launch Web UI (30 seconds)

```bash
python web_ui.py
```

Then open your browser to: **http://127.0.0.1:8050**

## Step 4: Use the Dashboard (1 minute)

1. **Upload a document** (drag & drop or click to select)
2. **Select task types** (Q&A, Classification, Summarization)
3. **Click "Start Processing"**
4. **Watch real-time progress**
5. **Export your dataset**

Done! 🎉

---

## Alternative: Use CLI

```bash
# Process a single file
python cli.py process document.pdf --output training_data.jsonl

# Check the results
python cli.py analyze training_data.jsonl
```

---

## Alternative: Use Python API

Create `test.py`:

```python
import asyncio
from training_data_bot import TrainingDataBot, TaskType

async def main():
    async with TrainingDataBot() as bot:
        # Load a document
        docs = await bot.load_documents(["example_usage.py"])
        
        # Generate training data
        dataset = await bot.process_documents(
            documents=docs,
            task_types=[TaskType.QA, TaskType.SUMMARIZATION]
        )
        
        # Export
        await bot.export_dataset(dataset, "output.jsonl")
        
        print(f"✅ Generated {len(dataset)} examples!")

asyncio.run(main())
```

Run it:
```bash
python test.py
```

---

## Troubleshooting

### "No API key provided"
- Make sure `.env` file exists with `GEMINI_API_KEY=...`

### "Module not found"
- Activate venv: `source venv/bin/activate`
- Reinstall: `pip install -r requirements.txt`

### Web UI won't start
- Check port: `lsof -i :8050`
- Use different port: `WEB_UI_PORT=8051 python web_ui.py`

---

## What Next?

- **Read full guide:** `SETUP_GUIDE.md`
- **See implementation details:** `IMPLEMENTATION_SUMMARY.md`
- **Run tests:** `pytest tests/`
- **Explore examples:** Check `example_usage.py`

---

## Key Features

✅ **Google Gemini 2.5 Flash** - State-of-the-art AI  
✅ **Beautiful Web UI** - Dash + Plotly dashboard  
✅ **Multiple Formats** - PDF, DOCX, Web, TXT, MD  
✅ **Real-time Progress** - Live updates and stats  
✅ **Quality Control** - Automatic filtering  
✅ **Export Options** - JSONL, JSON, CSV  

---

**You're all set! Start creating training data! 🚀**
