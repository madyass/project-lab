from scout.processing.scoring import rank_items, ranked_to_ideas, score_item


KEYWORDS = ["LLM agents", "prompt injection", "diffusion model", "VLA"]


def test_score_item_title_match():
    item = {"title": "Prompt Injection Attacks on LLM Agents", "abstract": ""}
    score = score_item(item, KEYWORDS)
    assert score >= 2


def test_score_item_abstract_match():
    item = {"title": "A New Method", "abstract": "We study diffusion model training dynamics."}
    score = score_item(item, KEYWORDS)
    assert score == 1


def test_score_item_no_match():
    item = {"title": "Quantum Computing Survey", "abstract": ""}
    score = score_item(item, KEYWORDS)
    assert score == 0


def test_score_item_case_insensitive():
    item = {"title": "DIFFUSION MODEL scaling", "abstract": ""}
    score = score_item(item, KEYWORDS)
    assert score == 1


def test_rank_items_order():
    items = [
        {"id": "1", "title": "Quantum stuff", "abstract": ""},
        {"id": "2", "title": "Prompt injection in diffusion model", "abstract": "LLM agents attack"},
        {"id": "3", "title": "VLA robot learning", "abstract": ""},
    ]
    ranked = rank_items(items, KEYWORDS)
    assert ranked[0]["id"] == "2"
    assert ranked[1]["id"] == "3"


def test_rank_items_empty():
    assert rank_items([], KEYWORDS) == []


def test_ranked_to_ideas_structure():
    items = [{"id": "arxiv:1", "title": "Test paper", "abstract": "abstract text", "url": "http://x.com", "source": "arxiv"}]
    ideas = ranked_to_ideas(items)
    assert len(ideas) == 1
    idea = ideas[0]
    assert "title" in idea
    assert "type" in idea
    assert "estimated_time" in idea
    assert "why" in idea
    assert isinstance(idea["plan"], list)
    assert len(idea["plan"]) == 3
    assert isinstance(idea["links"], list)


def test_ranked_to_ideas_oss_type():
    items = [{"id": "ghissue:1@repo/x", "title": "Fix bug", "abstract": "", "url": "http://github.com", "source": "github_issue"}]
    ideas = ranked_to_ideas(items)
    assert ideas[0]["type"] == "oss"


def test_ranked_to_ideas_medium_hint():
    items = [{"id": "arxiv:2", "title": "A large-scale benchmark for LLM agents", "abstract": "", "url": "", "source": "arxiv"}]
    ideas = ranked_to_ideas(items)
    assert ideas[0]["type"] == "medium"


def test_ranked_to_ideas_why_uses_abstract():
    abstract = "We propose a new method. It achieves state of the art."
    items = [{"id": "arxiv:3", "title": "Paper", "abstract": abstract, "url": "", "source": "arxiv"}]
    ideas = ranked_to_ideas(items)
    assert "new method" in ideas[0]["why"]


def test_ranked_to_ideas_source_specific_plan():
    gh_issue = [{"id": "ghissue:1@r/x", "title": "Fix", "abstract": "", "url": "", "source": "github_issue"}]
    arxiv_item = [{"id": "arxiv:1", "title": "Paper", "abstract": "", "url": "", "source": "arxiv"}]
    assert ranked_to_ideas(gh_issue)[0]["plan"] != ranked_to_ideas(arxiv_item)[0]["plan"]
