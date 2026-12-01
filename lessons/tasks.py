from celery import shared_task
from django.core.mail import send_mail

from django.conf import settings

from lessons.models import Course
from user.models import Subscribe


@shared_task
def send_course_update_email(course_id):
    """ Отправляет письма всем подписчикам при обновлении курса. """
    course = Course.objects.filter(id=course_id).first()
    if not course:
        return

    # Получаем список email-адресов всех подписанных на этот курс пользователей
    subscriptions = Subscribe.objects.filter(course=course).select_related('user')
    recipient_list = [sub.user.email for sub in subscriptions if sub.user.email]

    if recipient_list:
        send_mail(
            subject=f'Обновление курса «{course.title}»',
            message=f'Материалы курса «{course.title}» были обновлены. '
                    f'Зайдите на платформу, чтобы ознакомиться с изменениями.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            fail_silently=False,
        )