"""
Training Data Curation Bot

Enterprise-grade training data curation bot for LLM fine-tuning
using Decodo + Python automation.

This package provides a comprehensive solution for:
- Loading documents from various sources (PDF, Web, Text files)
- Processing text with customizable task templates
- Generating training data for different AI tasks (QA, Classification, Summarization)
- Quality assessment and filtering
- Dataset creation and export

Example:
    >>> from training_data_bot import TrainingDataBot
    >>> bot = TrainingDataBot()
    >>> documents = await bot.load_documents(["my_essay.pdf", "homework.txt"])
    >>> dataset = await bot.process_documents(documents)
    >>> await bot.export_dataset(dataset, "my_training_data.json")
"""

__version__ = "0.1.0"
__author__ = "Rivaldo Ouma"
__email__ = "rivaldonassif@gmail.com"
__description__ = "Enterprise-grade training data curation bot for LLM fine-tuning"

# Core imports for easy access
from .core.config import settings
from .core.logging import get_logger
from .core.exceptions import TrainingDataBotError

# Main bot class - THE MOST IMPORTANT PART!
# This is the factory manager that runs everything
from .bot import TrainingDataBot

# Document loading workers - The reading department
from .sources import (
    PDFLoader,        # Worker who reads PDF files
    WebLoader,        # Worker who reads websites
    DocumentLoader,   # Worker who reads text files
    UnifiedLoader,    # Boss who decides which worker to use
)

# Task generation workers - The creation department
from .tasks import (
    QAGenerator,                # Worker who makes questions and answers
    ClassificationGenerator,    # Worker who sorts things into categories
    SummarizationGenerator,     # Worker who makes short summaries
    TaskTemplate,               # The instruction sheets for workers
)

# Support services - The helper department
from .decodo import DecodoClient          # The internet scraper
from .preprocessing import TextPreprocessor  # The text cleaner
from .evaluation import QualityEvaluator     # The quality checker
from .storage import DatasetExporter         # The packager

# Public API - This is like the "Featured Items" list at a store
# These are the main tools that customers (users) will typically need
__all__ = [
    # Core components - The essentials
    "TrainingDataBot",
    "settings",
    "get_logger",
    "TrainingDataBotError",
    
    # Document sources - For loading data
    "PDFLoader",
    "WebLoader",
    "DocumentLoader",
    "UnifiedLoader",
    
    # Task generators - For creating training data
    "QAGenerator",
    "ClassificationGenerator",
    "SummarizationGenerator",
    "TaskTemplate",
    
    # Services - For processing and quality control
    "DecodoClient",
    "TextPreprocessor",
    "QualityEvaluator",
    "DatasetExporter",
]


# Package metadata for introspection
def get_version():
    """Return the current version of the package."""
    return __version__


def get_info():
    """Return package information as a dictionary."""
    return {
        "name": "training_data_bot",
        "version": __version__,
        "author": __author__,
        "email": __email__,
        "description": __description__,
    }
