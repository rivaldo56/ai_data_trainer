"""
Classification Generator - The Sorter

This worker creates classification training examples using Gemini AI!
"""

import json
import re
from ..models import TrainingExample, TaskType
from ..core.logging import get_logger
from ..core.exceptions import AIClientError


class ClassificationGenerator:
    """
    Generates classification training examples using AI.
    
    Classifies text into categories like sentiment, topic, intent, etc.
    """
    
    def __init__(self, categories: list = None):
        """
        Initialize the classification generator.
        
        Args:
            categories: Optional list of categories to classify into
        """
        self.logger = get_logger("ClassificationGenerator")
        self.categories = categories or [
            "informational", "instructional", "narrative", "persuasive", 
            "descriptive", "analytical", "technical", "conversational"
        ]
        
        self.prompt_template = """Classify the following text into one of these categories: {categories}

Text:
{text}

Analyze the text and provide:
1. The most appropriate category
2. A brief explanation (1-2 sentences) for why this category fits

Return your response in this JSON format:
{{
  "category": "selected_category",
  "explanation": "Brief explanation here"
}}

Only output the JSON, nothing else."""
    
    async def generate(self, text: str, ai_client, **kwargs) -> TrainingExample:
        """
        Generate a classification example from text using AI.
        
        Args:
            text: Input text
            ai_client: AI client for generation
            **kwargs: Additional options
                - categories: Override default categories
        
        Returns:
            TrainingExample with text and classification
        """
        if len(text.strip()) < 30:
            raise ValueError("Text too short for classification")
        
        self.logger.debug(f"Generating classification from text (length: {len(text)})")
        
        try:
            # Use custom categories if provided
            categories = kwargs.get('categories', self.categories)
            categories_str = ", ".join(categories)
            
            # Generate prompt
            prompt = self.prompt_template.format(
                categories=categories_str,
                text=text[:1500]  # Limit context
            )
            
            # Generate using AI
            response = await ai_client.generate_completion(prompt, temperature=0.5)
            
            # Parse response
            classification = self._parse_response(response, categories)
            
            return TrainingExample(
                task_type=TaskType.CLASSIFICATION,
                input_text=text,
                output_text=classification['category'],
                metadata={
                    "source_text_length": len(text),
                    "explanation": classification['explanation'],
                    "available_categories": categories
                }
            )
        
        except Exception as e:
            self.logger.error(f"Failed to generate classification: {str(e)}")
            raise AIClientError(f"Classification generation failed: {str(e)}")
    
    def _parse_response(self, response: str, categories: list) -> dict:
        """
        Parse AI response to extract classification.
        
        Args:
            response: AI-generated response
            categories: List of valid categories
        
        Returns:
            Dictionary with 'category' and 'explanation' keys
        """
        try:
            # Try to parse as JSON
            json_match = re.search(r'\{[^{}]*"category"[^{}]*\}', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                data = json.loads(json_str)
                category = data.get('category', '').strip().lower()
                
                # Validate category
                if category not in [c.lower() for c in categories]:
                    category = categories[0]  # Default to first category
                
                return {
                    'category': category,
                    'explanation': data.get('explanation', 'No explanation provided').strip()
                }
            
            # Fallback: look for category mention in text
            response_lower = response.lower()
            for cat in categories:
                if cat.lower() in response_lower:
                    return {
                        'category': cat.lower(),
                        'explanation': 'Category detected from response'
                    }
            
            # Ultimate fallback
            return {
                'category': categories[0],
                'explanation': 'Default category assigned'
            }
        
        except Exception as e:
            self.logger.error(f"Failed to parse classification response: {str(e)}")
            return {
                'category': categories[0],
                'explanation': 'Parsing failed, default assigned'
            }
