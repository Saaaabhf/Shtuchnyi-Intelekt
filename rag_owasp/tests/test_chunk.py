"""Тести етапу 2 (чанкінг). Ollama і ChromaDB не потрібні."""
import pytest

import config
import step2_chunk as sc

DOC = """---
title: Test Cheat Sheet
slug: test-sheet
url: https://example.org/Test.html
topic: testing
---

# Test Cheat Sheet

## Introduction

Some intro text.

## Use Case

First.

### Use Case

Second.

## Use Case

Third.

## Code Example

```python
# це коментар, а не заголовок
print("hello")
```

## References

- something that must be skipped
"""


def test_parse_document_reads_metadata():
    meta, body = sc.parse_document(DOC)
    assert meta["slug"] == "test-sheet"
    assert body.lstrip().startswith("# Test Cheat Sheet")


def test_parse_document_with_bom():
    meta, _ = sc.parse_document(chr(0xFEFF) + DOC)
    assert meta["title"] == "Test Cheat Sheet"


def test_parse_document_without_required_field():
    with pytest.raises(ValueError, match="url"):
        sc.parse_document(DOC.replace("url: https://example.org/Test.html\n", ""))


def test_parse_document_without_metadata():
    with pytest.raises(ValueError):
        sc.parse_document("# Title\n\ntext")


def test_slugify_and_clean_heading():
    assert sc.slugify("Use of authentication protocols that require no password") == \
        "use-of-authentication-protocols-that-require-no-password"
    assert sc.clean_heading("Using `C\\#` and [link](http://x)") == "Using C# and link"


def test_heading_inside_code_is_not_a_section():
    _, body = sc.parse_document(DOC)
    paths = [s["path"] for s in sc.split_sections(body)]
    assert not any("це коментар" in p for p in paths)


def test_duplicate_headings_get_unique_anchors():
    # у початковому коді третій однаковий заголовок знову отримував use-case_1
    _, body = sc.parse_document(DOC)
    anchors = [s["anchor"] for s in sc.split_sections(body) if s["anchor"].startswith("use-case")]
    assert anchors == ["use-case", "use-case_1", "use-case_2"]


def test_references_are_skipped():
    chunks = sc.chunk_document(DOC)
    assert not any("must be skipped" in c["text"] for c in chunks)


def test_chunk_ids_unique_and_metadata():
    chunks = sc.chunk_document(DOC)
    ids = [c["id"] for c in chunks]
    assert len(ids) == len(set(ids))
    code = [c for c in chunks if c["metadata"]["has_code"]]
    assert len(code) == 1 and code[0]["metadata"]["url"].endswith("#code-example")
    assert all(c["text"].startswith("Test Cheat Sheet | Section: ") for c in chunks)


def test_split_blocks_keeps_code_block_whole():
    text = "para one\n\n```\nline1\n\nline2\n```\n\npara two"
    blocks = sc.split_blocks(text)
    assert blocks == ["para one", "```\nline1\n\nline2\n```", "para two"]


def test_pack_respects_limit_and_overlap():
    units = ["a" * 40, "b" * 40, "c" * 40, "d" * 40]
    chunks = sc.pack(units, max_len=90, overlap=45)
    assert all(len(c) <= 90 for c in chunks)
    assert chunks[1].startswith("b" * 40)   # останній блок попереднього чанка повторюється


def test_fit_long_code_keeps_fences():
    code = "```python\n" + "\n".join(f"x{i} = {i}" for i in range(300)) + "\n```"
    parts = sc.fit(code, 300)
    assert len(parts) > 1
    assert all(p.startswith("```python\n") and p.endswith("\n```") and len(p) <= 300 for p in parts)


def test_real_documents():
    # перевірка на підготовлених шпаргалках з data/docs
    if not list(config.DOCS_DIR.glob("*.md")):
        pytest.skip("немає data/docs")
    chunks = sc.load_documents()
    ids = [c["id"] for c in chunks]
    assert len(ids) == len(set(ids))
    assert all(len(c["text"]) <= config.CHUNK_SIZE for c in chunks)
    assert all(c["text"].count("```") % 2 == 0 for c in chunks)
    assert len({c["metadata"]["doc"] for c in chunks}) == len(list(config.DOCS_DIR.glob("*.md")))
