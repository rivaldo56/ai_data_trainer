"""
AI Client - The AI Brain (Google Gemini 2.5 Flash)

This module handles interactions with Google Gemini AI models.
Think of this as Iron Man's super-smart AI assistant!
"""

import asyncio
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import google.generativeai as genai
from tenacity import (
    retry, 
    stop_after_attempt, 
    wait_exponential, 
    retry_if_exception_type,
    before_sleep_log
)
import logging

from .core.logging import get_logger
from .core.config import settings
from .core.exceptions import AIClientError


class RateLimiter:
    """Rate limiter for API calls"""
    
    def __init__(self, calls_per_minute: int = 60):
        self.calls_per_minute = calls_per_minute
        self.calls = []
        self.lock = asyncio.Lock()
    
    async def acquire(self):
        """Acquire permission to make an API call"""
        async with self.lock:
            now = datetime.now()
            # Remove calls older than 1 minute
            self.calls = [t for t in self.calls if now - t < timedelta(minutes=1)]
            
            if len(self.calls) >= self.calls_per_minute:
                # Calculate wait time
                oldest_call = min(self.calls)
                wait_until = oldest_call + timedelta(minutes=1)
                wait_seconds = (wait_until - now).total_seconds()
                
                if wait_seconds > 0:
                    await asyncio.sleep(wait_seconds)
            
            self.calls.append(datetime.now())


class TokenCounter:
    """Track token usage and costs"""
    
    def __init__(self):
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_calls = 0
    
    def add_usage(self, input_tokens: int, output_tokens: int):
        """Add token usage"""
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens
        self.total_calls += 1
    
    def get_stats(self) -> Dict[str, Any]:
        """Get usage statistics"""
        return {
            "total_calls": self.total_calls,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens
        }


class AIClient:
    """
    Client for Google Gemini AI interactions with production features.
    
    Features:
    - Automatic retry with exponential backoff
    - Rate limiting to prevent quota exhaustion
    - Token usage tracking
    - Error handling and recovery
    - Batch processing support
    """
    
    def __init__(
        self, 
        api_key: Optional[str] = None, 
        model: Optional[str] = None,
        calls_per_minute: int = 60
    ):
        """
        Initialize the Gemini AI client.
        
        Args:
            api_key: Optional Gemini API key (uses settings if not provided)
            model: Optional model name (uses settings if not provided)
            calls_per_minute: Rate limit for API calls
        """
        self.logger = get_logger("GeminiAI")
        self.api_key = api_key or settings.gemini_api_key
        self.model_name = model or settings.default_model
        
        if not self.api_key:
            self.logger.warning("No Gemini API key provided - AI features will be limited")
            raise AIClientError("Gemini API key is required")
        
        # Configure Gemini
        genai.configure(api_key=self.api_key)
        
        # Initialize model
        self.model = genai.GenerativeModel(self.model_name)
        
        # Initialize rate limiter and token counter
        self.rate_limiter = RateLimiter(calls_per_minute)
        self.token_counter = TokenCounter()
        
        # Generation config
        self.generation_config = {
            "temperature": settings.temperature,
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": settings.max_tokens,
        }
        
        self.logger.info(
            f"Gemini AI Client initialized with model: {self.model_name}, "
            f"rate limit: {calls_per_minute} calls/min"
        )
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((Exception,)),
        before_sleep=before_sleep_log(logging.getLogger("GeminiAI"), logging.WARNING)
    )
    async def generate_completion(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> str:
        """
        Generate a completion from a prompt with retry logic.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0-1)
            **kwargs: Additional generation options
        
        Returns:
            Generated text
            
        Raises:
            AIClientError: If generation fails after retries
        """
        if not prompt or not prompt.strip():
            raise AIClientError("Empty prompt provided")
        
        self.logger.debug(f"Generating completion (prompt length: {len(prompt)})")
        
        try:
            # Apply rate limiting
            await self.rate_limiter.acquire()
            
            # Update generation config
            config = self.generation_config.copy()
            if max_tokens:
                config["max_output_tokens"] = max_tokens
            if temperature is not None:
                config["temperature"] = temperature
            
            # Generate response
            response = await asyncio.to_thread(
                self.model.generate_content,
                prompt,
                generation_config=config
            )
            
            # Extract text
            if not response.text:
                raise AIClientError("Empty response from Gemini")
            
            # Track token usage (approximate for Gemini)
            input_tokens = len(prompt.split()) * 1.3  # Rough estimate
            output_tokens = len(response.text.split()) * 1.3
            self.token_counter.add_usage(int(input_tokens), int(output_tokens))
            
            self.logger.debug(f"Generated {len(response.text)} characters")
            return response.text
        
        except Exception as e:
            error_msg = f"Failed to generate completion: {str(e)}"
            self.logger.error(error_msg)
            raise AIClientError(
                error_msg,
                details={
                    "model": self.model_name, 
                    "prompt_length": len(prompt),
                    "error_type": type(e).__name__
                },
                original_error=e
            )
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((Exception,)),
        before_sleep=before_sleep_log(logging.getLogger("GeminiAI"), logging.WARNING)
    )
    async def generate_chat_completion(
        self,
        messages: List[Dict[str, str]],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> str:
        """
        Generate a chat completion from messages.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0-1)
            **kwargs: Additional generation options
        
        Returns:
            Generated response
        """
        if not messages:
            raise AIClientError("Empty messages list provided")
        
        self.logger.debug(f"Generating chat completion ({len(messages)} messages)")
        
        try:
            # Apply rate limiting
            await self.rate_limiter.acquire()
            
            # Convert messages to Gemini format
            chat = self.model.start_chat(history=[])
            
            # Build conversation history
            for msg in messages[:-1]:  # All but last message
                role = msg.get("role", "user")
                content = msg.get("content", "")
                
                if role == "user":
                    chat.history.append({
                        "role": "user",
                        "parts": [content]
                    })
                elif role == "assistant":
                    chat.history.append({
                        "role": "model",
                        "parts": [content]
                    })
            
            # Get last user message
            last_message = messages[-1].get("content", "")
            
            # Update generation config
            config = self.generation_config.copy()
            if max_tokens:
                config["max_output_tokens"] = max_tokens
            if temperature is not None:
                config["temperature"] = temperature
            
            # Send message and get response
            response = await asyncio.to_thread(
                chat.send_message,
                last_message,
                generation_config=config
            )
            
            if not response.text:
                raise AIClientError("Empty response from Gemini chat")
            
            # Track usage
            total_text = " ".join([m.get("content", "") for m in messages])
            input_tokens = len(total_text.split()) * 1.3
            output_tokens = len(response.text.split()) * 1.3
            self.token_counter.add_usage(int(input_tokens), int(output_tokens))
            
            return response.text
        
        except Exception as e:
            error_msg = f"Failed to generate chat completion: {str(e)}"
            self.logger.error(error_msg)
            raise AIClientError(
                error_msg,
                details={
                    "model": self.model_name, 
                    "message_count": len(messages),
                    "error_type": type(e).__name__
                },
                original_error=e
            )
    
    async def batch_generate(
        self,
        prompts: List[str],
        max_concurrent: int = 5,
        **kwargs
    ) -> List[str]:
        """
        Generate completions for multiple prompts concurrently.
        
        Args:
            prompts: List of prompts to process
            max_concurrent: Maximum concurrent requests
            **kwargs: Additional generation options
        
        Returns:
            List of generated texts
        """
        self.logger.info(f"Batch generating {len(prompts)} completions")
        
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def generate_with_semaphore(prompt: str) -> str:
            async with semaphore:
                return await self.generate_completion(prompt, **kwargs)
        
        tasks = [generate_with_semaphore(p) for p in prompts]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions and log them
        outputs = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                self.logger.error(f"Failed to generate for prompt {i}: {result}")
                outputs.append("")
            else:
                outputs.append(result)
        
        return outputs
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Get token usage statistics"""
        return self.token_counter.get_stats()
    
    def reset_usage_stats(self):
        """Reset usage statistics"""
        self.token_counter = TokenCounter()
    
    async def close(self):
        """Close the client and cleanup resources."""
        self.logger.info(
            f"Closing Gemini AI Client. "
            f"Total calls: {self.token_counter.total_calls}, "
            f"Total tokens: {self.token_counter.total_input_tokens + self.token_counter.total_output_tokens}"
        )
