import json
import tempfile
from pathlib import Path

from scout.processing.dedup import filter_new, load_seen, save_seen


def test_filter_new_removes_seen():
    seen = {"arxiv:1234", "hf:abcd"}
    items = [
        {"id": "arxiv:1234", "title": "Old paper"},
        {"id": "arxiv:9999", "title": "New paper"},
    ]
    result = filter_new(items, seen)
    assert len(result) == 1
    assert result[0]["id"] == "arxiv:9999"


def test_filter_new_empty_seen():
    seen: set = set()
    items = [{"id": "arxiv:1111"}, {"id": "hf:2222"}]
    result = filter_new(items, seen)
    assert len(result) == 2


def test_filter_new_all_seen():
    seen = {"arxiv:1111", "hf:2222"}
    items = [{"id": "arxiv:1111"}, {"id": "hf:2222"}]
    result = filter_new(items, seen)
    assert result == []


def test_load_seen_missing_file():
    seen = load_seen(Path("/tmp/nonexistent_scout_seen_xyz.json"))
    assert seen == set()


def test_save_and_load_roundtrip():
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        tmp_path = Path(f.name)
    seen = {"existing:1"}
    new_items = [{"id": "new:2"}, {"id": "new:3"}]
    save_seen(new_items, seen, tmp_path)
    loaded = load_seen(tmp_path)
    assert "existing:1" in loaded
    assert "new:2" in loaded
    assert "new:3" in loaded
    tmp_path.unlink()


def test_save_seen_creates_parent_dir():
    with tempfile.TemporaryDirectory() as tmpdir:
        path = Path(tmpdir) / "subdir" / "seen.json"
        save_seen([{"id": "x:1"}], set(), path)
        assert path.exists()
        data = json.loads(path.read_text())
        assert "x:1" in data["ids"]
