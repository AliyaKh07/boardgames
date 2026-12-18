from typing import Optional

from sqlalchemy import String, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.categories import Categories
from app.models.publishers import Publishers
from app.models.users import Users


class Games(Base):
    __tablename__ = "games"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    publisher_id: Mapped[int] = mapped_column(ForeignKey("publishers.id"))
    min_players: Mapped[int] = mapped_column(default=1)
    max_players: Mapped[int] = mapped_column(default=4)
    play_time: Mapped[int] = mapped_column(default=60)
    rating: Mapped[float] = mapped_column(Float, default=0.0)

    updated_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))

    category: Mapped[Categories] = relationship()
    publisher: Mapped[Publishers] = relationship()
    updated_by: Mapped[Optional[Users]] = relationship()
