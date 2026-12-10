from html import escape
from pathlib import Path
from urllib.parse import parse_qsl


def params_html(params):
    return ''.join(
        f'<li>{escape(name)} = {escape(value)}</li>'
        for name, value in params
    )


def document(get_params, post_params):
    return (
        '<!doctype html><html lang="ru"><meta charset="utf-8">'
        '<title>Проверка WSGI</title><h1>Параметры запроса</h1>'
        f'<h2>GET</h2><ul>{params_html(get_params)}</ul>'
        f'<h2>POST</h2><ul>{params_html(post_params)}</ul></html>'
    ).encode('utf-8')


SAMPLE = Path(__file__).resolve().parents[1] / 'core/static/sample.html'


def application(environ, start_response):
    path = environ['PATH_INFO']
    status = '200 OK'

    if path == '/sample.html':
        body = SAMPLE.read_bytes()
    elif path == '/':
        get_params = parse_qsl(environ['QUERY_STRING'], keep_blank_values=True)
        post_params = []
        if environ['REQUEST_METHOD'] == 'POST':
            size = int(environ.get('CONTENT_LENGTH') or 0)
            data = environ['wsgi.input'].read(size).decode('utf-8')
            post_params = parse_qsl(data, keep_blank_values=True)
        body = document(get_params, post_params)
    else:
        status = '404 Not Found'
        body = b'Not found'

    start_response(status, [
        ('Content-Type', 'text/html; charset=utf-8'),
        ('Content-Length', str(len(body))),
    ])
    return [body]
