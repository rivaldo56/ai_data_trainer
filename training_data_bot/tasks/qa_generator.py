"""
QA Generator - The Quiz Maker

This worker creates question-answer pairs from text using Gemini AI!
"""

import json
import re
from typing import Optional
from ..models import TrainingExample, TaskType
from ..core.logging import get_logger
from ..core.exceptions import AIClientError


class QAGenerator:
    """
    Generates Question-Answer training examples using AI.
    
    Creates contextual Q&A pairs perfect for training language models.
    """
    
    def __init__(self):
        """Initialize the QA generator."""
        self.logger = get_logger("QAGenerator")
        self.prompt_template = """Generate a question-answer pair based on the following text. The question should be clear and specific, and the answer should be detailed and informative.

Text:
{text}

Generate a JSON response with this exact format:
{{
  "question": "Your question here",
  "answer": "Your detailed answer here"
}}

Important:
- The question should be directly answerable from the text
- The answer should be comprehensive but concise
- Use clear, natural language
- Only output the JSON, nothing else"""
    
    async def generate(self, text: str, ai_client, **kwargs) -> TrainingExample:
        """
        Generate a QA pair from text using AI.
        
        Args:
            text: Input text (should be a meaningful chunk)
            ai_client: AI client for generation
            **kwargs: Additional options
        
        Returns:
            TrainingExample with question and answer
        """
        if len(text.strip()) < 50:
            raise ValueError("Text too short for QA generation")
        
        self.logger.debug(f"Generating QA pair from text (length: {len(text)})")
        
        try:
            # Generate prompt
            prompt = self.prompt_template.format(text=text[:2000])  # Limit context
            
            # Generate using AI
            response = await ai_client.generate_completion(prompt, temperature=0.7)
            
            # Parse response
            qa_data = self._parse_response(response)
            
            return TrainingExample(
                task_type=TaskType.QA,
                input_text=qa_data['question'],
                output_text=qa_data['answer'],
                metadata={
                    "source_text_length": len(text),
                    "source_text_preview": text[:200]
                }
            )
        
        except Exception as e:
            self.logger.error(f"Failed to generate QA pair: {str(e)}")
            raise AIClientError(f"QA generation failed: {str(e)}")
    
    def _parse_response(self, response: str) -> dict:
        """
        Parse AI response to extract question and answer.
        
        Args:
            response: AI-generated response
        
        Returns:
            Dictionary with 'question' and 'answer' keys
        """
        try:
            # Try to parse as JSON
            # First, try to find JSON in the response
            json_match = re.search(r'\{[^{}]*"question"[^{}]*"answer"[^{}]*\}', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                data = json.loads(json_str)
                return {
                    'question': data.get('question', '').strip(),
                    'answer': data.get('answer', '').strip()
                }
            
            # Fallback: try to extract from text
            question_match = re.search(r'"question":\s*"([^"]+)"', response)
            answer_match = re.search(r'"answer":\s*"([^"]+)"', response)
            
            if question_match and answer_match:
                return {
                    'question': question_match.group(1).strip(),
                    'answer': answer_match.group(1).strip()
                }
            
            raise ValueError("Could not parse question and answer from response")
        
        except Exception as e:
            self.logger.error(f"Failed to parse QA response: {str(e)}")
            # Return a fallback
            return {
                'question': "Unable to generate question",
                'answer': response[:500]
            }
