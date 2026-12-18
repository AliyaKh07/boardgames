from pydantic import BaseModel, ConfigDict, Field


class GameIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=120)
    category_id: int = Field(ge=1)
    publisher_id: int = Field(ge=1)
    min_players: int = Field(ge=1, le=20)
    max_players: int = Field(ge=1, le=20)
    play_time: int = Field(ge=5, le=1000)
    rating: float = Field(ge=0.0, le=10.0)


class GameOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category_id: int
    publisher_id: int
    min_players: int
    max_players: int
    play_time: int
    rating: float
