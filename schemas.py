from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Entries(BaseModel):
    user_id: int
    story_id: Optional[Union[int, float]]=None
    parent_entry_id: Optional[Union[int, float]]=None
    entry_type: str
    content_text: Optional[str]=None
    media_url: Optional[str]=None
    metadata: Optional[str]=None
    tags: Optional[str]=None
    mood_score: Optional[float]=None
    embedding_vector: Optional[str]=None
    is_encrypted: Optional[Union[int, float]]=None
    captured_at_dt: Any
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadEntries(BaseModel):
    user_id: int
    story_id: Optional[Union[int, float]]=None
    parent_entry_id: Optional[Union[int, float]]=None
    entry_type: str
    content_text: Optional[str]=None
    media_url: Optional[str]=None
    metadata: Optional[str]=None
    tags: Optional[str]=None
    mood_score: Optional[float]=None
    embedding_vector: Optional[str]=None
    is_encrypted: Optional[Union[int, float]]=None
    captured_at_dt: Any
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MemoryCards(BaseModel):
    user_id: int
    entry_id: Optional[Union[int, float]]=None
    story_id: Optional[Union[int, float]]=None
    card_title: Optional[str]=None
    card_content: Optional[str]=None
    mood_emoji: Optional[str]=None
    aspect_ratio: Optional[str]=None
    share_token: str
    is_public: Optional[Union[int, float]]=None
    card_image_url: Optional[str]=None
    view_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadMemoryCards(BaseModel):
    user_id: int
    entry_id: Optional[Union[int, float]]=None
    story_id: Optional[Union[int, float]]=None
    card_title: Optional[str]=None
    card_content: Optional[str]=None
    mood_emoji: Optional[str]=None
    aspect_ratio: Optional[str]=None
    share_token: str
    is_public: Optional[Union[int, float]]=None
    card_image_url: Optional[str]=None
    view_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    goals: Optional[str]=None
    theme_preference: Optional[str]=None
    reminder_time: Optional[str]=None
    onboarding_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    goals: Optional[str]=None
    theme_preference: Optional[str]=None
    reminder_time: Optional[str]=None
    onboarding_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reminders(BaseModel):
    user_id: int
    entry_id: Optional[Union[int, float]]=None
    reminder_text: str
    scheduled_at_dt: Any
    is_dismissed: Optional[Union[int, float]]=None
    dismissed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadReminders(BaseModel):
    user_id: int
    entry_id: Optional[Union[int, float]]=None
    reminder_text: str
    scheduled_at_dt: Any
    is_dismissed: Optional[Union[int, float]]=None
    dismissed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ReplaySessions(BaseModel):
    user_id: int
    replay_date: str
    years_ago: int
    viewed_at_dt: Optional[Any]=None
    reflection_entry_id: Optional[Union[int, float]]=None


class ReadReplaySessions(BaseModel):
    user_id: int
    replay_date: str
    years_ago: int
    viewed_at_dt: Optional[Any]=None
    reflection_entry_id: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class SearchQueries(BaseModel):
    user_id: int
    query_text: str
    query_embedding: Optional[str]=None
    result_count: Optional[Union[int, float]]=None
    searched_at_dt: Optional[Any]=None


class ReadSearchQueries(BaseModel):
    user_id: int
    query_text: str
    query_embedding: Optional[str]=None
    result_count: Optional[Union[int, float]]=None
    searched_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Stories(BaseModel):
    user_id: int
    story_date: str
    narrative_text: Optional[str]=None
    mood_label: Optional[str]=None
    mood_score: Optional[float]=None
    tags: Optional[str]=None
    embedding_vector: Optional[str]=None
    is_shared: Optional[Union[int, float]]=None
    share_token: Optional[str]=None
    is_encrypted: Optional[Union[int, float]]=None
    generation_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadStories(BaseModel):
    user_id: int
    story_date: str
    narrative_text: Optional[str]=None
    mood_label: Optional[str]=None
    mood_score: Optional[float]=None
    tags: Optional[str]=None
    embedding_vector: Optional[str]=None
    is_shared: Optional[Union[int, float]]=None
    share_token: Optional[str]=None
    is_encrypted: Optional[Union[int, float]]=None
    generation_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostReplaySessions(BaseModel):
    user_id: int = Field(...)
    replay_date: str = Field(..., max_length=100)
    years_ago: int = Field(...)
    viewed_at_dt: Optional[str]=None
    reflection_entry_id: Optional[int]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStories(BaseModel):
    user_id: Union[int, float] = Field(...)
    story_date: str = Field(..., max_length=100)
    narrative_text: Optional[str]=None
    mood_label: Optional[str]=None
    mood_score: Optional[Any]=None
    tags: Optional[str]=None
    embedding_vector: Optional[str]=None
    is_shared: Optional[Union[int, float]]=None
    share_token: Optional[str]=None
    is_encrypted: Optional[Union[int, float]]=None
    generation_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReminders(BaseModel):
    user_id: Union[int, float] = Field(...)
    entry_id: Optional[Union[int, float]]=None
    reminder_text: str = Field(..., max_length=100)
    scheduled_at_dt: str = Field(..., max_length=100)
    is_dismissed: Optional[Union[int, float]]=None
    dismissed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRemindersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    entry_id: Optional[Union[int, float]]=None
    reminder_text: str = Field(..., max_length=100)
    scheduled_at_dt: str = Field(..., max_length=100)
    is_dismissed: Optional[Union[int, float]]=None
    dismissed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    goals: Optional[str]=None
    theme_preference: Optional[str]=None
    reminder_time: Optional[str]=None
    onboarding_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    goals: Optional[str]=None
    theme_preference: Optional[str]=None
    reminder_time: Optional[str]=None
    onboarding_completed: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEntries(BaseModel):
    user_id: Union[int, float] = Field(...)
    story_id: Optional[Union[int, float]]=None
    parent_entry_id: Optional[Union[int, float]]=None
    entry_type: str = Field(..., max_length=20)
    content_text: Optional[str]=None
    media_url: Optional[str]=None
    metadata: Optional[str]=None
    tags: Optional[str]=None
    mood_score: Optional[Any]=None
    embedding_vector: Optional[str]=None
    is_encrypted: Optional[Union[int, float]]=None
    captured_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMemoryCards(BaseModel):
    user_id: Union[int, float] = Field(...)
    entry_id: Optional[Union[int, float]]=None
    story_id: Optional[Union[int, float]]=None
    card_title: Optional[str]=None
    card_content: Optional[str]=None
    mood_emoji: Optional[str]=None
    aspect_ratio: Optional[str]=None
    share_token: str = Field(..., max_length=100)
    is_public: Optional[Union[int, float]]=None
    card_image_url: Optional[str]=None
    view_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMemoryCardsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    entry_id: Optional[Union[int, float]]=None
    story_id: Optional[Union[int, float]]=None
    card_title: Optional[str]=None
    card_content: Optional[str]=None
    mood_emoji: Optional[str]=None
    aspect_ratio: Optional[str]=None
    share_token: str = Field(..., max_length=100)
    is_public: Optional[Union[int, float]]=None
    card_image_url: Optional[str]=None
    view_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    story_id: Optional[Union[int, float]]=None
    parent_entry_id: Optional[Union[int, float]]=None
    entry_type: str = Field(..., max_length=20)
    content_text: Optional[str]=None
    media_url: Optional[str]=None
    metadata: Optional[str]=None
    tags: Optional[str]=None
    mood_score: Optional[Any]=None
    embedding_vector: Optional[str]=None
    is_encrypted: Optional[Union[int, float]]=None
    captured_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    story_date: str = Field(..., max_length=100)
    narrative_text: Optional[str]=None
    mood_label: Optional[str]=None
    mood_score: Optional[Any]=None
    tags: Optional[str]=None
    embedding_vector: Optional[str]=None
    is_shared: Optional[Union[int, float]]=None
    share_token: Optional[str]=None
    is_encrypted: Optional[Union[int, float]]=None
    generation_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSearchQueries(BaseModel):
    user_id: Union[int, float] = Field(...)
    query_text: str = Field(..., max_length=100)
    query_embedding: Optional[str]=None
    result_count: Optional[Union[int, float]]=None
    searched_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSearchQueriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    query_text: str = Field(..., max_length=100)
    query_embedding: Optional[str]=None
    result_count: Optional[Union[int, float]]=None
    searched_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReplaySessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    replay_date: str = Field(..., max_length=100)
    years_ago: Union[int, float] = Field(...)
    viewed_at_dt: Optional[str]=None
    reflection_entry_id: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetReplaySessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_replay_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSearchQueriesIdQueryParams(BaseModel):
    """Query parameter validation for get_search_queries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_stories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRemindersIdQueryParams(BaseModel):
    """Query parameter validation for get_reminders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMemoryCardsIdQueryParams(BaseModel):
    """Query parameter validation for get_memory_cards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMemoryCardsIdQueryParams(BaseModel):
    """Query parameter validation for delete_memory_cards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_stories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSearchQueriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_search_queries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReplaySessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_replay_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRemindersIdQueryParams(BaseModel):
    """Query parameter validation for delete_reminders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
