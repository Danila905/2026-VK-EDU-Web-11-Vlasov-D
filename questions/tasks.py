import requests
from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from .models import Answer


@shared_task(autoretry_for=(requests.RequestException,), retry_backoff=True, max_retries=4)
def publish_answer(question_id, answer_id):
    response = requests.post(
        settings.CENTRIFUGO_PUBLISH_URL,
        headers={'X-API-Key': settings.CENTRIFUGO_HTTP_API_KEY},
        json={
            'channel': f'questions:{question_id}',
            'data': {'answer_id': answer_id},
        },
        timeout=5,
    )
    response.raise_for_status()
    result = response.json()
    if 'error' in result:
        raise RuntimeError(result['error'])


@shared_task(autoretry_for=(OSError,), retry_backoff=True, max_retries=4)
def notify_author(answer_id):
    answer = Answer.objects.select_related('question__author', 'author').get(pk=answer_id)
    question = answer.question

    if question.author.email:
        send_mail(
            'Новый ответ на ваш вопрос',
            f'Вопрос: {question.title}\nОтвет от {answer.author.username}:\n{answer.text}\n\n'
            f'Ссылка на ответ: {settings.SITE_URL}{answer.get_absolute_url()}',
            settings.DEFAULT_FROM_EMAIL,
            [question.author.email],
        )
