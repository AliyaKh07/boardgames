from fastapi import Request, APIRouter, Form
from fastapi.params import Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.db_api import get_game_by_id, get_game_stats, update_game_by_id
from app.dependencies import require_user, require_role
from app.models.categories import Categories
from app.models.games import Games
from app.models.publishers import Publishers
from app.models.users import Users
from app.templates import templates

router = APIRouter()


@router.get("/", response_class=RedirectResponse)
def root():
    return RedirectResponse("/games", status_code=302)


@router.get("/games/create", response_class=HTMLResponse)
def get_create_game_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_role("admin")),
):
    categories = db.scalars(select(Categories).order_by(Categories.name)).all()
    publishers = db.scalars(select(Publishers).order_by(Publishers.name)).all()
    return templates.TemplateResponse(
        request=request,
        name="game_new.html",
        context={
            "categories": categories,
            "publishers": publishers,
            "user": user,
        },
    )


@router.get("/games/{game_id}", response_class=HTMLResponse)
def game_info(
    game_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
):
    game = get_game_by_id(db, game_id)
    return templates.TemplateResponse(
        request=request,
        name="game.html",
        context={
            "game": game,
            "user": user,
        },
    )


@router.get("/games/{game_id}/edit", response_class=HTMLResponse)
def game_edit_page(
    game_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_role("moderator")),
):
    game = get_game_by_id(db, game_id)
    categories = db.scalars(select(Categories).order_by(Categories.name)).all()
    publishers = db.scalars(select(Publishers).order_by(Publishers.name)).all()
    return templates.TemplateResponse(
        request=request,
        name="game_edit.html",
        context={
            "game": game,
            "categories": categories,
            "publishers": publishers,
            "user": user,
        },
    )


@router.post("/games/{game_id}/edit", response_class=RedirectResponse)
def game_edit(
    game_id: int,
    db: Session = Depends(get_db),
    name: str = Form(),
    category_id: int = Form(),
    publisher_id: int = Form(),
    min_players: int = Form(),
    max_players: int = Form(),
    play_time: int = Form(),
    rating: float = Form(),
    user: Users = Depends(require_role("moderator")),
):
    game_data = {
        "name": name.strip(),
        "category_id": category_id,
        "publisher_id": publisher_id,
        "min_players": min_players,
        "max_players": max_players,
        "play_time": play_time,
        "rating": rating,
    }
    update_game_by_id(db, game_id, game_data, user_id=user.id)
    return RedirectResponse(f"/games/{game_id}/edit?msg=saved", status_code=302)


@router.get("/games", response_class=HTMLResponse)
def games_list(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
):
    games = db.scalars(select(Games).order_by(Games.id)).all()
    return templates.TemplateResponse(
        request=request,
        name="games.html",
        context={
            "games": games,
            "user": user,
        },
    )


@router.get("/stat", response_class=HTMLResponse)
def stat_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
):
    stats = get_game_stats(db)
    return templates.TemplateResponse(
        request=request,
        name="stat.html",
        context={
            "stats": stats,
            "user": user,
        },
    )
