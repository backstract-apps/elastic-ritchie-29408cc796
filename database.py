

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-96465ac492424b329c334a4a4785cddd-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzgyMzEyMDksInAiOnsicm9hIjp7Im5zIjpbIjAxOWUwNmQ2LWU0MDEtN2JiNi04MzM3LTA5MzRmYmIwZTk3NyJdfSwicnciOnsibnMiOlsiMDE5ZTA2ZDYtZTQwMS03YmI2LTgzMzctMDkzNGZiYjBlOTc3Il19fSwicmlkIjoiNmI1YWQ2YjYtZjNhNi00MzFlLWI4ODItMjgzZTkzYWFlYWQzIn0.4tjNQPwGJW6v8Vomak5cpOXcsI4JftGAwmJ2lBJ9Jt2lOtm_hwSPwZHuBdC8EMsrZhKKnGKf0PV_IZV_VZg3Dg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

