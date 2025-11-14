from abc import ABC, abstractmethod
from typing import List, Optional
from .entities import ArticleEntity, TagEntity, CommentEntity, FavoriteArticleEntity

class ArticleRepository(ABC):
    @abstractmethod
    def get(self, pk: int) -> Optional[ArticleEntity]:
        pass

    @abstractmethod
    def list_published(self) -> List[ArticleEntity]:
        pass

    @abstractmethod
    def list_by_author(self, author_id: int) -> List[ArticleEntity]:
        pass

    @abstractmethod
    def create(self, article: ArticleEntity) -> ArticleEntity:
        pass

    @abstractmethod
    def update(self, article: ArticleEntity) -> ArticleEntity:
        pass

    @abstractmethod
    def delete(self, pk: int) -> None:
        pass


class TagRepository(ABC):
    @abstractmethod
    def get_or_create_by_name(self, name: str) -> TagEntity:
        pass


class CommentRepository(ABC):
    @abstractmethod
    def create(self, comment: CommentEntity) -> CommentEntity:
        pass

    @abstractmethod
    def list_active_by_article(self, article_id: int) -> List[CommentEntity]:
        pass


class FavoriteRepository(ABC):
    @abstractmethod
    def toggle(self, user_id: int, article_id: int) -> bool:
        """
        Toggle favorite: return True if added, False if removed
        """
        pass

    @abstractmethod
    def list_by_user(self, user_id: int) -> List[FavoriteArticleEntity]:
        pass
