import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.schemas import GameIn

client = TestClient(app)


def test_root_redirects_to_login():
    resp = client.get("/", follow_redirects=False)
    assert resp.status_code == 302
    assert resp.headers["location"] == "/games"

    resp2 = client.get("/games", follow_redirects=False)
    assert resp2.status_code == 302
    assert resp2.headers["location"] == "/login"


def test_login_page_loads():
    resp = client.get("/login")
    assert resp.status_code == 200
    assert "Вход" in resp.text


def test_register_page_loads():
    resp = client.get("/register")
    assert resp.status_code == 200
    assert "Регистрация" in resp.text


def test_login_with_wrong_password():
    resp = client.post(
        "/api/login",
        data={"username": "admin", "password": "wrongpassword"},
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert resp.headers["location"] == "/login?error=wrong"


def test_admin_can_open_games_and_stat():
    login_resp = client.post(
        "/api/login",
        data={"username": "admin", "password": "12345"},
        follow_redirects=False,
    )
    assert login_resp.status_code == 302
    cookies = login_resp.cookies

    games_resp = client.get("/games", cookies=cookies)
    assert games_resp.status_code == 200
    assert "Каталог настольных игр" in games_resp.text

    stat_resp = client.get("/stat", cookies=cookies)
    assert stat_resp.status_code == 200
    assert "Статистика каталога" in stat_resp.text


def test_game_schema_validation():
    valid_game = GameIn(
        name="Тестовая игра",
        category_id=1,
        publisher_id=1,
        min_players=2,
        max_players=4,
        play_time=60,
        rating=8.5,
    )
    assert valid_game.rating == 8.5

    with pytest.raises(ValidationError):
        GameIn(
            name="Плохая игра",
            category_id=1,
            publisher_id=1,
            min_players=2,
            max_players=4,
            play_time=60,
            rating=15.0,  
        )
