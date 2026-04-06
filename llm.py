"""
Qwen API integration for PPT content generation.
"""

import os
import requests
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()


class QwenClient:
    """Client for Qwen API calls."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Qwen client.

        Args:
            api_key: Qwen API key. If None, reads from QWEN_API_KEY env variable.
        """
        self.api_key = api_key or os.getenv("QWEN_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Qwen API key not provided. Set QWEN_API_KEY environment variable "
                "or pass api_key parameter."
            )

        # Qwen API endpoint (adjust based on actual Qwen API)
        self.api_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        self.model = "qwen-max"  # or another Qwen model

    def generate_ppt_content(
        self,
        audience: str,
        stage: str,
        expected_action: str,
        raw_content: str,
        prompt_template: str
    ) -> str:
        """
        Generate structured PPT content using Qwen API.

        Args:
            audience: Target audience for the presentation
            stage: Presentation stage/context
            expected_action: What action the audience should take
            raw_content: Raw material content
            prompt_template: Prompt template with placeholders

        Returns:
            Structured markdown content for PPT generation

        Raises:
            requests.RequestException: If API call fails
        """
        # Format the prompt with user input
        prompt = prompt_template.format(
            audience=audience,
            stage=stage,
            expected_action=expected_action,
            raw_content=raw_content
        )

        # Prepare API request
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "input": {
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a professional business communication expert."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            },
            "parameters": {
                "result_format": "message",
                "temperature": 0.7,
                "max_tokens": 4000
            }
        }

        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=60
            )
            response.raise_for_status()

            result = response.json()

            # Extract the generated content
            # Adjust parsing based on actual Qwen API response structure
            content = result["output"]["choices"][0]["message"]["content"]

            return content

        except requests.RequestException as e:
            raise Exception(f"Qwen API call failed: {str(e)}")
        except (KeyError, IndexError) as e:
            raise Exception(f"Failed to parse Qwen API response: {str(e)}")


def load_prompt_template(template_path: str = "prompt.txt") -> str:
    """
    Load prompt template from file.

    Args:
        template_path: Path to prompt template file

    Returns:
        Prompt template content

    Raises:
        FileNotFoundError: If template file doesn't exist
        IOError: If file cannot be read
    """
    try:
        with open(template_path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Prompt template not found: {template_path}")
