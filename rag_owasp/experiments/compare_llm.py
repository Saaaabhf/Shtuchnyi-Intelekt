"""Додатково до етапу 0: порівняння швидкості і якості відповідей двох LLM на однакових фрагментах."""
import importlib
import json
import os
import sys
import time

import config
import step5_generate
from step4_retrieve import Retriever
from experiments.questions import IN_BASE


def main(models):
    retriever = Retriever()
    questions = [q for q, _ in IN_BASE]
    hits = {q: retriever.search(q) for q in questions}   # однаковий контекст для обох моделей
    results = {}
    for model in models:
        os.environ["LLM_MODEL"] = model
        importlib.reload(config)
        step5_generate.answer("розігрів", retriever, hits[questions[0]])   # завантаження моделі в пам'ять
        results[model] = []
        for q in questions:
            start = time.time()
            r = step5_generate.answer(q, retriever, hits[q])
            results[model].append({"question": q, "seconds": round(time.time() - start, 1),
                                   "answer": r["answer"], "sources": len(r["sources"]), "warnings": r["warnings"]})
            print(model, q, results[model][-1]["seconds"], "с")
    lines = ["| Запитання | " + " | ".join(f"{m}: час, с / джерел" for m in models) + " |",
             "|---|" + "---|" * len(models)]
    for i, q in enumerate(questions):
        lines.append(f"| {q} | " + " | ".join(f"{results[m][i]['seconds']} / {results[m][i]['sources']}" for m in models) + " |")
    lines.append("| **Середній час** | " + " | ".join(
        f"**{sum(r['seconds'] for r in results[m]) / len(questions):.1f}**" for m in models) + " |")
    for i, q in enumerate(questions):
        lines.append(f"\n### {q}")
        for m in models:
            lines.append(f"\n**{m}:**\n\n{results[m][i]['answer']}")
    text = "\n".join(lines)
    out = config.BASE_DIR / "results"
    out.mkdir(exist_ok=True)
    (out / "llm_compare.md").write_text(text + "\n", encoding="utf-8")
    (out / "llm_compare.json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:] or ["gemma3:4b", "gemma4:e4b"])
