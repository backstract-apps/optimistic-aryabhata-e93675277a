from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """oZPbxrP7QhRbTrzd4yZB0juxN-jCMYDxbjG1a76yHJ4="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_replay_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.ReplaySessions)

    replay_sessions_all = query.all()
    replay_sessions_all = (
        [new_data.to_dict() for new_data in replay_sessions_all]
        if replay_sessions_all
        else replay_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"replay_sessions_all": replay_sessions_all},
    }
    return res


async def get_replay_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReplaySessions)
    query = query.filter(and_(models.ReplaySessions.id == id))

    replay_sessions_one = query.first()

    replay_sessions_one = (
        (
            replay_sessions_one.to_dict()
            if hasattr(replay_sessions_one, "to_dict")
            else vars(replay_sessions_one)
        )
        if replay_sessions_one
        else replay_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"replay_sessions_one": replay_sessions_one},
    }
    return res


async def post_replay_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostReplaySessions,
):
    user_id: Union[int, float] = raw_data.user_id
    replay_date: str = convert_to_datetime(raw_data.replay_date)
    years_ago: Union[int, float] = raw_data.years_ago
    viewed_at_dt: str = convert_to_datetime(raw_data.viewed_at_dt)
    reflection_entry_id: Union[int, float] = raw_data.reflection_entry_id

    record_to_be_added = {
        "user_id": user_id,
        "years_ago": years_ago,
        "replay_date": replay_date,
        "viewed_at_dt": viewed_at_dt,
        "reflection_entry_id": reflection_entry_id,
    }
    new_replay_sessions = models.ReplaySessions(**record_to_be_added)
    db.add(new_replay_sessions)
    db.commit()
    db.refresh(new_replay_sessions)
    replay_sessions_inserted_record = new_replay_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"replay_sessions_inserted_record": replay_sessions_inserted_record},
    }
    return res


async def get_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.Entries)

    entries_all = query.all()
    entries_all = (
        [new_data.to_dict() for new_data in entries_all] if entries_all else entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"entries_all": entries_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_search_queries(
    request: Request,
    db: Session,
):

    query = db.query(models.SearchQueries)

    search_queries_all = query.all()
    search_queries_all = (
        [new_data.to_dict() for new_data in search_queries_all]
        if search_queries_all
        else search_queries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_queries_all": search_queries_all},
    }
    return res


async def get_search_queries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SearchQueries)
    query = query.filter(and_(models.SearchQueries.id == id))

    search_queries_one = query.first()

    search_queries_one = (
        (
            search_queries_one.to_dict()
            if hasattr(search_queries_one, "to_dict")
            else vars(search_queries_one)
        )
        if search_queries_one
        else search_queries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_queries_one": search_queries_one},
    }
    return res


async def get_memory_cards(
    request: Request,
    db: Session,
):

    query = db.query(models.MemoryCards)

    memory_cards_all = query.all()
    memory_cards_all = (
        [new_data.to_dict() for new_data in memory_cards_all]
        if memory_cards_all
        else memory_cards_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memory_cards_all": memory_cards_all},
    }
    return res


async def get_stories(
    request: Request,
    db: Session,
):

    query = db.query(models.Stories)

    stories_all = query.all()
    stories_all = (
        [new_data.to_dict() for new_data in stories_all] if stories_all else stories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_all": stories_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_stories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))

    stories_one = query.first()

    stories_one = (
        (
            stories_one.to_dict()
            if hasattr(stories_one, "to_dict")
            else vars(stories_one)
        )
        if stories_one
        else stories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_one": stories_one},
    }
    return res


async def post_stories(
    request: Request,
    db: Session,
    raw_data: schemas.PostStories,
):
    user_id: Union[int, float] = raw_data.user_id
    story_date: str = convert_to_datetime(raw_data.story_date)
    narrative_text: str = raw_data.narrative_text
    mood_label: str = raw_data.mood_label
    mood_score: float = raw_data.mood_score
    tags: str = raw_data.tags
    embedding_vector: str = raw_data.embedding_vector
    is_shared: Union[int, float] = raw_data.is_shared
    share_token: str = raw_data.share_token
    is_encrypted: Union[int, float] = raw_data.is_encrypted
    generation_status: str = raw_data.generation_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "tags": tags,
        "user_id": user_id,
        "is_shared": is_shared,
        "mood_label": mood_label,
        "mood_score": mood_score,
        "story_date": story_date,
        "share_token": share_token,
        "is_encrypted": is_encrypted,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "narrative_text": narrative_text,
        "embedding_vector": embedding_vector,
        "generation_status": generation_status,
    }
    new_stories = models.Stories(**record_to_be_added)
    db.add(new_stories)
    db.commit()
    db.refresh(new_stories)
    stories_inserted_record = new_stories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_inserted_record": stories_inserted_record},
    }
    return res


async def get_reminders(
    request: Request,
    db: Session,
):

    query = db.query(models.Reminders)

    reminders_all = query.all()
    reminders_all = (
        [new_data.to_dict() for new_data in reminders_all]
        if reminders_all
        else reminders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminders_all": reminders_all},
    }
    return res


async def get_reminders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reminders)
    query = query.filter(and_(models.Reminders.id == id))

    reminders_one = query.first()

    reminders_one = (
        (
            reminders_one.to_dict()
            if hasattr(reminders_one, "to_dict")
            else vars(reminders_one)
        )
        if reminders_one
        else reminders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminders_one": reminders_one},
    }
    return res


async def post_reminders(
    request: Request,
    db: Session,
    raw_data: schemas.PostReminders,
):
    user_id: Union[int, float] = raw_data.user_id
    entry_id: Union[int, float] = raw_data.entry_id
    reminder_text: str = raw_data.reminder_text
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    is_dismissed: Union[int, float] = raw_data.is_dismissed
    dismissed_at_dt: str = convert_to_datetime(raw_data.dismissed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "entry_id": entry_id,
        "is_dismissed": is_dismissed,
        "created_at_dt": created_at_dt,
        "reminder_text": reminder_text,
        "dismissed_at_dt": dismissed_at_dt,
        "scheduled_at_dt": scheduled_at_dt,
    }
    new_reminders = models.Reminders(**record_to_be_added)
    db.add(new_reminders)
    db.commit()
    db.refresh(new_reminders)
    reminders_inserted_record = new_reminders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminders_inserted_record": reminders_inserted_record},
    }
    return res


async def put_reminders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRemindersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    entry_id: Union[int, float] = raw_data.entry_id
    reminder_text: str = raw_data.reminder_text
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    is_dismissed: Union[int, float] = raw_data.is_dismissed
    dismissed_at_dt: str = convert_to_datetime(raw_data.dismissed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reminders)
    query = query.filter(and_(models.Reminders.id == id))
    reminders_edited_record = query.first()

    if reminders_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "entry_id": entry_id,
            "is_dismissed": is_dismissed,
            "created_at_dt": created_at_dt,
            "reminder_text": reminder_text,
            "dismissed_at_dt": dismissed_at_dt,
            "scheduled_at_dt": scheduled_at_dt,
        }.items():
            setattr(reminders_edited_record, key, value)

        db.commit()

        db.refresh(reminders_edited_record)

        reminders_edited_record = (
            reminders_edited_record.to_dict()
            if hasattr(reminders_edited_record, "to_dict")
            else vars(reminders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminders_edited_record": reminders_edited_record},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    goals: str = raw_data.goals
    theme_preference: str = raw_data.theme_preference
    reminder_time: str = convert_to_datetime(raw_data.reminder_time)
    onboarding_completed: Union[int, float] = raw_data.onboarding_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "goals": goals,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "reminder_time": reminder_time,
        "updated_at_dt": updated_at_dt,
        "theme_preference": theme_preference,
        "onboarding_completed": onboarding_completed,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    goals: str = raw_data.goals
    theme_preference: str = raw_data.theme_preference
    reminder_time: str = convert_to_datetime(raw_data.reminder_time)
    onboarding_completed: Union[int, float] = raw_data.onboarding_completed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "goals": goals,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "reminder_time": reminder_time,
            "updated_at_dt": updated_at_dt,
            "theme_preference": theme_preference,
            "onboarding_completed": onboarding_completed,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def get_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Entries)
    query = query.filter(and_(models.Entries.id == id))

    entries_one = query.first()

    entries_one = (
        (
            entries_one.to_dict()
            if hasattr(entries_one, "to_dict")
            else vars(entries_one)
        )
        if entries_one
        else entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"entries_one": entries_one},
    }
    return res


async def post_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostEntries,
):
    user_id: Union[int, float] = raw_data.user_id
    story_id: Union[int, float] = raw_data.story_id
    parent_entry_id: Union[int, float] = raw_data.parent_entry_id
    entry_type: str = raw_data.entry_type
    content_text: str = raw_data.content_text
    media_url: str = raw_data.media_url
    metadata: str = raw_data.metadata
    tags: str = raw_data.tags
    mood_score: float = raw_data.mood_score
    embedding_vector: str = raw_data.embedding_vector
    is_encrypted: Union[int, float] = raw_data.is_encrypted
    captured_at_dt: str = convert_to_datetime(raw_data.captured_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "tags": tags,
        "user_id": user_id,
        "metadata": metadata,
        "story_id": story_id,
        "media_url": media_url,
        "entry_type": entry_type,
        "mood_score": mood_score,
        "content_text": content_text,
        "is_encrypted": is_encrypted,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "captured_at_dt": captured_at_dt,
        "parent_entry_id": parent_entry_id,
        "embedding_vector": embedding_vector,
    }
    new_entries = models.Entries(**record_to_be_added)
    db.add(new_entries)
    db.commit()
    db.refresh(new_entries)
    entries_inserted_record = new_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"entries_inserted_record": entries_inserted_record},
    }
    return res


async def get_memory_cards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MemoryCards)
    query = query.filter(and_(models.MemoryCards.id == id))

    memory_cards_one = query.first()

    memory_cards_one = (
        (
            memory_cards_one.to_dict()
            if hasattr(memory_cards_one, "to_dict")
            else vars(memory_cards_one)
        )
        if memory_cards_one
        else memory_cards_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memory_cards_one": memory_cards_one},
    }
    return res


async def post_memory_cards(
    request: Request,
    db: Session,
    raw_data: schemas.PostMemoryCards,
):
    user_id: Union[int, float] = raw_data.user_id
    entry_id: Union[int, float] = raw_data.entry_id
    story_id: Union[int, float] = raw_data.story_id
    card_title: str = raw_data.card_title
    card_content: str = raw_data.card_content
    mood_emoji: str = raw_data.mood_emoji
    aspect_ratio: str = raw_data.aspect_ratio
    share_token: str = raw_data.share_token
    is_public: Union[int, float] = raw_data.is_public
    card_image_url: str = raw_data.card_image_url
    view_count: Union[int, float] = raw_data.view_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "entry_id": entry_id,
        "story_id": story_id,
        "is_public": is_public,
        "card_title": card_title,
        "mood_emoji": mood_emoji,
        "view_count": view_count,
        "share_token": share_token,
        "aspect_ratio": aspect_ratio,
        "card_content": card_content,
        "created_at_dt": created_at_dt,
        "card_image_url": card_image_url,
    }
    new_memory_cards = models.MemoryCards(**record_to_be_added)
    db.add(new_memory_cards)
    db.commit()
    db.refresh(new_memory_cards)
    memory_cards_inserted_record = new_memory_cards.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memory_cards_inserted_record": memory_cards_inserted_record},
    }
    return res


async def put_memory_cards_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMemoryCardsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    entry_id: Union[int, float] = raw_data.entry_id
    story_id: Union[int, float] = raw_data.story_id
    card_title: str = raw_data.card_title
    card_content: str = raw_data.card_content
    mood_emoji: str = raw_data.mood_emoji
    aspect_ratio: str = raw_data.aspect_ratio
    share_token: str = raw_data.share_token
    is_public: Union[int, float] = raw_data.is_public
    card_image_url: str = raw_data.card_image_url
    view_count: Union[int, float] = raw_data.view_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MemoryCards)
    query = query.filter(and_(models.MemoryCards.id == id))
    memory_cards_edited_record = query.first()

    if memory_cards_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "entry_id": entry_id,
            "story_id": story_id,
            "is_public": is_public,
            "card_title": card_title,
            "mood_emoji": mood_emoji,
            "view_count": view_count,
            "share_token": share_token,
            "aspect_ratio": aspect_ratio,
            "card_content": card_content,
            "created_at_dt": created_at_dt,
            "card_image_url": card_image_url,
        }.items():
            setattr(memory_cards_edited_record, key, value)

        db.commit()

        db.refresh(memory_cards_edited_record)

        memory_cards_edited_record = (
            memory_cards_edited_record.to_dict()
            if hasattr(memory_cards_edited_record, "to_dict")
            else vars(memory_cards_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memory_cards_edited_record": memory_cards_edited_record},
    }
    return res


async def delete_memory_cards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MemoryCards)
    query = query.filter(and_(models.MemoryCards.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        memory_cards_deleted = record_to_delete.to_dict()
    else:
        memory_cards_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memory_cards_deleted": memory_cards_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def put_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEntriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    story_id: Union[int, float] = raw_data.story_id
    parent_entry_id: Union[int, float] = raw_data.parent_entry_id
    entry_type: str = raw_data.entry_type
    content_text: str = raw_data.content_text
    media_url: str = raw_data.media_url
    metadata: str = raw_data.metadata
    tags: str = raw_data.tags
    mood_score: float = raw_data.mood_score
    embedding_vector: str = raw_data.embedding_vector
    is_encrypted: Union[int, float] = raw_data.is_encrypted
    captured_at_dt: str = convert_to_datetime(raw_data.captured_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Entries)
    query = query.filter(and_(models.Entries.id == id))
    entries_edited_record = query.first()

    if entries_edited_record:
        for key, value in {
            "id": id,
            "tags": tags,
            "user_id": user_id,
            "metadata": metadata,
            "story_id": story_id,
            "media_url": media_url,
            "entry_type": entry_type,
            "mood_score": mood_score,
            "content_text": content_text,
            "is_encrypted": is_encrypted,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "captured_at_dt": captured_at_dt,
            "parent_entry_id": parent_entry_id,
            "embedding_vector": embedding_vector,
        }.items():
            setattr(entries_edited_record, key, value)

        db.commit()

        db.refresh(entries_edited_record)

        entries_edited_record = (
            entries_edited_record.to_dict()
            if hasattr(entries_edited_record, "to_dict")
            else vars(entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"entries_edited_record": entries_edited_record},
    }
    return res


async def delete_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Entries)
    query = query.filter(and_(models.Entries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        entries_deleted = record_to_delete.to_dict()
    else:
        entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"entries_deleted": entries_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW00Mzg2ODdAeW9wbWFpbC5jb20iLCAidXNlcl9pZCI6ICI0YmE4ZDMyZDdhMDM0OGE5ODdhYmNmZTIzZDU3YmYyYyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTEzIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICI0YmE4ZDMyZDdhMDM0OGE5ODdhYmNmZTIzZDU3YmYyYyIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc3OTQzMDQ2NCwgImV4cGlyeV90aW1lIjogMTc3OTQzMDQ2NH3ODCc0ibx0VSUCn77Ky1G69uL8sMG9Ucu6pvL2eQA3UfOV4lAwaal_s0skWI9aOu7W1P8U-7hCCH-Nx6JDVEUN",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_69975aafceda44329f6e99b5bdae0471",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_stories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    story_date: str = convert_to_datetime(raw_data.story_date)
    narrative_text: str = raw_data.narrative_text
    mood_label: str = raw_data.mood_label
    mood_score: float = raw_data.mood_score
    tags: str = raw_data.tags
    embedding_vector: str = raw_data.embedding_vector
    is_shared: Union[int, float] = raw_data.is_shared
    share_token: str = raw_data.share_token
    is_encrypted: Union[int, float] = raw_data.is_encrypted
    generation_status: str = raw_data.generation_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))
    stories_edited_record = query.first()

    if stories_edited_record:
        for key, value in {
            "id": id,
            "tags": tags,
            "user_id": user_id,
            "is_shared": is_shared,
            "mood_label": mood_label,
            "mood_score": mood_score,
            "story_date": story_date,
            "share_token": share_token,
            "is_encrypted": is_encrypted,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "narrative_text": narrative_text,
            "embedding_vector": embedding_vector,
            "generation_status": generation_status,
        }.items():
            setattr(stories_edited_record, key, value)

        db.commit()

        db.refresh(stories_edited_record)

        stories_edited_record = (
            stories_edited_record.to_dict()
            if hasattr(stories_edited_record, "to_dict")
            else vars(stories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_edited_record": stories_edited_record},
    }
    return res


async def delete_stories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Stories)
    query = query.filter(and_(models.Stories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stories_deleted = record_to_delete.to_dict()
    else:
        stories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stories_deleted": stories_deleted},
    }
    return res


async def post_search_queries(
    request: Request,
    db: Session,
    raw_data: schemas.PostSearchQueries,
):
    user_id: Union[int, float] = raw_data.user_id
    query_text: str = raw_data.query_text
    query_embedding: str = raw_data.query_embedding
    result_count: Union[int, float] = raw_data.result_count
    searched_at_dt: str = convert_to_datetime(raw_data.searched_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "query_text": query_text,
        "result_count": result_count,
        "searched_at_dt": searched_at_dt,
        "query_embedding": query_embedding,
    }
    new_search_queries = models.SearchQueries(**record_to_be_added)
    db.add(new_search_queries)
    db.commit()
    db.refresh(new_search_queries)
    search_queries_inserted_record = new_search_queries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_queries_inserted_record": search_queries_inserted_record},
    }
    return res


async def put_search_queries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSearchQueriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    query_text: str = raw_data.query_text
    query_embedding: str = raw_data.query_embedding
    result_count: Union[int, float] = raw_data.result_count
    searched_at_dt: str = convert_to_datetime(raw_data.searched_at_dt)

    query = db.query(models.SearchQueries)
    query = query.filter(and_(models.SearchQueries.id == id))
    search_queries_edited_record = query.first()

    if search_queries_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "query_text": query_text,
            "result_count": result_count,
            "searched_at_dt": searched_at_dt,
            "query_embedding": query_embedding,
        }.items():
            setattr(search_queries_edited_record, key, value)

        db.commit()

        db.refresh(search_queries_edited_record)

        search_queries_edited_record = (
            search_queries_edited_record.to_dict()
            if hasattr(search_queries_edited_record, "to_dict")
            else vars(search_queries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_queries_edited_record": search_queries_edited_record},
    }
    return res


async def delete_search_queries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SearchQueries)
    query = query.filter(and_(models.SearchQueries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        search_queries_deleted = record_to_delete.to_dict()
    else:
        search_queries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_queries_deleted": search_queries_deleted},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def put_replay_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReplaySessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    replay_date: str = convert_to_datetime(raw_data.replay_date)
    years_ago: Union[int, float] = raw_data.years_ago
    viewed_at_dt: str = convert_to_datetime(raw_data.viewed_at_dt)
    reflection_entry_id: Union[int, float] = raw_data.reflection_entry_id

    query = db.query(models.ReplaySessions)
    query = query.filter(and_(models.ReplaySessions.id == id))
    replay_sessions_edited_record = query.first()

    if replay_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "years_ago": years_ago,
            "replay_date": replay_date,
            "viewed_at_dt": viewed_at_dt,
            "reflection_entry_id": reflection_entry_id,
        }.items():
            setattr(replay_sessions_edited_record, key, value)

        db.commit()

        db.refresh(replay_sessions_edited_record)

        replay_sessions_edited_record = (
            replay_sessions_edited_record.to_dict()
            if hasattr(replay_sessions_edited_record, "to_dict")
            else vars(replay_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"replay_sessions_edited_record": replay_sessions_edited_record},
    }
    return res


async def delete_replay_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReplaySessions)
    query = query.filter(and_(models.ReplaySessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        replay_sessions_deleted = record_to_delete.to_dict()
    else:
        replay_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"replay_sessions_deleted": replay_sessions_deleted},
    }
    return res


async def delete_reminders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reminders)
    query = query.filter(and_(models.Reminders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reminders_deleted = record_to_delete.to_dict()
    else:
        reminders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminders_deleted": reminders_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """oZPbxrP7QhRbTrzd4yZB0juxN-jCMYDxbjG1a76yHJ4=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """oZPbxrP7QhRbTrzd4yZB0juxN-jCMYDxbjG1a76yHJ4="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res
