from sqlalchemy import Column, Integer, String, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from .db import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    github_username = Column(String(100), unique=True, index=True)
    followers = Column(Integer, default=0)
    following = Column(Integer, default=0)
    public_repos = Column(Integer, default=0)
    developer_score = Column(Integer, default=0)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    repositories = relationship("Repository", back_populates="user")
    analytics = relationship("Analytics", back_populates="user")

class Repository(Base):
    __tablename__ = "repositories"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    repo_name = Column(String(255))
    stars = Column(Integer, default=0)
    forks = Column(Integer, default=0)
    language = Column(String(100))
    commits = Column(Integer, default=0)
    contributors = Column(Integer, default=0)
    quality_score = Column(Integer, default=0)

    user = relationship("User", back_populates="repositories")

class Analytics(Base):
    __tablename__ = "analytics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    consistency_score = Column(Integer, default=0)
    impact_score = Column(Integer, default=0)
    health_score = Column(Integer, default=0)
    last_updated = Column(TIMESTAMP, default=datetime.utcnow)

    user = relationship("User", back_populates="analytics")
