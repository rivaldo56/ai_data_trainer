# 🚀 Training Data Bot - Complete Setup Guide

**Production-ready AI Training Data Curation System with Gemini 2.5 Flash & Dynamic Web UI**

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Quick Start](#quick-start)
5. [Usage Examples](#usage-examples)
6. [Web UI Guide](#web-ui-guide)
7. [CLI Guide](#cli-guide)
8. [Troubleshooting](#troubleshooting)

---

## 🔧 Prerequisites

- **Python 3.10+** (required)
- **Google Gemini API Key** ([Get one here](https://makersuite.google.com/app/apikey))
- 4GB+ RAM recommended
- Internet connection for web scraping and AI API

---

## 📦 Installation

### Step 1: Clone or Navigate to Project

```bash
cd /home/rivaldo/codes/ai_data_training
```

### Step 2: Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- ✅ Google Generative AI (Gemini)
- ✅ Dash & Plotly (Web UI)
- ✅ PyMuPDF & pdfplumber (PDF processing)
- ✅ BeautifulSoup4 (Web scraping)
- ✅ Pydantic V2 (Data validation)
- ✅ Click & Rich (CLI)
- ✅ And 50+ other production dependencies

### Step 4: Download SpaCy Model (Optional, for advanced NLP)

```bash
python -m spacy download en_core_web_sm
```

---

## ⚙️ Configuration

### Step 1: Create Environment File

```bash
cp .env.example .env
```

### Step 2: Edit `.env` File

```bash
nano .env  # or use your favorite editor
```

### Step 3: Add Your Gemini API Key

```env
# REQUIRED: Get from https://makersuite.google.com/app/apikey
GEMINI_API_KEY=your_actual_api_key_here

# Optional: Adjust these as needed
DEFAULT_MODEL=gemini-2.0-flash-exp
TEMPERATURE=0.7
CHUNK_SIZE=1000
MIN_QUALITY_SCORE=0.7
```

### Step 4: Verify Configuration

```bash
python cli.py info
```

You should see:
```
╔════════════════════════════════════════╗
║   ℹ️ System Information                ║
╚════════════════════════════════════════╝
🔑 API Key: ✅ Configured
```

---

## 🚀 Quick Start

### Option 1: Web UI (Recommended)

```bash
python web_ui.py
```

Then open: **http://127.0.0.1:8050**

### Option 2: CLI

```bash
# Process a single document
python cli.py process document.pdf --output training_data.jsonl

# Process multiple documents
python cli.py process *.txt folder/ --task qa --task summarization

# Process with custom settings
python cli.py process data/ --output results.json --format json --chunk-size 1500
```

### Option 3: Python API

```python
import asyncio
from training_data_bot import TrainingDataBot, TaskType

async def main():
    async with TrainingDataBot() as bot:
        # Load documents
        docs = await bot.load_documents(["file.pdf", "https://example.com"])
        
        # Generate training data
        dataset = await bot.process_documents(
            documents=docs,
            task_types=[TaskType.QA, TaskType.SUMMARIZATION]
        )
        
        # Export
        await bot.export_dataset(dataset, "output.jsonl")
        
        # Get stats
        stats = bot.get_usage_stats()
        print(f"Generated {len(dataset)} examples using {stats['total_tokens']} tokens")

asyncio.run(main())
```

---

## 💡 Usage Examples

### Example 1: Create Study Guide from Textbook

```bash
python cli.py process biology_chapter.pdf \
    --output study_guide.jsonl \
    --task qa --task summarization \
    --quality-filter
```

### Example 2: Web Content to Training Data

```python
import asyncio
from training_data_bot import TrainingDataBot, TaskType

async def scrape_and_train():
    async with TrainingDataBot() as bot:
        # Load from multiple websites
        docs = await bot.load_documents([
            "https://en.wikipedia.org/wiki/Machine_learning",
            "https://en.wikipedia.org/wiki/Deep_learning"
        ])
        
        # Generate Q&A pairs
        dataset = await bot.process_documents(
            documents=docs,
            task_types=[TaskType.QA]
        )
        
        await bot.export_dataset(dataset, "ml_qa.jsonl")

asyncio.run(scrape_and_train())
```

### Example 3: Batch Processing Multiple Folders

```bash
# Process all PDFs in multiple folders
python cli.py process \
    research_papers/ \
    textbooks/ \
    articles/ \
    --output combined_dataset.jsonl \
    --task qa --task classification --task summarization
```

### Example 4: Custom Quality Threshold

```python
from training_data_bot.core.config import settings

# Set custom quality threshold
settings.min_quality_score = 0.85  # Higher quality (more filtering)
settings.temperature = 0.5  # More deterministic AI

# Then use bot normally
```

---

## 🌐 Web UI Guide

### Starting the Web UI

```bash
python web_ui.py
```

### Features

1. **📤 Upload Documents**
   - Drag & drop files (PDF, DOCX, TXT, MD, HTML, CSV, JSON)
   - Or enter URLs for web scraping

2. **⚙️ Configure Settings**
   - Adjust chunk size, temperature, quality threshold
   - Real-time configuration

3. **🎯 Select Tasks**
   - Choose from Q&A, Classification, Summarization
   - Multiple task types supported

4. **▶️ Process**
   - Start processing with one click
   - Real-time progress updates
   - Live log streaming

5. **📊 Visualize Results**
   - Task distribution pie chart
   - Quality score histogram
   - Token usage bar chart
   - Real-time statistics

6. **💾 Export**
   - Choose format: JSONL, JSON, or CSV
   - Custom filename
   - One-click export

### Web UI Screenshots

The dashboard includes:
- 📈 Real-time statistics (documents, examples, tokens, quality)
- 📊 Interactive Plotly charts
- 🎨 Beautiful Bootstrap UI
- 🔄 Auto-refreshing every 2 seconds

---

## 💻 CLI Guide

### Available Commands

```bash
# Show help
python cli.py --help

# Process documents
python cli.py process <sources> [options]

# Configure bot
python cli.py config [--api-key KEY]

# Analyze dataset
python cli.py analyze dataset.jsonl

# Launch web UI
python cli.py webui

# Run tests
python cli.py test

# Show system info
python cli.py info
```

### CLI Options for `process`

```
--output, -o          Output file path (default: training_data.jsonl)
--task, -t            Task types: qa, classification, summarization (multiple)
--format, -f          Output format: jsonl, json, csv
--quality-filter      Enable/disable quality filtering
--chunk-size          Text chunk size for processing
```

### Examples

```bash
# Basic usage
python cli.py process document.pdf

# Multiple tasks
python cli.py process file.txt --task qa --task summarization --task classification

# No quality filter (keep all examples)
python cli.py process data/ --no-quality-filter

# Custom format
python cli.py process *.pdf --format csv --output results.csv

# Large chunks
python cli.py process book.pdf --chunk-size 2000
```

---

## 🔍 Troubleshooting

### Issue: "No API key provided"

**Solution:**
```bash
# Check if .env file exists
ls -la .env

# If not, create it
cp .env.example .env

# Edit and add your API key
nano .env
```

### Issue: "Module not found"

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: Web UI won't start

**Solution:**
```bash
# Check if port 8050 is in use
lsof -i :8050

# Or use a different port
WEB_UI_PORT=8051 python web_ui.py
```

### Issue: PDF extraction fails

**Solution:**
```bash
# Reinstall PDF libraries
pip uninstall PyMuPDF pdfplumber -y
pip install PyMuPDF>=1.23.0 pdfplumber>=0.10.0
```

### Issue: "Rate limit exceeded"

**Solution:**
```env
# In .env, reduce calls per minute
CALLS_PER_MINUTE=30
```

### Issue: Low quality scores

**Solution:**
```env
# Adjust quality threshold
MIN_QUALITY_SCORE=0.6  # Lower threshold

# Or improve AI generation
TEMPERATURE=0.5  # More focused outputs
MAX_TOKENS=3000  # Longer responses
```

---

## 📚 Advanced Usage

### Custom Task Generator

```python
from training_data_bot.tasks import QAGenerator

class CustomQAGenerator(QAGenerator):
    def __init__(self):
        super().__init__()
        self.prompt_template = """Your custom prompt here..."""
    
    async def generate(self, text, ai_client, **kwargs):
        # Your custom logic
        return await super().generate(text, ai_client, **kwargs)
```

### Custom Quality Evaluator

```python
from training_data_bot.evaluation import QualityEvaluator

class StrictEvaluator(QualityEvaluator):
    def __init__(self):
        super().__init__(min_quality_score=0.9)
    
    def _check_relevance(self, example):
        # Your custom relevance check
        return super()._check_relevance(example)
```

### Batch Processing with Progress

```python
from rich.progress import Progress

async def batch_process(file_list):
    async with TrainingDataBot() as bot:
        with Progress() as progress:
            task = progress.add_task("Processing...", total=len(file_list))
            
            for file in file_list:
                docs = await bot.load_documents([file])
                dataset = await bot.process_documents(docs)
                await bot.export_dataset(dataset, f"output_{file}.jsonl")
                progress.advance(task)
```

---

## 🎓 Best Practices

1. **Start Small**: Test with 1-2 documents first
2. **Monitor Token Usage**: Check stats regularly to manage costs
3. **Quality First**: Use quality filtering for production datasets
4. **Chunk Size**: Adjust based on document type
   - Technical docs: 1500-2000
   - Articles: 1000-1500
   - Chat logs: 500-800
5. **Temperature**: 
   - 0.5-0.7 for factual content
   - 0.7-0.9 for creative content
6. **Backup Data**: Always keep original documents

---

## 📖 Additional Resources

- [Google Gemini Documentation](https://ai.google.dev/docs)
- [Dash Documentation](https://dash.plotly.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

---

## 🆘 Support

If you encounter issues:

1. Check logs in `./logs/` directory
2. Run `python cli.py info` for system diagnostics
3. Review error messages carefully
4. Check API quota limits

---

## 🎉 You're Ready!

Your Training Data Bot is now fully configured and ready to use!

**Quick Command to Get Started:**

```bash
# Test everything is working
python cli.py info

# Process a test document
python cli.py process example_usage.py --output test.jsonl

# Or launch the beautiful web UI
python web_ui.py
```

**Happy Training! 🚀🤖**
