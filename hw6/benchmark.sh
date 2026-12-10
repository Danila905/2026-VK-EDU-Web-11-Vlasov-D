#!/bin/sh
set -eu
export LC_ALL=C
cd "$(dirname "$0")/.."
mkdir -p hw6/ab
command -v ab >/dev/null || { echo 'Не найдена утилита ab'; exit 1; }

measure() {
    name=$1
    url=$2
    curl -fsS "$url" | cmp core/static/sample.html -
    ab -n 1000 -c 10 "$url" > "hw6/ab/$name.txt"
}

measure nginx_static      http://127.0.0.1/sample.html
measure gunicorn_static   http://127.0.0.1:8081/sample.html
measure gunicorn_dynamic  http://127.0.0.1:8081/
measure nginx_proxy       http://127.0.0.1/bench/

curl -fsS http://127.0.0.1/bench-cache/ > /dev/null
curl -fsS -D - -o /dev/null http://127.0.0.1/bench-cache/ | grep -i 'X-Cache: HIT'
measure nginx_cache       http://127.0.0.1/bench-cache/

python3 - <<'PY'
import re
from pathlib import Path

cases = [
    ('nginx_static', 'Статика напрямую через nginx'),
    ('gunicorn_static', 'Статика напрямую через Gunicorn'),
    ('gunicorn_dynamic', 'Динамика напрямую через Gunicorn'),
    ('nginx_proxy', 'Динамика через nginx без кеша'),
    ('nginx_cache', 'Динамика через nginx с кешем'),
]
rates = {}
size = Path('core/static/sample.html').stat().st_size
lines = [
    '# Сравнение производительности',
    '',
    f'Apache Benchmark: 1000 запросов, 10 одновременно. Размер ответа — {size} байт.',
    '',
    '| Вариант | Запросов в секунду |',
    '|---|---:|',
]

for key, title in cases:
    text = Path(f'hw6/ab/{key}.txt').read_text()
    for field, expected in [('Complete requests', 1000), ('Failed requests', 0),
                            ('Non-2xx responses', 0), ('Document Length', size)]:
        value = re.search(rf'^{field}:\s+(\d+)', text, re.M)
        if value is None and field == 'Non-2xx responses':
            continue
        if value is None or int(value[1]) != expected:
            raise SystemExit(f'Проверь {field} в hw6/ab/{key}.txt')
    rates[key] = float(re.search(r'Requests per second:\s+([\d.]+)', text)[1])
    lines.append(f'| {title} | {rates[key]:.2f} |')

lines += ['', '## Выводы', '']
for title, first, second in [
    ('Статика nginx относительно динамики WSGI напрямую', 'nginx_static', 'gunicorn_dynamic'),
    ('Статика nginx относительно того же файла через Gunicorn', 'nginx_static', 'gunicorn_static'),
    ('Влияние proxy_cache при проксировании через nginx', 'nginx_cache', 'nginx_proxy'),
]:
    ratio = rates[first] / rates[second]
    lines.append(f'- {title}: {ratio:.2f}× по числу запросов в секунду.')

lines += ['', 'Коэффициент больше 1 означает ускорение, меньше 1 — снижение производительности.',
          'Полный вывод Apache Benchmark находится в каталоге ab/.']
report = '\n'.join(lines) + '\n'
Path('hw6/results.md').write_text(report)
print(report)
PY
