(async function () {
    const list = document.getElementById('live-answers');

    async function readJSON(url) {
        const response = await fetch(url);
        if (!response.ok) throw new Error('HTTP ' + response.status);
        return response.json();
    }

    const config = await readJSON(list.dataset.token);
    const client = new Centrifuge(config.url, {
        token: config.token,
        getToken: async () => (await readJSON(list.dataset.token)).token,
    });
    const channel = client.newSubscription('questions:' + list.dataset.question);
    const seen = new Set();

    async function showAnswer(id) {
        if (seen.has(id) || document.getElementById('answer-' + id)) return;

        if (list.dataset.page !== '1') {
            seen.add(id);
            alert('У вопроса появился новый ответ.');
            return;
        }

        const url = list.dataset.card.replace('/0/card/', '/' + id + '/card/');
        const data = await readJSON(url);
        list.querySelector('.form-card')?.remove();

        const first = list.querySelector('.answer-card');
        if (first?.querySelector('.correct')) {
            first.insertAdjacentHTML('afterend', data.card);
        } else {
            list.insertAdjacentHTML('afterbegin', data.card);
        }
        seen.add(id);

        const cards = list.querySelectorAll('.answer-card');
        if (cards.length > Number(list.dataset.limit)) cards[cards.length - 1].remove();

        document.querySelectorAll('[data-answer-count]').forEach(element => {
            element.textContent = data.total;
        });
        document.getElementById('answer-pages').innerHTML = data.pagination;
    }

    let pending = Promise.resolve();
    channel.on('publication', event => {
        pending = pending.then(() => showAnswer(event.data.answer_id)).catch(console.error);
    });
    channel.subscribe();
    client.connect();
})().catch(console.error);
