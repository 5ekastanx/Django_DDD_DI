from rest_framework import serializers
from apps.posts.infrastructure.django.models import Article, Comment, Tag, FavoriteArticle
from django.contrib.auth.models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug']

class ArticleSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    comment_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Article
        fields = [
            'id', 'title', 'slug', 'content', 'author', 'tags',
            'is_published', 'created_at', 'updated_at', 'comment_count'
        ]
        read_only_fields = ['author', 'slug', 'created_at', 'updated_at']

class ArticleCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=150)
    content = serializers.CharField()
    is_published = serializers.BooleanField(default=False)
    tags = serializers.ListField(child=serializers.CharField(), required=False)

    def validate_tags(self, value):
        # Normalize tags
        return [t.strip() for t in value if t.strip()]

class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    class Meta:
        model = Comment
        fields = ['id', 'article', 'author', 'text', 'is_active', 'created_at']
        read_only_fields = ['author', 'created_at']

class FavoriteArticleSerializer(serializers.ModelSerializer):
    article = ArticleSerializer(read_only=True)
    class Meta:
        model = FavoriteArticle
        fields = ['id', 'article', 'created_at']
