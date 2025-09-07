import os
import requests
import json
import logging

# API keys
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "your-openrouter-api-key")
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "your-deepseek-api-key")

class AIService:
    """Base class for AI services"""
    
    @staticmethod
    def get_chatgpt_response(message):
        """Get response from ChatGPT via OpenRouter"""
        try:
            headers = {
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:5000",
                "X-Title": "Multi-AI Assistant"
            }
            
            data = {
                "model": "openai/gpt-4o",  # Using GPT-4o via OpenRouter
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
                return f"Sorry, ChatGPT API returned an error: {response.status_code}"
                
        except Exception as e:
            logging.error(f"ChatGPT API error: {e}")
            return f"Sorry, there was an error processing your request with ChatGPT: {str(e)}"
    
    @staticmethod
    def get_deepseek_response(message):
        """Get response from DeepSeek (text-based since they don't have direct image generation API)"""
        try:
            headers = {
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": "You are a helpful AI assistant specialized in creative and visual descriptions. When users ask for image generation, provide detailed descriptions of what the image would look like."},
                    {"role": "user", "content": message}
                ],
                "max_tokens": 1000,
                "temperature": 0.7
            }
            
            response = requests.post(
                "https://api.deepseek.com/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                if "image" in message.lower() or "picture" in message.lower() or "draw" in message.lower():
                    return f"🎨 **Creative Description**: {content}\n\n*Note: This is a text description since DeepSeek specializes in text generation. For actual image generation, try the OpenRouter option which has access to image generation models.*"
                return content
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
