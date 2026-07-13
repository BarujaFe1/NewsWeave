from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from app.database import get_db
from app.models.user import User
from app.services.categories import (
    default_enabled_categories,
    normalize_categories,
)
from app.services.generator import invalidate_today_briefing

router = APIRouter()


class UserProfileSchema(BaseModel):
    name: str = "Assinante"
    location: str = ""
    religion: str | None = None
    music_taste: list[str] = []
    football_team: str | None = None
    follow_football: bool = False
    follow_tennis: bool = False
    follow_formula1: bool = False
    follow_esports: bool = False
    follow_us_sports: bool = False
    political_lean: str = "none"
    follow_brasilia: bool = False
    follow_stf: bool = False
    follow_economy: bool = False
    investor_profile: str = "conservative"
    follow_crypto: bool = False
    follow_stocks: bool = False
    follow_macro: bool = False
    follow_biotech: bool = False
    follow_reits: bool = False
    tech_enthusiast: bool = False
    pc_gamer: bool = False
    follow_ai: bool = False
    follow_startups: bool = False
    follow_smartphones: bool = False
    follows_gta: bool = False
    follows_lol: bool = False
    follows_fps: bool = False
    follows_rpg: bool = False
    biohacker: bool = False
    follow_longevity: bool = False
    follow_nutrition: bool = False
    follow_fitness: bool = False
    tone_preference: str = "casual"
    use_emojis: bool = True
    use_gifs: bool = False
    stoic_quotes: bool = False
    language: str = "pt-BR"
    city: str | None = None
    follow_local_news: bool = False
    follow_science: bool = False
    follow_environment: bool = False
    follow_crime: bool = False
    follow_culture: bool = False
    follow_streaming: bool = False
    follow_movies: bool = False
    follow_music_news: bool = False
    enabled_categories: list[str] = Field(default_factory=default_enabled_categories)


class ProfileUpdateSchema(BaseModel):
    enabled_categories: list[str] | None = None
    stoic_quotes: bool | None = None
    tone_preference: str | None = None
    name: str | None = None


def _serialize_user(user: User) -> dict:
    data = {c.name: getattr(user, c.name) for c in user.__table__.columns}
    data["enabled_categories"] = normalize_categories(data.get("enabled_categories"))
    return data


@router.post("/profile")
def create_profile(data: UserProfileSchema, db: Session = Depends(get_db)):
    payload = data.model_dump()
    payload["enabled_categories"] = normalize_categories(payload.get("enabled_categories"))
    user = User(**payload)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "message": "Perfil criado com sucesso"}


@router.get("/profile/{user_id}")
def get_profile(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return _serialize_user(user)


@router.patch("/profile/{user_id}")
def update_profile(user_id: int, data: ProfileUpdateSchema, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    updates = data.model_dump(exclude_unset=True)
    if "enabled_categories" in updates and updates["enabled_categories"] is not None:
        updates["enabled_categories"] = normalize_categories(updates["enabled_categories"])

    categories_changed = "enabled_categories" in updates

    for key, value in updates.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)

    # Category changes must invalidate today's cached briefing so /sources feels live.
    if categories_changed:
        invalidate_today_briefing(db, user_id)

    return _serialize_user(user)
