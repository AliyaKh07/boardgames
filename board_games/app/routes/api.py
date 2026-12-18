from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.db_api import delete_game_by_id
from app.dependencies import require_role
from app.models.games import Games
from app.models.users import Users
from app.schemas import GameIn, GameOut

router = APIRouter()


@router.post("/api/games", response_model=GameOut, status_code=201)
def create_game(
    payload: GameIn,
    db: Session = Depends(get_db),
    user: Users = Depends(require_role("admin")),
):
    if payload.min_players > payload.max_players:
        raise HTTPException(
            status_code=400,
            detail="min_players не может быть больше max_players",
        )
    game = Games(**payload.model_dump(), updated_by_id=user.id)
    db.add(game)
    db.commit()
    db.refresh(game)
    return game


@router.delete("/api/games/{game_id}")
def delete_game(
    game_id: int,
    db: Session = Depends(get_db),
    user: Users = Depends(require_role("admin")),
):
    deleted = delete_game_by_id(db, game_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Игра не найдена")
    return {"status": "deleted", "id": game_id}
