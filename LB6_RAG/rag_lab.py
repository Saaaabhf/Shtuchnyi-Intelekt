import os
import re
import ollama
import chromadb
import pandas as pd
from chromadb.config import Settings

LLM = 'gemma3:4b'
EMBED = 'bge-m3'
TOP_K = 3
OPTIONS = {'temperature': 0, 'num_predict': 400}

SYSTEM = 'Ти асистент служби кібербезпеки (SOC) компанії ТОВ «Кібер-Щит». Відповідай українською, коротко.'

# питання і що має бути у правильній відповіді
QUESTIONS = [
    ('Скільки часу є на реакцію на інцидент рівня P1?', '15'),
    ('Кому ескалувати критичний інцидент і який у цієї людини внутрішній номер?', '2417'),
    ('З однієї IP було 37 невдалих входів адміністратора за 5 хвилин, а потім успішний вхід. На скільки годин блокувати IP?', '24'),
    ('Куди працівнику пересилати підозрілий лист?', 'phishing@kibershchyt.ua'),
    ('Після скількох невдалих спроб входу блокується обліковий запис працівника?', '5'),
    ('О котрій годині робиться резервне копіювання серверів?', '02:00'),
    ('Скільки годин триває VPN-сесія до автоматичного розриву?', '8'),
    ('Яка максимальна швидкість гепарда?', None),  # питання не по документах
]


def has_answer(key, text):
    # для чисел шукаємо окреме число, щоб '5' не знаходилось всередині '15'
    if key.replace(':', '').isdigit():
        return re.search(r'(?<!\d)' + re.escape(key) + r'(?!\d)', text) is not None
    return key.lower() in text.lower()


def embed(texts):
    return ollama.embed(model=EMBED, input=texts).embeddings


def load_chunks(folder='docs'):
    ids, chunks, metas = [], [], []
    for name in sorted(os.listdir(folder)):
        with open(os.path.join(folder, name), encoding='utf-8') as f:
            text = f.read()
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        title = paragraphs[0]  # перший рядок - назва документа
        for i, p in enumerate(paragraphs[1:]):
            ids.append(f'{name}#{i}')
            chunks.append(title + '. ' + p)  # додаємо назву, щоб фрагмент мав контекст
            metas.append({'source': name})
    return ids, chunks, metas


def build_db():
    client = chromadb.PersistentClient(path='chroma_db', settings=Settings(anonymized_telemetry=False))
    col = client.get_or_create_collection('kibershchyt', metadata={'hnsw:space': 'cosine'})
    ids, chunks, metas = load_chunks()
    col.upsert(ids=ids, documents=chunks, embeddings=embed(chunks), metadatas=metas)
    print('у базі фрагментів:', col.count())
    return col


def ask(prompt):
    resp = ollama.chat(model=LLM, options=OPTIONS, messages=[
        {'role': 'system', 'content': SYSTEM},
        {'role': 'user', 'content': prompt},
    ])
    return resp.message.content.strip()


def ask_with_rag(col, question):
    found = col.query(query_embeddings=embed([question]), n_results=TOP_K)
    context = '\n\n'.join(found['documents'][0])
    prompt = ('Відповідай тільки на основі контексту. Якщо в контексті немає відповіді, '
              'скажи що в документах компанії такої інформації немає.\n\n'
              f'Контекст:\n{context}\n\nПитання: {question}')
    return ask(prompt), found['ids'][0], found['distances'][0]


if __name__ == '__main__':
    os.makedirs('results', exist_ok=True)
    col = build_db()

    rows = []
    log = f'Модель: {LLM}, вкладення: {EMBED}, top_k = {TOP_K}\n\n'
    for q, key in QUESTIONS:
        no_rag = ask(q)
        with_rag, ids, dist = ask_with_rag(col, q)
        rows.append({
            'питання': q,
            'очікується': key if key else '(немає в документах)',
            'без RAG правильно': has_answer(key, no_rag) if key else None,
            'з RAG правильно': has_answer(key, with_rag) if key else None,
            'знайдений фрагмент': ids[0],
            'відстань': round(dist[0], 3),
        })
        block = f'ПИТАННЯ: {q}\n\n'
        block += f'--- без RAG ---\n{no_rag}\n\n'
        block += f'--- з RAG (фрагменти: {", ".join(ids)}) ---\n{with_rag}\n\n'
        block += '=' * 70 + '\n\n'
        print(block)
        log += block

    with open('results/rag_comparison.txt', 'w', encoding='utf-8') as f:
        f.write(log)
    df = pd.DataFrame(rows)
    df.to_csv('results/rag_table.csv', index=False)
    print(df.to_string())
