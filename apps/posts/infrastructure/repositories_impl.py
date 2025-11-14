from typing import List, Optional
from apps.posts.domain.entities import ArticleEntity, TagEntity, CommentEntity, FavoriteArticleEntity
from apps.posts.domain.repositories import ArticleRepository, TagRepository, CommentRepository, FavoriteRepository
from .django.models import Article, Tag, Comment, FavoriteArticle
from django.db import transaction

class DjangoTagRepository(TagRepository):
    def get_or_create_by_name(self, name: str) -> TagEntity:
        obj, _ = Tag.objects.get_or_create(name=name.strip())
        return TagEntity(id=obj.id, name=obj.name, slug=obj.slug, created_at=obj.created_at)


class DjangoArticleRepository(ArticleRepository):
    def _to_entity(self, obj: Article) -> ArticleEntity:
        tags = [t.name for t in obj.tags.all()]
        return ArticleEntity(
            id=obj.id,
            title=obj.title,
            slug=obj.slug,
            content=obj.content,
            author_id=obj.author_id,
            is_published=obj.is_published,
            tags=tags,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
        )

    def get(self, pk: int) -> Optional[ArticleEntity]:
        try:
            obj = Article.objects.prefetch_related('tags').get(pk=pk)
        except Article.DoesNotExist:
            return None
        return self._to_entity(obj)

    def list_published(self) -> List[ArticleEntity]:
        qs = Article.objects.filter(is_published=True).prefetch_related('tags')
        return [self._to_entity(a) for a in qs]

    def list_by_author(self, author_id: int) -> List[ArticleEntity]:
        qs = Article.objects.filter(author_id=author_id).prefetch_related('tags')
        return [self._to_entity(a) for a in qs]

    @transaction.atomic
    def create(self, article: ArticleEntity) -> ArticleEntity:
        obj = Article.objects.create(
            title=article.title,
            content=article.content,
            author_id=article.author_id,
            is_published=article.is_published,
        )
        # tags should be added by TagRepository outside or passed as names
        for tag_name in article.tags:
            tag_obj, _ = Tag.objects.get_or_create(name=tag_name.strip())
            obj.tags.add(tag_obj)
        return self._to_entity(obj)

    @transaction.atomic
    def update(self, article: ArticleEntity) -> ArticleEntity:
        obj = Article.objects.get(pk=article.id)
        obj.title = article.title
        obj.content = article.content
        obj.is_published = article.is_published
        obj.save()
        # Replace tags
        obj.tags.clear()
        for tag_name in article.tags:
            tag_obj, _ = Tag.objects.get_or_create(name=tag_name.strip())
            obj.tags.add(tag_obj)
        return self._to_entity(obj)

    def delete(self, pk: int) -> None:
        Article.objects.filter(pk=pk).delete()


class DjangoCommentRepository(CommentRepository):
    def create(self, comment: CommentEntity) -> CommentEntity:
        obj = Comment.objects.create(
            article_id=comment.article_id,
            author_id=comment.author_id,
            text=comment.text,
            is_active=comment.is_active,
        )
        return CommentEntity(
            id=obj.id, article_id=obj.article_id, author_id=obj.author_id,
            text=obj.text, is_active=obj.is_active, created_at=obj.created_at
        )

    def list_active_by_article(self, article_id: int) -> List[CommentEntity]:
        qs = Comment.objects.filter(article_id=article_id, is_active=True)
        return [
            CommentEntity(
                id=c.id, article_id=c.article_id, author_id=c.author_id,
                text=c.text, is_active=c.is_active, created_at=c.created_at
            ) for c in qs
        ]


class DjangoFavoriteRepository(FavoriteRepository):
    def toggle(self, user_id: int, article_id: int) -> bool:
        fav, created = FavoriteArticle.objects.get_or_create(user_id=user_id, article_id=article_id)
        if not created:
            fav.delete()
            return False
        return True

    def list_by_user(self, user_id: int) -> List[FavoriteArticleEntity]:
        qs = FavoriteArticle.objects.filter(user_id=user_id).select_related('article')
        return [
            FavoriteArticleEntity(id=f.id, user_id=f.user_id, article_id=f.article_id, created_at=f.created_at)
            for f in qs
        ]
