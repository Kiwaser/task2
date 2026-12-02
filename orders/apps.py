from django.apps import AppConfig
from django.db.models.signals import post_migrate


def create_default_categories(sender, **kwargs):
    """Если категорий ещё нет — создаёт стартовые."""
    from .models import Category

    if not Category.objects.exists():
        for name in ('3D-дизайн', '2D-дизайн', 'Эскиз'):
            Category.objects.create(name=name)


class OrdersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'orders'

    def ready(self):
        post_migrate.connect(create_default_categories, sender=self)
