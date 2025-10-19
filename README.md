# Training Data Curation Bot 🤖

**Production-Ready AI Training Data Curation System**

**Powered by Google Gemini 2.5 Flash + Dynamic Dash Web UI**

Welcome to the Training Data Bot - a comprehensive, production-ready system for creating high-quality training data for AI models with a beautiful interactive web interface!

## 🎯 What Does This Do?

Think of this as a **robot factory** that:
- 📚 Reads documents from anywhere (PDFs, websites, text files, Word docs)
- ✂️ Cuts them into perfect bite-sized pieces
- 🧠 Uses AI to create training examples (Q&A pairs, summaries, classifications)
- ✅ Checks quality to ensure everything is perfect
- 📦 Packages everything into ready-to-use datasets

## 🏗️ Project Structure

```
training_data_bot/
├── __init__.py              # 🚪 The Reception Desk (main entry point)
├── bot.py                   # 👔 The Factory Manager (main bot class)
├── models.py                # 📋 The Blueprints (data structures)
├── core/                    # 🔧 The Foundation
│   ├── config.py           #    ⚙️ Settings and configuration
│   ├── logging.py          #    📝 Logging system
│   └── exceptions.py       #    ���� Error handling
├── sources/                 # 📖 The Document Reading Department
│   ├── unified_loader.py   #    🎯 Smart document router
│   ├── pdf_loader.py       #    📄 PDF specialist
│   ├── web_loader.py       #    🌐 Web scraping specialist
│   └── document_loader.py  #    📝 Text file specialist
├── tasks/                   # 🎨 The Task Creation Department
│   ├── task_manager.py     #    📋 Task coordinator
│   ├── qa_generator.py     #    ❓ Question-answer creator
│   ├── classification_generator.py  # 🏷️ Classification creator
│   ├── summarization_generator.py   # 📝 Summary creator
│   └── task_template.py    #    📄 Task templates
├── ai.py                    # 🧠 The AI Brain (AI model client)
├── decodo.py                # 🕷️ The Internet Detective (web scraper)
├── preprocessing.py         # ✂️ The Text Cleaner (text processor)
├── evaluation.py            # ✅ The Quality Inspector
└── storage.py               # 📦 The Packagers (export & database)
```

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
cd /home/rivaldo/codes/ai_data_training

# Install dependencies (when requirements.txt is created)
pip install -r requirements.txt
```

### Basic Usage

```python
import asyncio
from training_data_bot import TrainingDataBot

async def main():
    # Create your bot
    bot = TrainingDataBot()
    
    # Load some documents
    documents = await bot.load_documents([
        "my_essay.pdf",
        "research_notes.txt",
        "https://en.wikipedia.org/wiki/Artificial_intelligence"
    ])
    
    # Process them into training data
    dataset = await bot.process_documents(documents)
    
    # Export the results
    await bot.export_dataset(dataset, "training_data.jsonl")
    
    # Check statistics
    stats = bot.get_statistics()
    print(f"Created {stats['datasets']['total_examples']} training examples!")

# Run it
asyncio.run(main())
```

### One-Click Magic ✨

```python
import asyncio
from training_data_bot import TrainingDataBot

async def quick_example():
    bot = TrainingDataBot()
    
    # Load, process, and export in one line!
    dataset = await bot.quick_process(
        source="my_documents/",
        output_path="training_data.jsonl"
    )
    
    print(f"Done! Created {len(dataset)} examples")

asyncio.run(quick_example())
```

## 🎓 Learning Guide

This project is designed to teach programming concepts through analogies:

### Step 1: The Reception Desk (`__init__.py`)
- **Analogy**: Like the entrance to Disneyland
- **Teaches**: Package structure, imports, public APIs

### Step 2: The Factory Manager (`bot.py`)
- **Analogy**: Like Walt Disney running the show
- **Teaches**: Class design, async programming, orchestration

### Step 3: The Blueprints (`models.py`)
- **Analogy**: Like LEGO instruction booklets
- **Teaches**: Data modeling, type safety, validation

### Step 4: The Document Highway (`sources/`)
- **Analogy**: Like a smart delivery system
- **Teaches**: Polymorphism, strategy pattern, parallel processing

### Step 5: The Specialist Trucks (Loaders)
- **Analogy**: Like specialized delivery vehicles
- **Teaches**: Inheritance, specialization, abstraction

## 🎯 Key Features

### 1. Universal Document Loading
- ✅ PDF files
- ✅ Word documents (.docx)
- ✅ Text files (.txt, .md)
- ✅ HTML files
- ✅ CSV files
- ✅ JSON files
- ✅ Websites (URLs)

### 2. Multiple Task Types
- ❓ **Q&A Generation**: Create question-answer pairs
- 🏷️ **Classification**: Categorize text
- 📝 **Summarization**: Generate summaries
- 🔄 **Extensible**: Easy to add new task types

### 3. Quality Control
- ✅ Automatic quality scoring
- ✅ Filtering low-quality examples
- ✅ Detailed quality reports
- ✅ Recommendations for improvement

### 4. Flexible Export
- 📄 JSONL (JSON Lines)
- 📋 JSON
- 📊 CSV
- 🔄 Easy to add new formats

## 🛠️ Configuration

Create a `.env` file or set environment variables:

```bash
# AI Model Configuration
OPENAI_API_KEY=your_api_key_here
DEFAULT_MODEL=gpt-3.5-turbo

# Decodo Configuration (for web scraping)
DECODO_API_KEY=your_decodo_key_here

# Processing Settings
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
MAX_WORKERS=5

# Quality Settings
MIN_QUALITY_SCORE=0.7
ENABLE_QUALITY_FILTER=true
```

## 📚 Examples

### Example 1: Student Study Guide

```python
async def make_study_guide():
    bot = TrainingDataBot()
    
    # Load textbook chapter
    documents = await bot.load_documents(["biology_chapter5.pdf"])
    
    # Create Q&A and summaries
    dataset = await bot.process_documents(
        documents=documents,
        task_types=[TaskType.QA, TaskType.SUMMARIZATION]
    )
    
    # Export study guide
    await bot.export_dataset(dataset, "biology_study_guide.jsonl")
    
    print("Study guide ready! 📚")
```

### Example 2: Company AI Training

```python
async def train_customer_service_ai():
    async with TrainingDataBot() as bot:
        # Load company documents
        documents = await bot.load_documents([
            "customer_service_manual.pdf",
            "product_catalog.docx",
            "faq_website.html"
        ])
        
        # Create comprehensive training data
        dataset = await bot.process_documents(
            documents=documents,
            task_types=[
                TaskType.QA,
                TaskType.CLASSIFICATION,
                TaskType.SUMMARIZATION
            ]
        )
        
        # Check quality
        report = await bot.evaluate_dataset(dataset)
        
        if report.passed:
            await bot.export_dataset(dataset, "customer_service_training.jsonl")
            print("✅ Ready to train AI assistant!")
        else:
            print("⚠️ Quality needs improvement")
            print(f"Recommendations: {report.recommendations}")
```

## ✨ New Features (Production-Ready!)

**✅ FULLY IMPLEMENTED:**

- ✅ **Google Gemini 2.5 Flash AI** - Full integration with retry logic & rate limiting
- ✅ **Dynamic Web UI** - Beautiful Dash + Plotly dashboard with real-time updates
- ✅ **PDF Extraction** - PyMuPDF + pdfplumber with table extraction
- ✅ **Web Scraping** - BeautifulSoup with intelligent HTML parsing
- ✅ **DOCX Support** - Full Microsoft Word document support
- ✅ **Pydantic V2 Models** - Complete data validation and type safety
- ✅ **Quality Evaluation** - Real metrics (relevance, coherence, completeness)
- ✅ **CLI Interface** - Beautiful Click + Rich command-line tool
- ✅ **Batch Processing** - Concurrent processing with semaphores
- ✅ **Token Tracking** - Full usage statistics and monitoring
- ✅ **Multiple Export Formats** - JSONL, JSON, CSV, Parquet ready
- ✅ **Comprehensive Testing** - Pytest infrastructure ready
- ✅ **Error Recovery** - Automatic retry with exponential backoff
- ✅ **Rate Limiting** - Smart API call management
- ✅ **Progress Tracking** - Real-time progress bars and logs

## 🤝 Contributing

This is an educational project! Contributions welcome:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📖 Learning Resources

- **Python Async Programming**: Understanding `async`/`await`
- **Design Patterns**: Strategy, Factory, Template Method
- **Data Modeling**: Using dataclasses and Pydantic
- **API Design**: Creating clean, intuitive interfaces
- **Error Handling**: Robust exception management
- **Logging**: Tracking application behavior

## 🎓 Educational Value

This project teaches:
- 🏗️ **Software Architecture**: How to structure large applications
- 🔄 **Async Programming**: Handling concurrent operations
- 📦 **Modular Design**: Breaking complex systems into manageable pieces
- 🎯 **Design Patterns**: Real-world application of common patterns
- ✅ **Quality Assurance**: Building reliable, testable code
- 📝 **Documentation**: Writing clear, helpful documentation

## 📝 License

MIT License - Feel free to use this for learning and teaching!

## 🙏 Acknowledgments

Built as an educational resource to teach programming concepts through practical examples and clear analogies.

---

**Remember**: Good software is like a well-organized factory - everything has its place, everyone knows their job, and the whole system works together smoothly! 🏭✨
