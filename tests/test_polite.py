from src.scrapers import polite


def test_cache_path_is_stable():
    a = polite._cache_path("https://example.com/a")
    assert a == polite._cache_path("https://example.com/a")
    assert a != polite._cache_path("https://example.com/b")


def test_fetch_uses_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(polite, "CACHE_DIR", tmp_path)
    url = "https://example.com/x"
    polite._cache_path(url).write_text("cached", encoding="utf-8")
    assert polite.fetch(url) == "cached"