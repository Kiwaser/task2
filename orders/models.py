from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField('Название', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name


class Order(models.Model):
    NEW = 'new'
    IN_PROGRESS = 'in_progress'
    DONE = 'done'
    STATUS_CHOICES = [
        (NEW, 'Новая'),
        (IN_PROGRESS, 'Принято в работу'),
        (DONE, 'Выполнено'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name='orders', verbose_name='Автор')
    title = models.CharField('Название', max_length=200)
    description = models.TextField('Описание')
    # При удалении категории удаляются все её заявки
    category = models.ForeignKey(Category, on_delete=models.CASCADE,
                                 related_name='orders', verbose_name='Категория')
    image = models.ImageField('Фото помещения / план', upload_to='plans/')
    created_at = models.DateTimeField('Дата и время', auto_now_add=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default=NEW)
    comment = models.TextField('Комментарий', blank=True)
    design_image = models.ImageField('Изображение дизайна', upload_to='designs/',
                                     blank=True, null=True)

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created_at']

    def __str__(self):
        return self.title
