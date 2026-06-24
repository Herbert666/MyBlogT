from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from app.database import Base
import re


def reading_time(text: str) -> int:
    words = len(re.sub(r"\s+", "", text))
    return max(1, round(words / 400))


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, nullable=False, index=True)
    content = Column(Text, nullable=False)
    cover_image = Column(String(500), default="")
    tags = Column(String(500), default="")
    published = Column(Boolean, default=False)
    views = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "slug": self.slug,
            "content": self.content,
            "cover_image": self.cover_image,
            "tags": self.tags.split(",") if self.tags else [],
            "published": self.published,
            "views": self.views,
            "reading_time": reading_time(self.content),
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M") if self.created_at else "",
            "updated_at": self.updated_at.strftime("%Y-%m-%d %H:%M") if self.updated_at else "",
            "created_at_date": self.created_at.strftime("%Y-%m-%d") if self.created_at else "",
            "created_at_year": self.created_at.strftime("%Y") if self.created_at else "",
            "created_at_month": self.created_at.strftime("%m") if self.created_at else "",
        }


class Profile(Base):
    __tablename__ = "profile"

    id = Column(Integer, primary_key=True, default=1)
    name = Column(String(100), default="")
    title = Column(String(200), default="")
    bio = Column(Text, default="")
    avatar = Column(String(500), default="")
    skills = Column(String(1000), default="")
    company = Column(String(200), default="")
    location = Column(String(200), default="")
    email = Column(String(200), default="")
    github = Column(String(200), default="")
    linkedin = Column(String(200), default="")
    twitter = Column(String(200), default="")
    website = Column(String(200), default="")

    def to_dict(self):
        return {
            "name": self.name,
            "title": self.title,
            "bio": self.bio,
            "avatar": self.avatar,
            "skills": [s.strip() for s in self.skills.split(",") if s.strip()] if self.skills else [],
            "company": self.company,
            "location": self.location,
            "email": self.email,
            "github": self.github,
            "linkedin": self.linkedin,
            "twitter": self.twitter,
            "website": self.website,
        }


class Newsletter(Base):
    __tablename__ = "newsletters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    sent_at = Column(DateTime, default=None, nullable=True)
    recipient_count = Column(Integer, default=0)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "sent_at": self.sent_at.strftime("%Y-%m-%d %H:%M") if self.sent_at else "",
            "recipient_count": self.recipient_count,
        }


class Subscriber(Base):
    __tablename__ = "subscribers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(200), unique=True, nullable=False, index=True)
    subscribed_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    active = Column(Boolean, default=True)

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "subscribed_at": self.subscribed_at.strftime("%Y-%m-%d %H:%M") if self.subscribed_at else "",
            "active": self.active,
        }
