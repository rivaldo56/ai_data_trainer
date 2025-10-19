"""
Task Template - The Recipe Card

This defines templates for different types of tasks!
"""

from typing import Dict, Any
from ..models import TaskType
from ..core.logging import get_logger


class TaskTemplate:
    """
    Template for task generation.
    
    This is like a recipe card that tells workers exactly what to do!
    """
    
    def __init__(
        self,
        name: str,
        task_type: TaskType,
        prompt_template: str,
        parameters: Dict[str, Any] = None
    ):
        """
        Initialize a task template.
        
        Args:
            name: Name of the template
            task_type: Type of task
            prompt_template: Template string for prompts
            parameters: Additional parameters
        """
        self.logger = get_logger("TaskTemplate")
        self.name = name
        self.task_type = task_type
        self.prompt_template = prompt_template
        self.parameters = parameters or {}
    
    def format_prompt(self, **kwargs) -> str:
        """
        Format the prompt template with provided values.
        
        Args:
            **kwargs: Values to fill in the template
        
        Returns:
            Formatted prompt string
        """
        try:
            return self.prompt_template.format(**kwargs)
        except KeyError as e:
            self.logger.error(f"Missing template variable: {e}")
            raise
