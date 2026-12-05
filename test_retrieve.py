"""Тести етапу 4 без векторної бази: розбір запиту і поріг схожості."""
import config
from step4_retrieve import best_similarity, is_relevant, parse_query

DOCS = {"password-storage": "Password Storage Cheat Sheet", "sql-injection": "SQL Injection Prevention Cheat Sheet"}


def test_mention_is_removed_from_query():
    text, chosen = parse_query("@password-storage Що таке pepper?", DOCS)
    assert text == "Що таке pepper?"
    assert chosen == ["password-storage"]


def test_unknown_mention_stays_in_text():
    text, chosen = parse_query("@unknown як захиститись?", DOCS)
    assert text == "@unknown як захиститись?"
    assert chosen == []


def test_full_title_selects_document():
    _, chosen = parse_query("Що радить SQL Injection Prevention Cheat Sheet?", DOCS)
    assert chosen == ["sql-injection"]


def test_email_is_not_a_mention():
    _, chosen = parse_query("пошта admin@password-storage.com", DOCS)
    assert chosen == []


def test_threshold():
    hits = [{"similarity": config.MIN_SIMILARITY + 0.01}, {"similarity": 0.1}]
    assert best_similarity(hits) == config.MIN_SIMILARITY + 0.01
    assert is_relevant(hits)
    assert not is_relevant([{"similarity": config.MIN_SIMILARITY - 0.01}])
    assert not is_relevant([])
