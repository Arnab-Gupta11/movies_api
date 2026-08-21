from pydantic import BaseModel, Field
from typing import Literal

Genre = Literal["action", "comedy", "drama", "thriller"]

class MovieBase(BaseModel):
    title: str
    director: str
    genre: Genre
    duration: int = Field(..., gt=0)
    rating: float = Field(..., ge=0, le=5)

class MovieCreate(MovieBase):
    movie_id: int

class MovieUpdate(MovieBase):
    pass

class Movie(MovieBase):
    movie_id: int

    class Config:
        from_attributes = True
