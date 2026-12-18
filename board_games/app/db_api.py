from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.games import Games


def get_game_by_id(db: Session, game_id: int) -> Games | None:
    return db.scalar(select(Games).where(Games.id == game_id))


def get_game_stats(db: Session):
    stats = []
    for label, column in (
        ("Рейтинг (0-10)", Games.rating),
        ("Время партии (мин)", Games.play_time),
        ("Макс. игроков", Games.max_players),
    ):
        row = db.execute(
            select(func.avg(column), func.max(column), func.min(column))
        ).one()

        stats.append({
            "metric": label,
            "avg": round(float(row[0]), 2) if row[0] is not None else 0,
            "max": row[1] if row[1] is not None else 0,
            "min": row[2] if row[2] is not None else 0,
        })

    return stats


def update_game_by_id(db: Session, game_id: int, game_data: dict, user_id: int | None = None):
    game = get_game_by_id(db, game_id)
    if game is None:
        return None
    game.name = game_data["name"]
    game.category_id = game_data["category_id"]
    game.publisher_id = game_data["publisher_id"]
    game.min_players = game_data["min_players"]
    game.max_players = game_data["max_players"]
    game.play_time = game_data["play_time"]
    game.rating = game_data["rating"]
    game.updated_by_id = user_id
    db.commit()
    return game


def delete_game_by_id(db: Session, game_id: int) -> bool:
    game = get_game_by_id(db, game_id)
    if game is None:
        return False
    db.delete(game)
    db.commit()
    return True
