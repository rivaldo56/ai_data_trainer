"""
Task Manager - The Work Organizer

This manages all the different task generators and coordinates their work!
"""

from typing import Optional
from ..models import TrainingExample, TaskType, TextChunk
from ..core.logging import get_logger
from ..core.exceptions import ProcessingError


class TaskManager:
    """
    Manages task generation across different task types.
    
    This is like Nick Fury organizing all the Avengers!
    """
    
    def __init__(self):
        """Initialize the task manager."""
        self.logger = get_logger("TaskManager")
        self.generators = {}
        self._init_generators()
    
    def _init_generators(self):
        """Initialize all task generators."""
        from .qa_generator import QAGenerator
        from .classification_generator import ClassificationGenerator
        from .summarization_generator import SummarizationGenerator
        
        self.generators = {
            TaskType.QA: QAGenerator(),
            TaskType.CLASSIFICATION: ClassificationGenerator(),
            TaskType.SUMMARIZATION: SummarizationGenerator(),
        }
        
        self.logger.info(f"Initialized {len(self.generators)} task generators")
    
    async def generate_example(
        self,
        text: str,
        task_type: TaskType,
        ai_client,
        **kwargs
    ) -> TrainingExample:
        """
        Generate a training example for the specified task type.
        
        Args:
            text: Input text to process
            task_type: Type of task to generate
            ai_client: AI client for generation
            **kwargs: Additional options
        
        Returns:
            Generated TrainingExample
        """
        generator = self.generators.get(task_type)
        
        if generator is None:
            raise ProcessingError(
                f"No generator found for task type: {task_type}",
                details={"task_type": str(task_type)}
            )
        
        try:
            example = await generator.generate(text, ai_client, **kwargs)
            example.task_type = task_type
            return example
        
        except Exception as e:
            raise ProcessingError(
                f"Failed to generate {task_type} example",
                details={"task_type": str(task_type)},
                original_error=e
            )
