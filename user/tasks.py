from datetime import timedelta
from celery import shared_task
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.utils import timezone

User = get_user_model()


@shared_task
def deactivate_inactive_users():
    # Вычисляем дату ровно 30 дней назад с учетом часового пояса
    threshold_date = timezone.now() - timedelta(days=30)

    # Блокируем пользователей, заходивших более 30 дней назад или ни разу не заходивших.
    # Исключаем суперпользователей, чтобы случайно не заблокировать администраторов
    # пользователь заходил, но более 30 дней назад
    inactive_login = Q(last_login__lt=threshold_date)

    #пользователь ни разу не заходил, и с момента регистрации прошло более 30 дней
    never_logged_in = Q(last_login__isnull=True, date_joined__lt=threshold_date)

    deactivated_count = User.objects.filter(
        inactive_login | never_logged_in,
        is_active=True,
        is_superuser=False,
    ).update(is_active=False)

    return f"Заблокировано неактивных пользователей: {deactivated_count}"
