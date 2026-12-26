"""Tests for plato-papers — paper management, search, citations and export."""
import pytest

from plato_papers.papers import (
    Citation,
    LiteratureReview,
    Paper,
    PaperManager,
    PaperStatus,
    PaperType,
)


@pytest.fixture
def manager():
    return PaperManager()


def make_paper(pid="p1", title="Constraint Theory", **kwargs):
    defaults = {
        "id": pid,
        "title": title,
        "authors": ["Ada Lovelace"],
        "year": 2024,
        "abstract": "A paper about Pythagorean triples and rooms.",
        "paper_type": PaperType.RESEARCH,
        "tags": ["constraint-theory"],
        "domain": "theory",
    }
    defaults.update(kwargs)
    return Paper(**defaults)


def test_add_and_get(manager):
    paper = make_paper()
    manager.add(paper)
    assert manager.get("p1") is paper
    assert manager.get("nope") is None


def test_unread_paper_enters_reading_queue(manager):
    manager.add(make_paper())
    assert manager.stats["reading_queue"] == 1


def test_search_matches_title(manager):
    manager.add(make_paper(title="Pythagorean Triples"))
    assert len(manager.search("pythagorean")) == 1


def test_search_matches_abstract(manager):
    manager.add(make_paper(title="Unrelated", abstract="about rooms and tiles"))
    assert len(manager.search("rooms")) == 1


def test_search_matches_tag(manager):
    manager.add(make_paper(title="Unrelated", abstract="nothing", tags=["golden"]))
    assert len(manager.search("golden")) == 1


def test_search_respects_limit(manager):
    for i in range(5):
        manager.add(make_paper(pid=f"p{i}", title=f"Constraint Theory {i}"))
    assert len(manager.search("constraint", limit=2)) == 2


def test_search_with_no_match(manager):
    manager.add(make_paper())
    assert manager.search("nonexistentkeyword") == []


def test_by_status(manager):
    manager.add(make_paper())
    assert len(manager.by_status(PaperStatus.UNREAD)) == 1
    assert manager.by_status(PaperStatus.READING) == []


def test_by_domain(manager):
    manager.add(make_paper(domain="theory"))
    assert len(manager.by_domain("theory")) == 1


def test_by_author_is_case_insensitive(manager):
    manager.add(make_paper(authors=["Ada Lovelace"]))
    assert len(manager.by_author("ada")) == 1


def test_by_tag(manager):
    manager.add(make_paper(tags=["golden"]))
    assert len(manager.by_tag("golden")) == 1


def test_most_cited(manager):
    manager.add(make_paper(pid="p1"))
    manager.add(make_paper(pid="p2"))
    manager.add_citation("p2", "p1")
    manager.add_citation("p2", "p1")
    assert manager.most_cited(n=1)[0].id == "p1"


def test_add_citation_updates_counters(manager):
    manager.add(make_paper(pid="p1"))
    manager.add(make_paper(pid="p2"))
    manager.add_citation("p2", "p1", context="because")
    assert manager.get("p1").citations_in == 1
    assert manager.get("p2").citations_out == ["p1"]


def test_citation_graph(manager):
    manager.add(make_paper(pid="p1"))
    manager.add(make_paper(pid="p2"))
    manager.add_citation("p2", "p1")
    graph = manager.citation_graph("p1")
    assert graph["incoming"] == ["p2"]
    assert graph["outgoing"] == []
    assert graph["total"] == 1


def test_next_to_read(manager):
    manager.add(make_paper(pid="p1", relevance_score=0.1))
    manager.add(make_paper(pid="p2", relevance_score=0.9))
    assert manager.next_to_read(n=1)[0].id == "p2"


def test_mark_reading_removes_from_queue(manager):
    manager.add(make_paper())
    manager.mark_reading("p1")
    assert manager.get("p1").status is PaperStatus.READING
    assert manager.get("p1").read_at > 0
    assert manager.next_to_read() == []


def test_add_insight_annotates_reading_paper(manager):
    manager.add(make_paper())
    manager.mark_reading("p1")
    manager.add_insight("p1", "the key idea")
    assert manager.get("p1").key_insights == ["the key idea"]
    assert manager.get("p1").status is PaperStatus.ANNOTATED


def test_add_insight_to_unread_paper_keeps_status(manager):
    manager.add(make_paper())
    manager.add_insight("p1", "note")
    assert manager.get("p1").status is PaperStatus.UNREAD


def test_set_summary(manager):
    manager.add(make_paper())
    manager.set_summary("p1", "a summary")
    assert manager.get("p1").summary == "a summary"
    assert manager.get("p1").status is PaperStatus.SUMMARIZED


def test_create_review(manager):
    review = manager.create_review("constraint theory", ["p1", "p2"])
    assert isinstance(review, LiteratureReview)
    assert review.topic == "constraint theory"
    assert review.papers == ["p1", "p2"]
    assert manager.stats["reviews"] == 1


def test_tags_counts(manager):
    manager.add(make_paper(pid="p1", tags=["a", "b"]))
    manager.add(make_paper(pid="p2", tags=["a"]))
    counts = manager.tags()
    assert counts["a"] == 2
    assert counts["b"] == 1


def test_authors_counts(manager):
    manager.add(make_paper(pid="p1", authors=["Ada Lovelace"]))
    assert manager.authors()["Ada Lovelace"] == 1


def test_domains_counts(manager):
    manager.add(make_paper(pid="p1", domain="theory"))
    assert manager.domains()["theory"] == 1


def test_stats(manager):
    manager.add(make_paper())
    manager.add_citation("p2", "p1")
    stats = manager.stats
    assert stats["papers"] == 1
    assert stats["citations"] == 1
    assert stats["statuses"] == {"unread": 1}


def test_citation_dataclass_defaults():
    citation = Citation(source_paper="a", target_paper="b")
    assert citation.strength == 0.5
