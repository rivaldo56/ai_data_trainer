"""
Summarization Generator - The Summary Writer

This worker creates concise summaries of text using Gemini AI!
"""

from ..models import TrainingExample, TaskType
from ..core.logging import get_logger
from ..core.exceptions import AIClientError


class SummarizationGenerator:
    """
    Generates summarization training examples using AI.
    
    Creates concise, informative summaries perfect for training models.
    """
    
    def __init__(self, summary_style: str = "concise"):
        """
        Initialize the summarization generator.
        
        Args:
            summary_style: Style of summary ('concise', 'detailed', 'bullet_points')
        """
        self.logger = get_logger("SummarizationGenerator")
        self.summary_style = summary_style
        
        self.prompt_templates = {
            "concise": """Provide a concise summary of the following text in 2-3 sentences. Focus on the main points and key information.

Text:
{text}

Summary:""",
            
            "detailed": """Provide a detailed summary of the following text. Include all important points, key details, and main concepts. The summary should be comprehensive yet clear.

Text:
{text}

Summary:""",
            
            "bullet_points": """Summarize the following text as a list of bullet points. Each bullet should capture one key point or idea.

Text:
{text}

Summary (bullet points):"""
        }
    
    async def generate(self, text: str, ai_client, **kwargs) -> TrainingExample:
        """
        Generate a summarization example from text using AI.
        
        Args:
            text: Input text to summarize
            ai_client: AI client for generation
            **kwargs: Additional options
                - summary_style: Override default style
                - max_length: Maximum summary length in words
        
        Returns:
            TrainingExample with text and summary
        """
        if len(text.strip()) < 100:
            raise ValueError("Text too short for meaningful summarization")
        
        self.logger.debug(f"Generating summary from text (length: {len(text)})")
        
        try:
            # Get summary style
            style = kwargs.get('summary_style', self.summary_style)
            if style not in self.prompt_templates:
                style = 'concise'
            
            # Generate prompt
            prompt = self.prompt_templates[style].format(text=text[:3000])  # Limit context
            
            # Add max length instruction if specified
            max_length = kwargs.get('max_length')
            if max_length:
                prompt += f"\n\nKeep the summary under {max_length} words."
            
            # Generate using AI
            response = await ai_client.generate_completion(
                prompt, 
                temperature=0.5,
                max_tokens=500
            )
            
            # Clean up summary
            summary = self._clean_summary(response)
            
            # Calculate compression ratio
            original_words = len(text.split())
            summary_words = len(summary.split())
            compression_ratio = summary_words / original_words if original_words > 0 else 0
            
            return TrainingExample(
                task_type=TaskType.SUMMARIZATION,
                input_text=text,
                output_text=summary,
                metadata={
                    "source_text_length": len(text),
                    "source_word_count": original_words,
                    "summary_word_count": summary_words,
                    "compression_ratio": round(compression_ratio, 3),
                    "summary_style": style
                }
            )
        
        except Exception as e:
            self.logger.error(f"Failed to generate summary: {str(e)}")
            raise AIClientError(f"Summarization generation failed: {str(e)}")
    
    def _clean_summary(self, summary: str) -> str:
        """
        Clean up generated summary.
        
        Args:
            summary: Raw summary text
        
        Returns:
            Cleaned summary
        """
        # Remove common prefixes
        summary = summary.strip()
        prefixes = ["Summary:", "summary:", "Here is a summary:", "Here's a summary:"]
        for prefix in prefixes:
            if summary.startswith(prefix):
                summary = summary[len(prefix):].strip()
        
        # Remove extra whitespace
        summary = ' '.join(summary.split())
        
        return summary
