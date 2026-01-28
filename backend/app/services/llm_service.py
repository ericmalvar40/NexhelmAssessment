"""
LLM service for OpenAI API interactions.
Provides a reusable interface for all LLM operations.
"""

import json
from typing import Any
from openai import AsyncOpenAI
from openai import APIError, RateLimitError, APITimeoutError

from app.config import get_settings


class LLMService:
    """
    Service for interacting with OpenAI's API.
    Handles retries, error handling, and response parsing.
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.client = AsyncOpenAI(api_key=self.settings.openai_api_key)
        self.model = self.settings.openai_model
    
    async def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 4000,
        json_mode: bool = False,
    ) -> str:
        """
        Generate a completion from the LLM.
        
        Args:
            system_prompt: System message setting context
            user_prompt: User message with the request
            temperature: Creativity (0-1)
            max_tokens: Maximum response length
            json_mode: If True, request JSON response format
            
        Returns:
            The generated text response
            
        Raises:
            LLMError: If the API call fails
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"} if json_mode else {"type": "text"},
            )
            
            return response.choices[0].message.content or ""
            
        except RateLimitError:
            raise LLMError("RATE_LIMITED", "API rate limit exceeded. Please try again later.")
        except APITimeoutError:
            raise LLMError("TIMEOUT", "Request timed out. Please try again.")
        except APIError as e:
            raise LLMError("API_ERROR", f"API error: {str(e)}")
        except Exception as e:
            raise LLMError("UNKNOWN", f"Unexpected error: {str(e)}")
    
    async def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 2000,
    ) -> dict[str, Any]:
        """
        Generate a JSON completion from the LLM.
        
        Args:
            system_prompt: System message setting context
            user_prompt: User message with the request
            temperature: Creativity (0-1), lower for JSON
            max_tokens: Maximum response length
            
        Returns:
            Parsed JSON as a dictionary
            
        Raises:
            LLMError: If the API call fails or JSON parsing fails
        """
        response_text = await self.complete(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            json_mode=True,
        )
        
        try:
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            raise LLMError("JSON_PARSE_ERROR", f"Failed to parse JSON response: {str(e)}")
    
    def estimate_tokens(self, text: str) -> int:
        """
        Estimate token count for text.
        Uses rough approximation of 4 characters per token.
        """
        return len(text) // 4


class LLMError(Exception):
    """Exception for LLM-related errors."""
    
    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(message)

