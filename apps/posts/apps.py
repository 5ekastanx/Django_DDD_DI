from django.apps import AppConfig

class PostsConfig(AppConfig):
    name = "apps.posts"

    def ready(self):
        # импортируем контейнер только когда Django уже загружен
        from apps.posts.application.containers import container
        
        container.wire(
            packages=[
                "apps.posts.api",
                "apps.posts.application",
            ]
        )
