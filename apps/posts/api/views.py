from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from dependency_injector.wiring import inject, Provide

from apps.posts.api.serializers import (
    ArticleSerializer, ArticleCreateSerializer,
    CommentSerializer, FavoriteArticleSerializer
)
from apps.posts.infrastructure.django.models import Article, Comment, FavoriteArticle
from apps.posts.application.containers import Container
from apps.posts.application.services import ArticleService, CommentService


class ArticleViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @inject
    def list(self, request, article_service: ArticleService = Provide[Container.article_service]):
        articles = article_service.list_published()
        serializer = ArticleSerializer([{
            'id': a.id, 'title': a.title, 'slug': a.slug, 'content': a.content,
            'author': None, 'tags': [{'name': t} for t in a.tags],
            'is_published': a.is_published, 'created_at': a.created_at,
            'updated_at': a.updated_at, 'comment_count': 0
        } for a in articles], many=True)
        return Response(serializer.data)

    @inject
    def retrieve(self, request, pk=None, article_service: ArticleService = Provide[Container.article_service]):
        a = article_service.get(int(pk))
        if not a:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = ArticleSerializer({
            'id': a.id, 'title': a.title, 'slug': a.slug, 'content': a.content,
            'author': None, 'tags': [{'name': t} for t in a.tags],
            'is_published': a.is_published, 'created_at': a.created_at,
            'updated_at': a.updated_at, 'comment_count': 0
        })
        return Response(serializer.data)

    @inject
    def create(self, request, article_service: ArticleService = Provide[Container.article_service]):
        serializer = ArticleCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        article = article_service.create_article(
            title=data['title'],
            content=data['content'],
            author_id=request.user.id,
            tags=data.get('tags', []),
            is_published=data.get('is_published', False)
        )
        out = ArticleSerializer({
            'id': article.id, 'title': article.title, 'slug': article.slug,
            'content': article.content, 'author': None,
            'tags': [{'name': t} for t in article.tags],
            'is_published': article.is_published,
            'created_at': article.created_at, 'updated_at': article.updated_at,
            'comment_count': 0
        })
        return Response(out.data, status=status.HTTP_201_CREATED)

    @inject
    def update(self, request, pk=None, article_service: ArticleService = Provide[Container.article_service]):
        serializer = ArticleCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            article = article_service.update_article(
                article_id=int(pk),
                title=data['title'],
                content=data['content'],
                is_published=data.get('is_published', False),
                tags=data.get('tags', [])
            )
        except ValueError:
            return Response(status=status.HTTP_404_NOT_FOUND)
        out = ArticleSerializer({
            'id': article.id, 'title': article.title, 'slug': article.slug,
            'content': article.content, 'author': None,
            'tags': [{'name': t} for t in article.tags],
            'is_published': article.is_published,
            'created_at': article.created_at, 'updated_at': article.updated_at,
            'comment_count': 0
        })
        return Response(out.data)

    @inject
    def destroy(self, request, pk=None, article_service: ArticleService = Provide[Container.article_service]):
        article_service.delete_article(int(pk))
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['post'])
    @inject
    def favorite(self, request, pk=None, article_service: ArticleService = Provide[Container.article_service]):
        added = article_service.toggle_favorite(user_id=request.user.id, article_id=int(pk))
        if added:
            return Response({'status': 'added to favorites'})
        return Response({'status': 'removed from favorites'})

    @action(detail=False, methods=['get'])
    @inject
    def my_articles(self, request, article_service: ArticleService = Provide[Container.article_service]):
        articles = article_service.article_repo.list_by_author(request.user.id)
        serializer = ArticleSerializer([{
            'id': a.id, 'title': a.title, 'slug': a.slug, 'content': a.content,
            'author': None, 'tags': [{'name': t} for t in a.tags],
            'is_published': a.is_published, 'created_at': a.created_at,
            'updated_at': a.updated_at, 'comment_count': 0
        } for a in articles], many=True)
        return Response(serializer.data)


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @inject
    def get_queryset(self, comment_service: CommentService = Provide[Container.comment_service]):
        # Use domain service or repo to fetch active comments
        return Comment.objects.filter(is_active=True)


class FavoriteArticleViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = FavoriteArticleSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return FavoriteArticle.objects.filter(user=self.request.user)
