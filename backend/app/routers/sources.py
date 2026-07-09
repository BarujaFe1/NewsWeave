from fastapi import APIRouter
from app.services.ingestor import load_sources
from app.services.categories import ALL_CATEGORIES, CATEGORY_LABELS

router = APIRouter()


@router.get("/sources")
def list_sources():
    catalog = load_sources()
    return {
        "categories": [
            {
                "id": cat,
                "label": CATEGORY_LABELS.get(cat, cat),
                "feeds": catalog.get(cat, []),
                "feed_count": len(catalog.get(cat, [])),
            }
            for cat in ALL_CATEGORIES
            if cat in catalog
        ]
    }
