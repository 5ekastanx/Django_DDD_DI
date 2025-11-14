from dependency_injector import containers, providers
from apps.posts.infrastructure.repositories_impl import DjangoArticleRepository, DjangoCommentRepository, DjangoFavoriteRepository, DjangoTagRepository
from .services import ArticleService, CommentService

class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(packages=["apps.posts.api","apps.posts.application"])

    article_repo = providers.Singleton(DjangoArticleRepository)
    tag_repo = providers.Singleton(DjangoTagRepository)
    comment_repo = providers.Singleton(DjangoCommentRepository)
    favorite_repo = providers.Singleton(DjangoFavoriteRepository)

    article_service = providers.Factory(
        ArticleService,
        article_repo=article_repo,
        tag_repo=tag_repo,
        favorite_repo=favorite_repo
    )

    comment_service = providers.Factory(
        CommentService,
        comment_repo=comment_repo
    )

# Экземпляр контейнера (импортируется в apps.ready)
container = Container()
