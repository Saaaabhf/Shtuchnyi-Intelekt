import os
import time
import ollama
import pandas as pd

MODELS = ['llama3.2', 'gemma3:4b']
VISION_MODELS = ['gemma3:4b']  # моделі які вміють працювати з картинками
OPTIONS = {'temperature': 0.7, 'seed': 42, 'num_predict': 500}

os.makedirs('results', exist_ok=True)
stats = []  # сюди складаємо час і кількість токенів для порівняння


def save(model, name, text):
    # назва файлу без двокрапки, бо gemma3:4b
    fname = 'results/' + model.replace(':', '_') + '_' + name + '.txt'
    with open(fname, 'w', encoding='utf-8') as f:
        f.write(text)
    print('збережено', fname)


def add_stats(model, task, resp):
    # тривалість в ollama рахується в наносекундах
    tokens = resp.eval_count
    sec = resp.eval_duration / 1e9
    stats.append({
        'модель': model,
        'завдання': task,
        'токенів': tokens,
        'час, с': round(resp.total_duration / 1e9, 2),
        'токенів/с': round(tokens / sec, 1) if sec > 0 else 0,
    })


# ---------- 1. чат-бот ----------
def chat_bot(model):
    questions = [
        'Привіт! Поясни простими словами, що таке фішинг.',
        'Наведи 3 ознаки фішингового листа.',
        'А що робити, якщо я вже перейшов за посиланням з такого листа?',
    ]
    messages = []  # історія діалогу, щоб модель пам'ятала контекст
    log = f'Модель: {model}\nЧат-бот\n\n'
    for q in questions:
        messages.append({'role': 'user', 'content': q})
        resp = ollama.chat(model=model, messages=messages, options=OPTIONS)
        answer = resp.message.content
        messages.append({'role': 'assistant', 'content': answer})
        add_stats(model, 'чат', resp)
        log += f'Користувач: {q}\n\n{model}: {answer}\n\n' + '-' * 60 + '\n\n'
    print(log)
    save(model, 'chat', log)


# ---------- 2. генерація тексту ----------
def generate_text(model):
    prompts = [
        'Напиши короткий вірш з 4 рядків про штучний інтелект.',
        'Поясни в 3-4 реченнях, що таке нейронна мережа.',
        'Напиши функцію на Python, яка перевіряє чи є пароль надійним '
        '(мінімум 8 символів, є цифра, велика літера і спецсимвол).',
    ]
    log = f'Модель: {model}\nГенерація тексту\n\n'
    for p in prompts:
        resp = ollama.generate(model=model, prompt=p, options=OPTIONS)
        add_stats(model, 'генерація', resp)
        log += f'Запит: {p}\n\nВідповідь:\n{resp.response}\n\n' + '-' * 60 + '\n\n'
    print(log)
    save(model, 'generate', log)


# ---------- 3. мультимодальні дані ----------
def multimodal(model, images):
    log = f'Модель: {model}\nМультимодальні дані (зображення)\n\n'
    for path, question in images:
        resp = ollama.chat(
            model=model,
            messages=[{'role': 'user', 'content': question, 'images': [path]}],
            options=OPTIONS,
        )
        add_stats(model, 'зображення', resp)
        log += f'Зображення: {path}\nЗапит: {question}\n\nВідповідь:\n{resp.message.content}\n\n' + '-' * 60 + '\n\n'
    print(log)
    save(model, 'multimodal', log)


if __name__ == '__main__':
    images = [
        ('images/china.jpg', 'Опиши що зображено на цьому фото.'),
        ('images/chart.png', 'Що показано на цьому графіку? Які значення найбільші і найменші?'),
    ]

    for m in MODELS:
        print('=' * 60)
        print('МОДЕЛЬ', m)
        print('=' * 60)
        chat_bot(m)
        generate_text(m)
        if m in VISION_MODELS:
            multimodal(m, images)
        else:
            print(m, 'не підтримує зображення, мультимодальну частину пропускаємо')

    df = pd.DataFrame(stats)
    df.to_csv('results/stats.csv', index=False)
    summary = df.groupby(['модель', 'завдання'])[['токенів', 'час, с', 'токенів/с']].mean().round(1)
    print(summary)
    with open('results/stats.txt', 'w', encoding='utf-8') as f:
        f.write(summary.to_string())
