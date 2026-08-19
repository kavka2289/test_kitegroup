from django.db import models


class Lead(models.Model):
    class Status(models.TextChoices):
        NEW = 'new', 'Новая'
        IN_PROGRESS = 'in_progress', 'В работе'
        SUCCESS = 'success', 'Успешно'
        REJECTED = 'rejected', 'Отказ'

    class Source(models.TextChoices):
        WEBSITE = 'website', 'Сайт'
        CALL = 'call', 'Звонок'
        TELEGRAM = 'telegram', 'Telegram'
        EMAIL = 'email', 'Email'
        REFERRAL = 'referral', 'Рекомендация'
        CRM = 'crm', 'CRM'
        OTHER = 'other', 'Другое'

    name = models.CharField('Имя', max_length=150)
    phone = models.CharField('Телефон', max_length=32)
    comment = models.TextField('Комментарий', blank=True)
    source = models.CharField(
        'Источник',
        max_length=32,
        choices=Source.choices,
        default=Source.WEBSITE,
    )
    status = models.CharField(
        'Статус',
        max_length=32,
        choices=Status.choices,
        default=Status.NEW,
        db_index=True,
    )
    created_at = models.DateTimeField('Создана', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлена', auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'

    def __str__(self):
        return f'{self.name} — {self.get_status_display()}'
