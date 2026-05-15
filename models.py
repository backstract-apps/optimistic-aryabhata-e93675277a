from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Entries(Base):
    __tablename__ = "entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    story_id = Column(Integer, nullable=True)
    parent_entry_id = Column(Integer, nullable=True)
    entry_type = Column(String)
    content_text = Column(String, nullable=True)
    media_url = Column(String, nullable=True)
    metadata = Column(String, nullable=True)
    tags = Column(String, nullable=True)
    mood_score = Column(Float, nullable=True)
    embedding_vector = Column(String, nullable=True)
    is_encrypted = Column(Integer, nullable=True)
    captured_at_dt = Column(DateTime, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MemoryCards(Base):
    __tablename__ = "memory_cards"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    entry_id = Column(Integer, nullable=True)
    story_id = Column(Integer, nullable=True)
    card_title = Column(String, nullable=True)
    card_content = Column(String, nullable=True)
    mood_emoji = Column(String, nullable=True)
    aspect_ratio = Column(String, nullable=True)
    share_token = Column(String)
    is_public = Column(Integer, nullable=True)
    card_image_url = Column(String, nullable=True)
    view_count = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    goals = Column(String, nullable=True)
    theme_preference = Column(String, nullable=True)
    reminder_time = Column(String, nullable=True)
    onboarding_completed = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reminders(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    entry_id = Column(Integer, nullable=True)
    reminder_text = Column(String)
    scheduled_at_dt = Column(DateTime, server_default=text_sql("now()"))
    is_dismissed = Column(Integer, nullable=True)
    dismissed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ReplaySessions(Base):
    __tablename__ = "replay_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    replay_date = Column(String)
    years_ago = Column(Integer)
    viewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    reflection_entry_id = Column(Integer, nullable=True)


class SearchQueries(Base):
    __tablename__ = "search_queries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    query_text = Column(String)
    query_embedding = Column(String, nullable=True)
    result_count = Column(Integer, nullable=True)
    searched_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Stories(Base):
    __tablename__ = "stories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    story_date = Column(String)
    narrative_text = Column(String, nullable=True)
    mood_label = Column(String, nullable=True)
    mood_score = Column(Float, nullable=True)
    tags = Column(String, nullable=True)
    embedding_vector = Column(String, nullable=True)
    is_shared = Column(Integer, nullable=True)
    share_token = Column(String, nullable=True)
    is_encrypted = Column(Integer, nullable=True)
    generation_status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


