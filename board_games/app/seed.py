import hashlib

from sqlalchemy import select, func

from app.database import Base, engine, SessionLocal
from app.models.categories import Categories
from app.models.publishers import Publishers
from app.models.games import Games
from app.models.users import Users

DEFAULT_CATEGORIES = ["Стратегия", "Экономическая", "Кооперативная", "Карточная", "Вечеринка"]

DEFAULT_CATEGORIES = ["Вечеринка", "Карточная", "Экономическая", "Ассоциации", "Ловкость"]

DEFAULT_PUBLISHERS = [
    ("Tactic", "Финляндия"),
    ("Hasbro", "США"),
    ("Mattel", "США"),
    ("Cosmodrome Games", "Россия"),
    ("Экономикус", "Россия"),
    ("Hobby World", "Россия"),
]

DEFAULT_GAMES = [
    ("Элиас (Alias)", "Вечеринка", "Tactic", 4, 16, 60, 7.6),
    ("Монополия", "Экономическая", "Hasbro", 2, 6, 90, 6.8),
    ("Уно (UNO)", "Карточная", "Mattel", 2, 10, 20, 7.1),
    ("Имаджинариум", "Ассоциации", "Cosmodrome Games", 4, 7, 45, 7.8),
    ("Бункер", "Вечеринка", "Экономикус", 4, 16, 45, 8.2),
    ("Дженга (Jenga)", "Ловкость", "Hasbro", 1, 8, 20, 7.4),
    ("Мафия", "Вечеринка", "Hobby World", 6, 16, 45, 7.9),
    ("Крокодил", "Ассоциации", "Hobby World", 4, 16, 30, 7.3),
]


USERS = [
    ("admin", hashlib.sha256("12345".encode()).hexdigest(), "admin"),
    ("moderator", hashlib.sha256("qwerty".encode()).hexdigest(), "moderator"),
    ("user", hashlib.sha256("asdfg".encode()).hexdigest(), "user"),
]


def init_db():
    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        if db.scalar(select(func.count()).select_from(Users)) == 0:
            for username, password, role in USERS:
                db.add(Users(username=username, password=password, role=role))
            db.commit()

        if db.scalar(select(func.count()).select_from(Categories)) == 0:
            for name in DEFAULT_CATEGORIES:
                db.add(Categories(name=name))
            db.commit()

        if db.scalar(select(func.count()).select_from(Publishers)) == 0:
            for name, country in DEFAULT_PUBLISHERS:
                db.add(Publishers(name=name, country=country))
            db.commit()

        if db.scalar(select(func.count()).select_from(Games)) == 0:
            cat_map = {c.name: c.id for c in db.scalars(select(Categories)).all()}
            pub_map = {p.name: p.id for p in db.scalars(select(Publishers)).all()}
            for name, cat_name, pub_name, min_p, max_p, play_time, rating in DEFAULT_GAMES:
                db.add(
                    Games(
                        name=name,
                        category_id=cat_map[cat_name],
                        publisher_id=pub_map[pub_name],
                        min_players=min_p,
                        max_players=max_p,
                        play_time=play_time,
                        rating=rating,
                    )
                )
            db.commit()
