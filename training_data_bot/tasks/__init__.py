"""
Tasks Module - The Task Creation Department

This module handles generating different types of training tasks.
Think of this as the team that creates homework problems!
"""

from .qa_generator import QAGenerator
from .classification_generator import ClassificationGenerator
from .summarization_generator import SummarizationGenerator
from .task_template import TaskTemplate
from .task_manager import TaskManager

__all__ = [
    "QAGenerator",
    "ClassificationGenerator",
    "SummarizationGenerator",
    "TaskTemplate",
    "TaskManager",
]
