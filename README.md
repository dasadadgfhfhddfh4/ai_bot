# 🤖 Groq AI Chat

Легкий веб-чат с нейросетью Groq на FastAPI. Тёмный дизайн, автопереключение моделей, без базы данных.

## ✨ Возможности

- 💬 Чат в стиле ChatGPT/Gemini
- 🔄 Автопереключение между 6 моделями при сбоях
- 🛡️ Защита от спама (rate limiter)
- 📱 Адаптивный тёмный дизайн
- ⚡ FastAPI + Pydantic Settings
- 🆓 Бесплатный деплой на Render

## 🚀 Быстрый старт

### Локальный запуск

```bash
pip install -r requirements.txt
# Создай .env с ключом: GROQ_API_KEY=gsk_твой_ключ
python main.py