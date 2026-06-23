"""REST API для Groq AI с веб-интерфейсом и автопереключением моделей."""
import os
import re
import time
import logging

# ✅ Фикс SSL для Windows + Python 3.13
try:
    import certifi
    os.environ['SSL_CERT_FILE'] = certifi.where()
except ImportError:
    pass

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from groq import Groq, APIError

from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title='Groq AI API', version='4.2')
client = Groq(api_key=settings.groq_api_key)

# CORS для веб-интерфейса
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=['*'],
    allow_headers=['*'],
)

# Раздача статики
app.mount('/static', StaticFiles(directory=settings.static_dir), name='static')

# 🔒 Rate limiter
_last_request_time: float = 0.0
_MIN_INTERVAL = 1.0


def _check_rate_limit():
    """Блокирует слишком частые запросы."""
    global _last_request_time
    now = time.time()
    elapsed = now - _last_request_time
    if elapsed < _MIN_INTERVAL:
        raise HTTPException(
            status_code=429,
            detail=f'Слишком много запросов. Подожди {_MIN_INTERVAL - elapsed:.1f} сек'
        )
    _last_request_time = now


def clean_response(text: str) -> str:
    """Очищает артефакты генерации из ответа модели."""
    text = text.strip()
    text = re.sub(r'\n{3,}', '\n\n', text)
    return '\n'.join(line.rstrip() for line in text.splitlines())


def _call_groq_with_fallback(messages: list[dict], temperature: float, max_tokens: int) -> tuple:
    """Пробует модели по очереди. Возвращает (response, model, usage)."""
    last_error = None
    for model in settings.models:
        try:
            completion = client.chat.completions.create(
                messages=messages,
                model=model,
                temperature=temperature,
                top_p=settings.top_p,
                max_tokens=max_tokens,
                stop=['\n\n\n']
            )
            if model != settings.models[0]:
                logger.warning(f'⚠️ Основная модель недоступна, использована {model}')
            return (
                completion.choices[0].message.content,
                model,
                {
                    'prompt_tokens': completion.usage.prompt_tokens,
                    'completion_tokens': completion.usage.completion_tokens,
                    'total_tokens': completion.usage.total_tokens
                }
            )
        except APIError as e:
            last_error = e
            logger.warning(f'❌ Модель {model} не ответила: {e}')
            continue
        except Exception as e:
            last_error = e
            logger.error(f'💥 Неожиданная ошибка с {model}: {e}')
            continue
    raise HTTPException(status_code=503, detail=f'Все модели недоступны: {last_error}')


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    system_prompt: str = Field(default=settings.system_prompt)
    temperature: float = Field(default=settings.temperature)


class ChatResponse(BaseModel):
    response: str
    model: str
    usage: dict


@app.get('/')
async def root():
    return {
        'status': '✅ OK',
        'models': settings.models,
        'primary': settings.models[0],
        'web': '/web',
        'docs': '/docs'
    }


@app.get('/web')
async def web():
    """HTML-страница чата."""
    return FileResponse('index.html')


@app.post('/chat', response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Чат с автопереключением моделей и защитой от спама."""
    _check_rate_limit()
    messages = [
        {'role': 'system', 'content': request.system_prompt},
        {'role': 'user', 'content': request.message}
    ]
    raw_response, used_model, usage = _call_groq_with_fallback(
        messages=messages,
        temperature=request.temperature,
        max_tokens=settings.max_tokens
    )
    cleaned = clean_response(raw_response)
    return ChatResponse(response=cleaned, model=used_model, usage=usage)


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=settings.api_port)