from django.core.cache import cache

from .tasks import MEMBERS_KEY, TAGS_KEY, refresh_best_members, refresh_popular_tags


def sidebars(request):
    tags = cache.get(TAGS_KEY)
    members = cache.get(MEMBERS_KEY)
    return {
        'popular_tags': refresh_popular_tags() if tags is None else tags,
        'best_members': refresh_best_members() if members is None else members,
    }
