import os
import socket

from django.conf import settings


def show_toolbar(request):
    if not settings.DEBUG:
        return False

    address = request.META.get('REMOTE_ADDR')
    if address in settings.INTERNAL_IPS:
        return True

    proxy = os.environ.get('DEBUG_TOOLBAR_PROXY')
    if not proxy:
        return False

    try:
        return address in socket.gethostbyname_ex(proxy)[2]
    except OSError:
        return False
