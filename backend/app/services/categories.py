"""Canonical news categories used by sources.json, ranking and the settings UI."""

ALL_CATEGORIES: list[str] = [
    "economia",
    "politica",
    "tech",
    "games",
    "esportes",
    "mundo",
    "saude",
    "local_sp",
]

CATEGORY_LABELS: dict[str, str] = {
    "economia": "Economia & Mercado",
    "politica": "Política",
    "tech": "Tecnologia",
    "games": "Games",
    "esportes": "Esportes",
    "mundo": "Mundo",
    "saude": "Saúde",
    "local_sp": "Local (SP)",
}


def default_enabled_categories() -> list[str]:
    return list(ALL_CATEGORIES)


def normalize_categories(raw) -> list[str]:
    if not raw:
        return default_enabled_categories()
    if isinstance(raw, str):
        return default_enabled_categories()
    cleaned = [c for c in raw if c in ALL_CATEGORIES]
    return cleaned or default_enabled_categories()
