const searchForm = document.querySelector('.search-box');
const searchInput = searchForm.querySelector('.search-input');
const results = searchForm.querySelector('.search-results');
let timer;
let version = 0;

function closeResults() {
    clearTimeout(timer);
    version++;
    results.hidden = true;
    results.replaceChildren();
}

searchInput.addEventListener('input', () => {
    closeResults();
    const query = searchInput.value.trim();
    if (!query) return;

    const current = version;
    timer = setTimeout(async () => {
        try {
            const url = new URL(searchForm.dataset.suggestions, location.origin);
            url.searchParams.set('q', query);
            const response = await fetch(url);
            if (!response.ok) return;

            const data = await response.json();
            if (current !== version) return;

            for (const item of data.items) {
                const link = document.createElement('a');
                link.href = item.url;
                link.textContent = item.title;
                results.append(link);
            }
            results.hidden = data.items.length === 0;
        } catch (error) {
            console.error(error);
        }
    }, 300);
});

searchForm.addEventListener('keydown', event => {
    if (event.key === 'Escape') closeResults();
});

document.addEventListener('click', event => {
    if (!searchForm.contains(event.target)) closeResults();
});
