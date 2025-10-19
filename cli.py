"""
Training Data Bot - Command Line Interface

A beautiful CLI for the Training Data Bot using Click and Rich.
"""

import asyncio
import sys
from pathlib import Path
from typing import List, Optional

import click
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.panel import Panel
from rich import print as rprint

from training_data_bot import TrainingDataBot, TaskType, ExportFormat
from training_data_bot.core.config import settings

console = Console()


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """
    🤖 Training Data Bot - AI Training Data Curation CLI
    
    Generate high-quality training data for AI models using Google Gemini 2.5 Flash.
    """
    pass


@cli.command()
@click.argument('sources', nargs=-1, type=click.Path(exists=True))
@click.option('--output', '-o', default='training_data.jsonl', help='Output file path')
@click.option('--task', '-t', 'tasks', multiple=True, 
              type=click.Choice(['qa', 'classification', 'summarization']),
              default=['qa', 'summarization'],
              help='Task types to generate')
@click.option('--format', '-f', 'output_format',
              type=click.Choice(['jsonl', 'json', 'csv']),
              default='jsonl',
              help='Output format')
@click.option('--quality-filter/--no-quality-filter', default=True,
              help='Enable quality filtering')
@click.option('--chunk-size', type=int, default=None,
              help='Text chunk size for processing')
def process(sources, output, tasks, output_format, quality_filter, chunk_size):
    """
    Process documents and generate training data.
    
    Examples:
    
        cli.py process document.pdf --output data.jsonl
        
        cli.py process *.txt --task qa --task summarization
        
        cli.py process folder/ --format json --no-quality-filter
    """
    if not sources:
        console.print("❌ [red]No sources provided![/red]")
        console.print("Usage: cli.py process <files_or_folders>")
        sys.exit(1)
    
    # Convert task strings to TaskType enums
    task_types = [TaskType[t.upper()] for t in tasks]
    export_format = ExportFormat[output_format.upper()]
    
    # Show configuration
    config_table = Table(show_header=False, box=None)
    config_table.add_column("Setting", style="cyan")
    config_table.add_column("Value", style="green")
    
    config_table.add_row("📄 Sources", f"{len(sources)} file(s)/folder(s)")
    config_table.add_row("🎯 Tasks", ", ".join(tasks))
    config_table.add_row("💾 Output", output)
    config_table.add_row("📊 Format", output_format)
    config_table.add_row("✅ Quality Filter", str(quality_filter))
    
    console.print(Panel(config_table, title="🤖 Processing Configuration", border_style="blue"))
    
    # Run processing
    asyncio.run(_process_async(
        sources, output, task_types, export_format, quality_filter, chunk_size
    ))


async def _process_async(sources, output, task_types, export_format, quality_filter, chunk_size):
    """Async processing logic"""
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console
        ) as progress:
            
            # Initialize bot
            task1 = progress.add_task("🚀 Initializing bot...", total=100)
            
            async with TrainingDataBot() as bot:
                progress.update(task1, advance=20)
                
                # Load documents
                progress.update(task1, description="📚 Loading documents...")
                documents = await bot.load_documents(list(sources))
                progress.update(task1, advance=30)
                
                console.print(f"✅ Loaded {len(documents)} document(s)")
                
                # Process documents
                progress.update(task1, description="🧠 Processing with Gemini AI...")
                dataset = await bot.process_documents(
                    documents=documents,
                    task_types=task_types,
                    quality_filter=quality_filter
                )
                progress.update(task1, advance=30)
                
                console.print(f"✅ Generated {len(dataset)} training example(s)")
                
                # Export
                progress.update(task1, description="💾 Exporting dataset...")
                output_path = await bot.export_dataset(
                    dataset=dataset,
                    output_path=output,
                    format=export_format
                )
                progress.update(task1, advance=20)
                
                # Show statistics
                stats = bot.get_usage_stats()
                
                stats_table = Table(show_header=False, box=None)
                stats_table.add_column("Metric", style="cyan")
                stats_table.add_column("Value", style="green")
                
                stats_table.add_row("📄 Documents Processed", str(len(documents)))
                stats_table.add_row("✨ Examples Generated", str(len(dataset)))
                stats_table.add_row("🎯 Task Types", ", ".join([t.value for t in task_types]))
                stats_table.add_row("🪙 Tokens Used", str(stats.get('total_tokens', 0)))
                stats_table.add_row("💾 Output File", str(output_path))
                
                console.print()
                console.print(Panel(stats_table, title="📊 Processing Complete!", border_style="green"))
                console.print()
                console.print(f"🎉 [green]Success! Dataset saved to:[/green] [bold]{output_path}[/bold]")
    
    except Exception as e:
        console.print(f"\n❌ [red]Error:[/red] {str(e)}")
        sys.exit(1)


@cli.command()
@click.option('--api-key', help='Gemini API key')
def config(api_key):
    """Configure the Training Data Bot"""
    console.print(Panel("⚙️ Configuration", border_style="blue"))
    
    if api_key:
        # Save API key to .env file
        env_file = Path.cwd() / '.env'
        
        with open(env_file, 'a') as f:
            f.write(f"\nGEMINI_API_KEY={api_key}\n")
        
        console.print("✅ [green]API key saved to .env file[/green]")
    else:
        # Show current configuration
        config_table = Table(show_header=True)
        config_table.add_column("Setting", style="cyan")
        config_table.add_column("Value", style="green")
        
        config_table.add_row("Gemini API Key", "✅ Set" if settings.gemini_api_key else "❌ Not Set")
        config_table.add_row("Model", settings.default_model)
        config_table.add_row("Chunk Size", str(settings.chunk_size))
        config_table.add_row("Temperature", str(settings.temperature))
        config_table.add_row("Min Quality Score", str(settings.min_quality_score))
        config_table.add_row("Output Directory", str(settings.output_dir))
        
        console.print(config_table)


@cli.command()
@click.argument('dataset_file', type=click.Path(exists=True))
def analyze(dataset_file):
    """Analyze a generated dataset"""
    import json
    
    console.print(f"📊 Analyzing dataset: [cyan]{dataset_file}[/cyan]\n")
    
    # Read dataset
    examples = []
    with open(dataset_file, 'r') as f:
        if dataset_file.endswith('.jsonl'):
            for line in f:
                if line.strip():
                    examples.append(json.loads(line))
        else:
            data = json.load(f)
            examples = data if isinstance(data, list) else data.get('examples', [])
    
    # Analyze
    task_counts = {}
    quality_scores = []
    
    for ex in examples:
        task_type = ex.get('task_type', 'unknown')
        task_counts[task_type] = task_counts.get(task_type, 0) + 1
        
        if 'quality_score' in ex:
            quality_scores.append(ex['quality_score'])
    
    # Display results
    results_table = Table(show_header=True)
    results_table.add_column("Metric", style="cyan")
    results_table.add_column("Value", style="green")
    
    results_table.add_row("Total Examples", str(len(examples)))
    results_table.add_row("Task Types", str(len(task_counts)))
    
    for task, count in task_counts.items():
        results_table.add_row(f"  └─ {task}", str(count))
    
    if quality_scores:
        avg_quality = sum(quality_scores) / len(quality_scores)
        results_table.add_row("Avg Quality Score", f"{avg_quality:.3f}")
    
    console.print(results_table)


@cli.command()
def webui():
    """Launch the web UI dashboard"""
    console.print(Panel(
        "[cyan]Starting Web UI...[/cyan]\n\n"
        "The dashboard will open at: [bold]http://127.0.0.1:8050[/bold]",
        title="🌐 Web UI",
        border_style="blue"
    ))
    
    import web_ui
    # Web UI will start automatically when imported


@cli.command()
def test():
    """Run test suite"""
    console.print("🧪 Running tests...\n")
    
    import subprocess
    result = subprocess.run(['pytest', '-v'], cwd=Path(__file__).parent)
    
    if result.returncode == 0:
        console.print("\n✅ [green]All tests passed![/green]")
    else:
        console.print("\n❌ [red]Some tests failed[/red]")
        sys.exit(1)


@cli.command()
def info():
    """Show system information"""
    import platform
    import google.generativeai as genai
    
    info_table = Table(show_header=False, box=None)
    info_table.add_column("Item", style="cyan")
    info_table.add_column("Value", style="green")
    
    info_table.add_row("🐍 Python Version", platform.python_version())
    info_table.add_row("💻 Platform", platform.platform())
    info_table.add_row("🤖 Gemini SDK", genai.__version__ if hasattr(genai, '__version__') else "installed")
    info_table.add_row("🔑 API Key", "✅ Configured" if settings.gemini_api_key else "❌ Not Configured")
    info_table.add_row("📁 Working Dir", str(Path.cwd()))
    info_table.add_row("💾 Output Dir", str(settings.output_dir))
    info_table.add_row("🗂️ Cache Dir", str(settings.cache_dir))
    
    console.print(Panel(info_table, title="ℹ️ System Information", border_style="blue"))


if __name__ == '__main__':
    cli()
