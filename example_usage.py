"""
Example Usage of Training Data Bot

This file shows various ways to use the Training Data Bot.
Run different examples to see how the bot works!
"""

import asyncio
from pathlib import Path
from training_data_bot import (
    TrainingDataBot,
    TaskType,
    ExportFormat,
    get_logger
)


# Set up logging
logger = get_logger("examples")


async def example_1_basic_usage():
    """
    Example 1: Basic Usage
    
    Load a single document and create training data.
    """
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Usage")
    print("="*60 + "\n")
    
    # Create the bot
    bot = TrainingDataBot()
    
    # Load a document (you'll need to provide an actual file)
    # documents = await bot.load_documents(["sample.txt"])
    
    # For demo purposes, we'll show the structure
    print("✅ Bot initialized successfully!")
    print(f"📊 Statistics: {bot.get_statistics()}")
    
    print("\n💡 To use with real files:")
    print('   documents = await bot.load_documents(["your_file.pdf"])')
    print('   dataset = await bot.process_documents(documents)')
    print('   await bot.export_dataset(dataset, "output.jsonl")')


async def example_2_multiple_documents():
    """
    Example 2: Loading Multiple Documents
    
    Load multiple documents from different sources.
    """
    print("\n" + "="*60)
    print("EXAMPLE 2: Multiple Documents")
    print("="*60 + "\n")
    
    bot = TrainingDataBot()
    
    # Example of loading multiple sources
    sources = [
        "document1.pdf",
        "notes.txt",
        "https://example.com/article",
        "data_folder/"
    ]
    
    print("📚 Would load documents from:")
    for source in sources:
        print(f"   - {source}")
    
    print("\n💡 Usage:")
    print('   documents = await bot.load_documents(sources)')
    print(f'   # This would load {len(sources)} different sources!')


async def example_3_custom_tasks():
    """
    Example 3: Custom Task Types
    
    Specify which types of training data to generate.
    """
    print("\n" + "="*60)
    print("EXAMPLE 3: Custom Task Types")
    print("="*60 + "\n")
    
    bot = TrainingDataBot()
    
    print("🎯 Available task types:")
    print(f"   - {TaskType.QA.value}: Generate question-answer pairs")
    print(f"   - {TaskType.CLASSIFICATION.value}: Categorize text")
    print(f"   - {TaskType.SUMMARIZATION.value}: Create summaries")
    
    print("\n💡 Usage:")
    print('   dataset = await bot.process_documents(')
    print('       documents=documents,')
    print('       task_types=[TaskType.QA, TaskType.SUMMARIZATION]')
    print('   )')


async def example_4_quality_control():
    """
    Example 4: Quality Control
    
    Evaluate dataset quality and get recommendations.
    """
    print("\n" + "="*60)
    print("EXAMPLE 4: Quality Control")
    print("="*60 + "\n")
    
    bot = TrainingDataBot()
    
    print("✅ Quality evaluation features:")
    print("   - Automatic quality scoring")
    print("   - Filter low-quality examples")
    print("   - Detailed quality reports")
    print("   - Improvement recommendations")
    
    print("\n💡 Usage:")
    print('   report = await bot.evaluate_dataset(dataset)')
    print('   print(f"Quality Score: {report.overall_score}")')
    print('   print(f"Passed: {report.passed}")')
    print('   print(f"Recommendations: {report.recommendations}")')


async def example_5_export_formats():
    """
    Example 5: Different Export Formats
    
    Export datasets in various formats.
    """
    print("\n" + "="*60)
    print("EXAMPLE 5: Export Formats")
    print("="*60 + "\n")
    
    bot = TrainingDataBot()
    
    print("📦 Available export formats:")
    print(f"   - {ExportFormat.JSONL.value}: JSON Lines (one JSON per line)")
    print(f"   - {ExportFormat.JSON.value}: Standard JSON")
    print(f"   - {ExportFormat.CSV.value}: Comma-separated values")
    
    print("\n💡 Usage:")
    print('   # Export as JSONL')
    print('   await bot.export_dataset(dataset, "output.jsonl", format=ExportFormat.JSONL)')
    print('')
    print('   # Export as JSON')
    print('   await bot.export_dataset(dataset, "output.json", format=ExportFormat.JSON)')
    print('')
    print('   # Export as CSV')
    print('   await bot.export_dataset(dataset, "output.csv", format=ExportFormat.CSV)')


async def example_6_context_manager():
    """
    Example 6: Using Context Manager
    
    Automatic cleanup with context manager.
    """
    print("\n" + "="*60)
    print("EXAMPLE 6: Context Manager (Auto-Cleanup)")
    print("="*60 + "\n")
    
    print("🧹 Using context manager for automatic cleanup:")
    print("")
    print("   async with TrainingDataBot() as bot:")
    print("       documents = await bot.load_documents(['file.pdf'])")
    print("       dataset = await bot.process_documents(documents)")
    print("       await bot.export_dataset(dataset, 'output.jsonl')")
    print("   # Bot automatically cleans up here!")
    print("")
    print("✅ Benefits:")
    print("   - Automatic resource cleanup")
    print("   - No memory leaks")
    print("   - Cleaner code")


async def example_7_quick_process():
    """
    Example 7: Quick Process
    
    One-line processing for simple use cases.
    """
    print("\n" + "="*60)
    print("EXAMPLE 7: Quick Process (One-Liner)")
    print("="*60 + "\n")
    
    bot = TrainingDataBot()
    
    print("⚡ Quick process - load, process, and export in one call:")
    print("")
    print("   dataset = await bot.quick_process(")
    print("       source='my_document.pdf',")
    print("       output_path='training_data.jsonl'")
    print("   )")
    print("")
    print("✅ Perfect for:")
    print("   - Simple use cases")
    print("   - Quick prototyping")
    print("   - Single document processing")


async def example_8_statistics():
    """
    Example 8: Getting Statistics
    
    Track your bot's work with statistics.
    """
    print("\n" + "="*60)
    print("EXAMPLE 8: Statistics and Monitoring")
    print("="*60 + "\n")
    
    bot = TrainingDataBot()
    
    stats = bot.get_statistics()
    
    print("📊 Available statistics:")
    print(f"   Documents: {stats['documents']}")
    print(f"   Datasets: {stats['datasets']}")
    print(f"   Jobs: {stats['jobs']}")
    
    print("\n💡 Usage:")
    print('   stats = bot.get_statistics()')
    print('   print(f"Total documents: {stats[\'documents\'][\'total\']}")')
    print('   print(f"Total examples: {stats[\'datasets\'][\'total_examples\']}")')


async def example_9_real_world_scenario():
    """
    Example 9: Real-World Scenario
    
    Complete workflow for a real project.
    """
    print("\n" + "="*60)
    print("EXAMPLE 9: Real-World Scenario")
    print("="*60 + "\n")
    
    print("🎯 Scenario: Creating a study guide from textbooks")
    print("")
    print("async def create_study_guide():")
    print("    async with TrainingDataBot() as bot:")
    print("        # Step 1: Load textbook chapters")
    print("        documents = await bot.load_documents([")
    print("            'chapter1.pdf',")
    print("            'chapter2.pdf',")
    print("            'chapter3.pdf'")
    print("        ])")
    print("")
    print("        # Step 2: Generate Q&A and summaries")
    print("        dataset = await bot.process_documents(")
    print("            documents=documents,")
    print("            task_types=[TaskType.QA, TaskType.SUMMARIZATION],")
    print("            quality_filter=True")
    print("        )")
    print("")
    print("        # Step 3: Check quality")
    print("        report = await bot.evaluate_dataset(dataset)")
    print("        print(f'Quality: {report.overall_score:.2f}')")
    print("")
    print("        # Step 4: Export if quality is good")
    print("        if report.passed:")
    print("            await bot.export_dataset(")
    print("                dataset,")
    print("                'study_guide.jsonl',")
    print("                format=ExportFormat.JSONL")
    print("            )")
    print("            print('✅ Study guide created!')")
    print("        else:")
    print("            print('⚠️ Quality too low, review source documents')")


async def main():
    """
    Run all examples.
    """
    print("\n" + "="*60)
    print("🤖 TRAINING DATA BOT - EXAMPLE USAGE")
    print("="*60)
    
    examples = [
        example_1_basic_usage,
        example_2_multiple_documents,
        example_3_custom_tasks,
        example_4_quality_control,
        example_5_export_formats,
        example_6_context_manager,
        example_7_quick_process,
        example_8_statistics,
        example_9_real_world_scenario,
    ]
    
    for example in examples:
        try:
            await example()
            await asyncio.sleep(0.5)  # Small delay for readability
        except Exception as e:
            logger.error(f"Error in {example.__name__}: {e}")
    
    print("\n" + "="*60)
    print("✅ All examples completed!")
    print("="*60 + "\n")
    
    print("📚 Next steps:")
    print("   1. Create some sample documents (PDF, TXT, etc.)")
    print("   2. Modify the examples to use your documents")
    print("   3. Run the bot and see the results!")
    print("   4. Check the output files")
    print("")
    print("💡 For more information, see README.md")


if __name__ == "__main__":
    # Run all examples
    asyncio.run(main())
