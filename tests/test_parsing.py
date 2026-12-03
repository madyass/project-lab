from datetime import datetime, timezone

from scout.sources.arxiv import _parse_feed
from scout.sources.huggingface import _parse

ARXIV_SAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/2401.00001v1</id>
    <title>Prompt Injection in LLM Agents</title>
    <summary>We study adversarial prompt injection attacks.</summary>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/2401.00002v2</id>
    <title>VLA Models for Robot Manipulation</title>
    <summary>Vision-language-action models for dexterous manipulation.</summary>
  </entry>
</feed>"""

ARXIV_MISSING_FIELDS = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <summary>No id or title here</summary>
  </entry>
</feed>"""


def test_arxiv_parse_basic():
    items = _parse_feed(ARXIV_SAMPLE)
    assert len(items) == 2
    assert items[0]["id"] == "arxiv:2401.00001v1"
    assert items[0]["title"] == "Prompt Injection in LLM Agents"
    assert "adversarial" in items[0]["abstract"]
    assert items[0]["url"] == "https://arxiv.org/abs/2401.00001v1"
    assert items[0]["source"] == "arxiv"


def test_arxiv_parse_second_entry():
    items = _parse_feed(ARXIV_SAMPLE)
    assert items[1]["id"] == "arxiv:2401.00002v2"
    assert "VLA" in items[1]["title"]


def test_arxiv_parse_missing_fields():
    items = _parse_feed(ARXIV_MISSING_FIELDS)
    assert items == []


def test_arxiv_parse_empty_feed():
    empty = '<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom"></feed>'
    items = _parse_feed(empty)
    assert items == []


def test_hf_parse_basic():
    cutoff = datetime(2020, 1, 1, tzinfo=timezone.utc)
    data = [
        {
            "publishedAt": "2024-01-15T12:00:00Z",
            "paper": {
                "id": "2401.00123",
                "title": "Diffusion Model Scaling",
                "summary": "We scale diffusion models.",
            },
        }
    ]
    items = _parse(data, cutoff)
    assert len(items) == 1
    assert items[0]["id"] == "hf:2401.00123"
    assert items[0]["title"] == "Diffusion Model Scaling"
    assert items[0]["source"] == "huggingface"
    assert "huggingface.co/papers" in items[0]["url"]


def test_hf_parse_filters_old():
    cutoff = datetime(2024, 6, 1, tzinfo=timezone.utc)
    data = [
        {
            "publishedAt": "2024-01-15T12:00:00Z",
            "paper": {"id": "old:1", "title": "Old paper", "summary": ""},
        }
    ]
    items = _parse(data, cutoff)
    assert items == []


def test_hf_parse_missing_id_skipped():
    cutoff = datetime(2020, 1, 1, tzinfo=timezone.utc)
    data = [{"publishedAt": "2024-01-15T12:00:00Z", "paper": {"title": "No ID"}}]
    items = _parse(data, cutoff)
    assert items == []
