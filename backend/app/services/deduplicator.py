import Levenshtein


def title_similarity(title1: str, title2: str) -> float:
    if not title1 or not title2:
        return 0.0
    return float(Levenshtein.ratio(title1.lower(), title2.lower()))


def is_duplicate(title1: str, title2: str, threshold: float = 0.85) -> bool:
    return title_similarity(title1, title2) > threshold


def deduplicate_articles(articles: list[dict]) -> list[dict]:
    seen = []
    result = []
    for art in articles:
        title = art.get("title", "")
        dup = False
        for s in seen:
            if is_duplicate(title, s):
                dup = True
                break
        if not dup:
            seen.append(title)
            result.append(art)
    return result
