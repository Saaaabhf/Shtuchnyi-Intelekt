# RAG-система для кібербезпеки на базі OWASP Cheat Sheet Series

Локальна RAG-система, яка відповідає на запитання про захист застосунків за шпаргалками OWASP і посилається на джерела.

Стек: Python 3.10+, Ollama (LLM `gemma3:4b`, ембединги `bge-m3`), ChromaDB, Streamlit, pytest.

## Структура

```
rag_owasp/
  config.py            налаштування
  check_env.py         етап 0
  data/raw/            етап 1: завантажені файли без змін (9 шпаргалок)
  data/docs/           етап 1: підготовлені Markdown-документи
  step2_chunk.py       етап 2: чанкінг
  step3_index.py       етап 3: ChromaDB
  step4_retrieve.py    етап 4: пошук
  step5_generate.py    етап 5: генерація
  step6_app.py         етап 6: CLI
  web_app.py           етап 6: вебінтерфейс
  tests/               модульні тести
  experiments/         самостійні завдання (калібрування порогу, розмір чанків, порівняння LLM)
```

## Запуск

```
ollama pull gemma3:4b
ollama pull bge-m3
python -m venv .venv
.venv\Scripts\activate             # Linux: source .venv/bin/activate
pip install -r requirements.txt
python check_env.py
python step2_chunk.py
python step3_index.py --reset
python step4_retrieve.py "Як налаштувати атрибути cookie сесії?"
python step5_generate.py "Як безпечно зберігати паролі?"
python step6_app.py                # або: streamlit run web_app.py
python -m pytest -q
```
