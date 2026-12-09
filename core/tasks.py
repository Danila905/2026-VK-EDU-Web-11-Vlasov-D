from collections import Counter
from datetime import timedelta

from celery import shared_task
from dateutil.relativedelta import relativedelta
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.db.models import Count, Sum
from django.utils import timezone

from questions.models import Answer, Question, Tag

TAGS_KEY = 'sidebar:popular_tags'
MEMBERS_KEY = 'sidebar:best_members'


@shared_task(ignore_result=True)
def refresh_popular_tags():
    since = timezone.now() - relativedelta(months=3)
    tags = Tag.objects.filter(questions__created__gte=since).annotate(
        question_count=Count('questions')
    ).order_by('-question_count', 'pk')[:10]

    rows = [
        {'name': tag.name, 'url': tag.get_absolute_url(), 'question_count': tag.question_count}
        for tag in tags
    ]
    cache.set(TAGS_KEY, rows)
    return rows


@shared_task(ignore_result=True)
def refresh_best_members():
    since = timezone.now() - timedelta(days=7)
    scores = Counter()

    for model in (Question, Answer):
        totals = model.objects.filter(created__gte=since).values('author_id').annotate(
            score=Sum('likes__value', default=0)
        )
        for row in totals:
            scores[row['author_id']] += row['score']

    top = sorted(scores, key=lambda pk: (-scores[pk], pk))[:10]
    users = get_user_model().objects.select_related('profile').in_bulk(top)
    rows = []

    for pk in top:
        user = users.get(pk)
        if user is None:
            continue
        avatar = getattr(getattr(user, 'profile', None), 'avatar', None)
        rows.append({
            'name': user.get_full_name() or user.username,
            'avatar': {'url': avatar.url} if avatar else None,
            'score': scores[pk],
        })

    cache.set(MEMBERS_KEY, rows)
    return rows
