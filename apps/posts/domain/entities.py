from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime

@dataclass
class TagEntity:
    id: Optional[int]
    name: str
    slug: Optional[str] = None
    created_at: Optional[datetime] = None

@dataclass
class ArticleEntity:
    id: Optional[int]
    title: str
    slug: Optional[str]
    content: str
    author_id: int
    is_published: bool
    tags: List[str]
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

@dataclass
class CommentEntity:
    id: Optional[int]
    article_id: int
    author_id: int
    text: str
    is_active: bool
    created_at: Optional[datetime] = None

@dataclass
class FavoriteArticleEntity:
    id: Optional[int]
    user_id: int
    article_id: int
    created_at: Optional[datetime] = None