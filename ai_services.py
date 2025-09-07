import os
import requests
import json
import logging
from openai import OpenAI

# Initialize OpenAI client
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "your-openai-api-key")
openai_client = OpenAI(api_key=OPENAI_API_KEY)

# Other API keys
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "your-deepseek-api-key")
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "your-openrouter-api-key")

class AIService:
    """Base class for AI services"""
    
    @staticmethod
    def get_chatgpt_response(message):
        """Get response from ChatGPT"""
        try:
            # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
            # do not change this unless explicitly requested by the user
            response = openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant. Provide clear, concise, and helpful responses."},
                    {"role": "user", "content": message}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            logging.error(f"ChatGPT API error: {e}")
            return f"Sorry, there was an error processing your request with ChatGPT: {str(e)}"
    
    @staticmethod
    def get_deepseek_response(message):
        """Get response from DeepSeek (for image/video generation)"""
        try:
            # DeepSeek API for image/video generation
            headers = {
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json"
            }
            
            data = {
                "prompt": message,
                "type": "image",  # or "video" based on request
                "size": "1024x1024"
            }
            
            # Note: This is a placeholder URL - replace with actual DeepSeek API endpoint
            response = requests.post(
                "https://api.deepseek.com/v1/generate",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                image_url = result.get("url", "")
                return f"Here's your generated image: {image_url}"
            else:
                return f"Sorry, DeepSeek API returned an error: {response.status_code}"
                
        except Exception as e:
            logging.error(f"DeepSeek API error: {e}")
            return f"Sorry, there was an error processing your request with DeepSeek: {str(e)}"
    
    @staticmethod
    def get_openrouter_response(message):
        """Get response from OpenRouter"""
        try:
            headers = {
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:5000",
                "X-Title": "Multi-AI Assistant"
            }
            
            data = {
                "model": "anthropic/claude-3.5-sonnet",
                "messages": [
                    {"role": "system", "content": "You are a helpful AI assistant. Provide clear, concise, and helpful responses."},
                    {"role": "user", "content": message}
                ],
                "max_tokens": 1000,
                "temperature": 0.7
            }
            
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                return f"Sorry, OpenRouter API returned an error: {response.status_code}"
                
        except Exception as e:
            logging.error(f"OpenRouter API error: {e}")
            return f"Sorry, there was an error processing your request with OpenRouter: {str(e)}"
    
    @staticmethod
    def process_request(message, ai_engine):
        """Process AI request based on selected engine"""
        if ai_engine == "chatgpt":
            return AIService.get_chatgpt_response(message)
        elif ai_engine == "deepseek":
            return AIService.get_deepseek_response(message)
        elif ai_engine == "openrouter":
            return AIService.get_openrouter_response(message)
        else:
            return "Invalid AI engine selected."
