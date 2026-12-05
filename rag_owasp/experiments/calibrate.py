"""Етап 4. Калібрування порогу MIN_SIMILARITY: найвища схожість для запитань з бази і сторонніх."""
import config
from step4_retrieve import Retriever, best_similarity
from experiments.questions import IN_BASE, OFF_TOPIC


def main():
    retriever = Retriever()
    rows = []
    for question, expected in IN_BASE:
        hits = retriever.search(question)
        rows.append(("з бази", question, best_similarity(hits), hits[0]["metadata"]["doc"], expected))
    for question in OFF_TOPIC:
        hits = retriever.search(question)
        rows.append(("стороннє", question, best_similarity(hits), hits[0]["metadata"]["doc"], "-"))

    low = min(r[2] for r in rows if r[0] == "з бази")
    high = max(r[2] for r in rows if r[0] == "стороннє")
    threshold = round((low + high) / 2, 2)

    lines = ["| Група | Запитання | Найвища схожість | Перший фрагмент з | Очікувалось |", "|---|---|---|---|---|"]
    lines += [f"| {g} | {q} | {s:.3f} | {d} | {e} |" for g, q, s, d, e in rows]
    lines += ["", f"Мінімум серед запитань з бази: {low:.3f}",
              f"Максимум серед сторонніх: {high:.3f}",
              f"Поріг посередині: MIN_SIMILARITY = {threshold}" if low > high
              else "Групи перетинаються, поріг між ними вибрати не можна"]
    text = "\n".join(lines)
    print(text)
    (config.BASE_DIR / "results").mkdir(exist_ok=True)
    (config.BASE_DIR / "results" / "calibration.md").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
