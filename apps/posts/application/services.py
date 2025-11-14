from typing import List, Optional
from apps.posts.domain.entities import ArticleEntity, CommentEntity
from apps.posts.domain.repositories import ArticleRepository, TagRepository, CommentRepository, FavoriteRepository

class ArticleService:
    def __init__(self, article_repo: ArticleRepository, tag_repo: TagRepository, favorite_repo: FavoriteRepository):
        self.article_repo = article_repo
        self.tag_repo = tag_repo
        self.favorite_repo = favorite_repo

    def list_published(self) -> List[ArticleEntity]:
        return self.article_repo.list_published()

    def get(self, pk: int) -> Optional[ArticleEntity]:
        return self.article_repo.get(pk)

    def create_article(self, title: str, content: str, author_id: int, tags: List[str], is_published: bool=False) -> ArticleEntity:
        # ensure tags exist (optionally create)
        tag_names = []
        for n in tags:
            tag_entity = self.tag_repo.get_or_create_by_name(n)
            tag_names.append(tag_entity.name)
        article = ArticleEntity(
            id=None, title=title, content=content, author_id=author_id, is_published=is_published, tags=tag_names
        )
        return self.article_repo.create(article)

    def update_article(self, article_id: int, title: str, content: str, is_published: bool, tags: List[str]) -> ArticleEntity:
        existing = self.article_repo.get(article_id)
        if not existing:
            raise ValueError("Article not found")
        entity = ArticleEntity(
            id=article_id, title=title, content=content, author_id=existing.author_id,
            is_published=is_published, tags=tags
        )
        return self.article_repo.update(entity)

    def delete_article(self, pk: int) -> None:
        self.article_repo.delete(pk)

    def toggle_favorite(self, user_id: int, article_id: int) -> bool:
        return self.favorite_repo.toggle(user_id, article_id)


class CommentService:
    def __init__(self, comment_repo: CommentRepository):
        self.comment_repo = comment_repo

    def create_comment(self, article_id: int, author_id: int, text: str) -> CommentEntity:
        c = CommentEntity(id=None, article_id=article_id, author_id=author_id, text=text, is_active=True)
        return self.comment_repo.create(c)

    def list_active(self, article_id: int):
        return self.comment_repo.list_active_by_article(article_id)
