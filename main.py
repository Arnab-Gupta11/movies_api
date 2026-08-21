from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import exc
from typing import List, Literal

import models
import schemas
from database import engine, SessionLocal

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/movies", response_model=List[schemas.Movie])
def get_movies(db: Session = Depends(get_db)):
    return db.query(models.Movie).all()

@app.get("/movies/sort", response_model=List[schemas.Movie])
def sort_movies(
    sort_by: Literal["duration", "rating"] = Query("rating"),
    order: Literal["asc", "desc"] = Query("desc"),
    db: Session = Depends(get_db)
):
    query = db.query(models.Movie)
    if sort_by == "duration":
        if order == "asc":
            query = query.order_by(models.Movie.duration.asc())
        else:
            query = query.order_by(models.Movie.duration.desc())
    else:
        if order == "asc":
            query = query.order_by(models.Movie.rating.asc())
        else:
            query = query.order_by(models.Movie.rating.desc())
    
    return query.all()

@app.get("/movies/{movie_id}", response_model=schemas.Movie)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    db_movie = db.query(models.Movie).filter(models.Movie.movie_id == movie_id).first()
    if db_movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")
    return db_movie

@app.post("/create_movies", response_model=schemas.Movie, status_code=201)
def create_movie(movie: schemas.MovieCreate, db: Session = Depends(get_db)):
    db_movie = db.query(models.Movie).filter(models.Movie.movie_id == movie.movie_id).first()
    if db_movie:
        raise HTTPException(status_code=400, detail="Movie with this movie_id already exists")
    
    db_movie = models.Movie(**movie.model_dump())
    db.add(db_movie)
    try:
        db.commit()
        db.refresh(db_movie)
    except exc.IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database integrity error")
    return db_movie

@app.put("/movies/{movie_id}", response_model=schemas.Movie)
def update_movie(movie_id: int, movie: schemas.MovieUpdate, db: Session = Depends(get_db)):
    db_movie = db.query(models.Movie).filter(models.Movie.movie_id == movie_id).first()
    if not db_movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    
    for key, value in movie.model_dump().items():
        setattr(db_movie, key, value)
        
    db.commit()
    db.refresh(db_movie)
    return db_movie

@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int, db: Session = Depends(get_db)):
    db_movie = db.query(models.Movie).filter(models.Movie.movie_id == movie_id).first()
    if not db_movie:
        raise HTTPException(status_code=404, detail="Movie not found")
        
    db.delete(db_movie)
    db.commit()
    return {"message": "Movie deleted successfully"}
