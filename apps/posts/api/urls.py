from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ArticleViewSet, CommentViewSet, FavoriteArticleViewSet

router = DefaultRouter()
router.register(r'articles', ArticleViewSet, basename='article')
router.register(r'comments', CommentViewSet, basename='comment')
router.register(r'favorites', FavoriteArticleViewSet, basename='favorite')

urlpatterns = [
    path('', include(router.urls)),
]
