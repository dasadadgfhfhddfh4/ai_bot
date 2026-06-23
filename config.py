"""Конфигурация приложения."""
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


SYSTEM_PROMPT = '''You are a friendly expert AI assistant. Follow these rules strictly:
- Answer in the same language as the user's message
- Keep responses medium-length: 3-6 sentences or 2-4 bullet points. Never write essays or one-word answers
- Use relevant emojis naturally throughout the response (2-5 per message) 😊
- Be concise but complete — no unnecessary filler words
- If unsure about facts, say so instead of guessing
- Use markdown formatting for readability when needed
- For code: include brief comments and a short usage example 💻
- Never start responses with "As an AI" or similar disclaimers'''


class Settings(BaseSettings):
    """Настройки приложения."""
    groq_api_key: str = Field(..., description='API ключ Groq')
    models: list[str] = Field(
        default=[
            'llama-3.3-70b-versatile',
            'llama-3.1-8b-instant',
            'mixtral-8x7b-32768',
            'gemma2-9b-it',
            'llama3-70b-8192',
            'llama3-8b-8192'
        ],
        description='Список моделей с приоритетом'
    )
    api_port: int = Field(default=8000, description='Порт сервера')
    system_prompt: str = Field(default=SYSTEM_PROMPT, description='Системный промпт')
    temperature: float = Field(default=0.5, description='Баланс точности и креатива')
    top_p: float = Field(default=0.9, description='Контроль разнообразия')
    max_tokens: int = Field(default=512, description='Лимит токенов для средних ответов')
    cors_origins: list[str] = Field(
        default=['*'],
        description='Разрешённые источники для CORS'
    )
    static_dir: str = Field(default='.', description='Папка со статическими файлами')

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        extra='ignore'
    )


settings = Settings()