from datetime import timedelta

import jwt
from django.conf import settings
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from .models import Answer, Question


@never_cache
@require_GET
def token(request):
    claims = {
        'sub': str(request.user.pk) if request.user.is_authenticated else 'guest',
        'exp': timezone.now() + timedelta(minutes=15),
    }
    value = jwt.encode(claims, settings.CENTRIFUGO_TOKEN_KEY, algorithm='HS256')
    return JsonResponse({'token': value, 'url': settings.CENTRIFUGO_WS_URL})


@never_cache
@require_GET
def answer_card(request, question_id, answer_id):
    question = get_object_or_404(Question, pk=question_id)
    answers = Answer.objects.for_question(question, request.user)
    answer = get_object_or_404(answers, pk=answer_id)
    paginator = Paginator(answers, getattr(Answer, 'PER_PAGE', 30))
    context = {
        'question': question,
        'answer': answer,
        'page': paginator.page(1),
        'page_numbers': paginator.get_elided_page_range(1),
    }
    return JsonResponse({
        'card': render_to_string('includes/answer_card.html', context, request=request),
        'pagination': render_to_string('includes/pagination.html', context, request=request),
        'total': paginator.count,
    })
