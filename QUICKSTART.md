# Quick Start Guide 🚀

Get up and running with Training Data Bot in 5 minutes!

## Step 1: Verify Installation

```bash
cd /home/rivaldo/codes/ai_data_training
ls training_data_bot/
```

You should see all the module files.

## Step 2: Run the Examples

```bash
python example_usage.py
```

This will show you 9 different usage examples!

## Step 3: Try Your First Bot

Create a file called `my_first_bot.py`:

```python
import asyncio
from training_data_bot import TrainingDataBot

async def main():
    # Create your bot
    print("🤖 Creating Training Data Bot...")
    bot = TrainingDataBot()
    
    # Check statistics
    stats = bot.get_statistics()
    print(f"📊 Bot Statistics: {stats}")
    
    print("✅ Bot is ready to use!")
    print("\n💡 Next steps:")
    print("   1. Add some documents to process")
    print("   2. Call bot.load_documents(['your_file.pdf'])")
    print("   3. Process and export!")

if __name__ == "__main__":
    asyncio.run(main())
```

Run it:
```bash
python my_first_bot.py
```

## Step 4: Process a Real Document

When you have a document to process:

```python
import asyncio
from training_data_bot import TrainingDataBot, TaskType

async def process_document():
    async with TrainingDataBot() as bot:
        # Load your document
        documents = await bot.load_documents(["your_document.pdf"])
        
        # Process it
        dataset = await bot.process_documents(
            documents=documents,
            task_types=[TaskType.QA, TaskType.SUMMARIZATION]
        )
        
        # Export results
        await bot.export_dataset(dataset, "training_data.jsonl")
        
        print(f"✅ Created {len(dataset)} training examples!")

asyncio.run(process_document())
```

## Step 5: Explore the Code

### Key Files to Read:
1. **`training_data_bot/__init__.py`** - See what's available
2. **`training_data_bot/bot.py`** - Main bot class
3. **`training_data_bot/models.py`** - Data structures
4. **`example_usage.py`** - Usage examples

### Key Concepts:
- **Async/Await**: All operations are asynchronous
- **Context Managers**: Use `async with` for automatic cleanup
- **Type Hints**: Everything is properly typed
- **Error Handling**: Comprehensive exception system

## Common Use Cases

### Use Case 1: Create Study Guide
```python
async def study_guide():
    bot = TrainingDataBot()
    docs = await bot.load_documents(["textbook_chapter.pdf"])
    dataset = await bot.process_documents(docs, task_types=[TaskType.QA])
    await bot.export_dataset(dataset, "study_guide.jsonl")
```

### Use Case 2: Process Multiple Files
```python
async def batch_process():
    bot = TrainingDataBot()
    docs = await bot.load_documents(["file1.pdf", "file2.txt", "file3.docx"])
    dataset = await bot.process_documents(docs)
    await bot.export_dataset(dataset, "batch_output.jsonl")
```

### Use Case 3: Quick One-Liner
```python
async def quick():
    bot = TrainingDataBot()
    await bot.quick_process("input.pdf", "output.jsonl")
```

## Troubleshooting

### Import Error?
Make sure you're in the right directory:
```bash
cd /home/rivaldo/codes/ai_data_training
python -c "import training_data_bot; print('✅ Import successful!')"
```

### Need Dependencies?
```bash
pip install -r requirements.txt
```

### Want to See Logs?
The bot automatically logs to console with colors!

## Next Steps

1. ✅ Read `README.md` for full documentation
2. ✅ Check `PROJECT_SUMMARY.md` for architecture overview
3. ✅ Explore `example_usage.py` for more examples
4. ✅ Start building your own applications!

## Need Help?

- Check the docstrings: `help(TrainingDataBot)`
- Read the source code (it's well-commented!)
- Review the examples

## Happy Coding! 🎉

Remember: This is an educational project. The structure is complete, but some implementations are placeholders ready for you to integrate real libraries (PDF extraction, AI APIs, etc.).

---

**You're all set! Start creating amazing training data! 🚀**
