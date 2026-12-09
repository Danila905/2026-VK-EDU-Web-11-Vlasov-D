async function sendAction(url, values) {
    const token = document.querySelector('[name="csrfmiddlewaretoken"]');
    if (!token) throw new Error('Войдите в аккаунт и обновите страницу.');

    const response = await fetch(url, {
        method: 'POST',
        headers: {'X-CSRFToken': token.value, 'Accept': 'application/json'},
        body: new URLSearchParams(values),
    });

    if (response.status === 401) {
        const login = new URL(document.body.dataset.loginUrl, location.origin);
        login.searchParams.set('next', location.pathname + location.search);
        location.assign(login);
        return null;
    }

    if (!response.headers.get('Content-Type')?.includes('application/json')) {
        throw new Error('Ошибка сервера ' + response.status + '. Обновите страницу.');
    }
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);
    return data;
}

async function vote(button) {
    const box = button.closest('.vote-box');
    const arrows = Array.from(box.querySelectorAll('button'));
    const previous = arrows.map(arrow => arrow.disabled);
    arrows.forEach(arrow => { arrow.disabled = true; });

    try {
        const data = await sendAction(box.dataset.voteUrl, {
            id: box.dataset.id,
            value: button.getAttribute('aria-pressed') === 'true' ? 0 : button.dataset.value,
        });
        if (!data) return;

        box.querySelector('b').textContent = data.rating;
        for (const arrow of arrows) {
            const value = Number(arrow.dataset.value);
            const selected = value === data.value;
            arrow.disabled = false;
            arrow.setAttribute('aria-pressed', String(selected));
            arrow.classList.toggle('on', selected && value === 1);
            arrow.classList.toggle('down', selected && value === -1);
            arrow.title = selected ? 'Снять оценку' : '';
        }
    } catch (error) {
        arrows.forEach((arrow, index) => { arrow.disabled = previous[index]; });
        throw error;
    }
}

async function markCorrect(button) {
    const choices = Array.from(document.querySelectorAll('button[data-correct-url]'));
    const previous = choices.map(choice => choice.disabled);
    choices.forEach(choice => { choice.disabled = true; });

    try {
        const data = await sendAction(button.dataset.correctUrl, {
            question: button.dataset.question,
            answer: button.dataset.answer,
        });
        if (!data) return;

        for (const choice of choices) {
            const selected = Number(choice.dataset.answer) === data.answer;
            choice.disabled = selected;
            choice.classList.toggle('correct', selected);
            choice.classList.toggle('empty-correct', !selected);
            choice.querySelector('.square').classList.toggle('checked', selected);
            choice.querySelector('img').hidden = !selected;
            choice.querySelector('[data-label]').textContent =
                selected ? 'Правильный ответ' : 'Отметить правильным';
        }
    } catch (error) {
        choices.forEach((choice, index) => { choice.disabled = previous[index]; });
        throw error;
    }
}

document.addEventListener('click', async event => {
    const button = event.target.closest('button[data-value], button[data-correct-url]');
    if (!button || button.disabled) return;

    try {
        if (button.hasAttribute('data-correct-url')) await markCorrect(button);
        else await vote(button);
    } catch (error) {
        alert(error instanceof TypeError ? 'Проверьте соединение и повторите попытку.' : error.message);
    }
});
