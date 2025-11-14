from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify

class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='Название тега')
    slug = models.SlugField(max_length=50, unique=True, blank=True, verbose_name='SLUG')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Article(models.Model):
    title = models.CharField(max_length=150, verbose_name='Заголовок')
    slug = models.SlugField(max_length=150, unique=True, blank=True, verbose_name='SLUG')
    content = models.TextField(verbose_name='Содержание')
    author = models.ForeignKey(User, related_name='articles', on_delete=models.CASCADE, verbose_name='Автор')
    tags = models.ManyToManyField(Tag, related_name='articles', blank=True, verbose_name='Теги')
    is_published = models.BooleanField(default=False, verbose_name='Опубликовано')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    class Meta:
        verbose_name = 'Статья'
        verbose_name_plural = 'Статьи'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['is_published']),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    @property
    def comment_count(self):
        return self.comments.count()


class Comment(models.Model):
    article = models.ForeignKey(Article, related_name='comments', on_delete=models.CASCADE, verbose_name='Статья')
    author = models.ForeignKey(User, related_name='comments', on_delete=models.CASCADE, verbose_name='Автор')
    text = models.TextField(max_length=1000, verbose_name='Текст комментария')
    is_active = models.BooleanField(default=True, verbose_name='Активный')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f'Комментарий {self.author} к "{self.article}"'


class FavoriteArticle(models.Model):
    user = models.ForeignKey(User, related_name='favorite_articles', on_delete=models.CASCADE, verbose_name='Пользователь')
    article = models.ForeignKey(Article, related_name='in_favorites', on_delete=models.CASCADE, verbose_name='Статья')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    class Meta:
        verbose_name = 'Избранная статья'
        verbose_name_plural = 'Избранные статьи'
        unique_together = ['user', 'article']
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.article.title}'
