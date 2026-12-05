"""Самостійне завдання етапу 2: порівняння пошуку для CHUNK_SIZE 500, 1500 і 3000 на 5 запитаннях.

Для кожного розміру створюється окрема колекція owasp_cs<розмір>, основна колекція не змінюється.
"""
import importlib
import os

import config
import step2_chunk
import step3_index
from experiments.questions import IN_BASE

SIZES = [500, 1500, 3000]


def main():
    main_collection = config.COLLECTION
    lines = []
    summary = ["| CHUNK_SIZE | Чанків | Середня довжина | Перший фрагмент з потрібної шпаргалки | Потрібна шпаргалка в топ-6 (з 6 фрагментів) | Середня найвища схожість |",
               "|---|---|---|---|---|---|"]
    for size in SIZES:
        os.environ["CHUNK_SIZE"] = str(size)
        os.environ["CHUNK_OVERLAP"] = str(min(200, size // 5))
        os.environ["COLLECTION"] = f"{main_collection}_cs{size}"
        importlib.reload(config)              # config читає змінні середовища при імпорті
        chunks = step2_chunk.load_documents()
        step3_index.build_index(chunks, reset=True)
        from step4_retrieve import Retriever
        retriever = Retriever()
        top1 = in_top = 0
        sims = []
        lines.append(f"\n### CHUNK_SIZE = {size} ({len(chunks)} чанків)\n")
        lines.append("| Запитання | Топ-1: шпаргалка > розділ | Схожість | Фрагментів з потрібної шпаргалки в топ-6 |")
        lines.append("|---|---|---|---|")
        for question, expected in IN_BASE:
            hits = retriever.search(question)
            first = hits[0]
            right = sum(h["metadata"]["doc"] == expected for h in hits)
            top1 += first["metadata"]["doc"] == expected
            in_top += right
            sims.append(first["similarity"])
            lines.append(f"| {question} | {first['metadata']['doc']} > {first['metadata']['section']} | "
                         f"{first['similarity']:.3f} | {right} |")
        avg_len = sum(len(c["text"]) for c in chunks) // len(chunks)
        summary.append(f"| {size} | {len(chunks)} | {avg_len} | {top1}/5 | {in_top}/30 | {sum(sims) / len(sims):.3f} |")
    text = "\n".join(summary + lines)
    print(text)
    (config.BASE_DIR / "results").mkdir(exist_ok=True)
    (config.BASE_DIR / "results" / "chunk_sizes.md").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
