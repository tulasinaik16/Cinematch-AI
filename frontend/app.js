let typingTimer;
let currentSearchId = 0;

// Health Check
async function checkHealth() {
    try {
        const res = await fetch('/api/health');
        const data = await res.json();
        if (data.endee_connected) {
            statusDot.classList.add('connected');
            statusText.textContent = 'System Operational';
        } else {
            statusDot.classList.remove('connected');
            statusText.textContent = 'Endee DB Disconnected';
        }
    } catch (e) {
        statusDot.classList.remove('connected');
        statusText.textContent = 'Backend Offline';
    }
}

// Check every 5s
checkHealth();
setInterval(checkHealth, 5000);

// Search
searchInput.addEventListener('input', () => {
    clearTimeout(typingTimer);

    // Invalidate any previous/pending requests immediately
    currentSearchId++;

    const query = searchInput.value.trim();
    if (query.length > 0) {
        typingTimer = setTimeout(() => performSearch(query), 300);
    } else {
        resultsContainer.innerHTML = '';
    }
});

async function performSearch(query) {
    // currentSearchId is already updated by the input event
    const mySearchId = currentSearchId;

    try {
        const res = await fetch('/api/search', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: query, k: 20 })
        });

        if (!res.ok) throw new Error('Search failed');

        const results = await res.json();

        // Race condition check: Only display if this is still the latest request
        if (mySearchId === currentSearchId) {
            displayResults(results);
        }
    } catch (err) {
        console.error(err);
    }
}

function displayResults(results) {
    resultsContainer.innerHTML = '';

    if (results.length === 0) {
        resultsContainer.innerHTML = '<div style="grid-column: 1/-1; text-align:center; color: var(--text-muted);">No movies found matching that description.</div>';
        return;
    }

    results.forEach((movie, index) => {
        const card = document.createElement('div');
        card.className = 'movie-card';
        card.style.animationDelay = `${index * 0.1}s`;

        card.innerHTML = `
            <div class="movie-rating">${movie.rating} ★</div>
            <div class="movie-info">
                <h3 class="movie-title">${movie.title}</h3>
                <p class="movie-genre">${movie.genre}</p>
                <div class="movie-divider"></div>
                <p class="movie-plot">${movie.plot}</p>
            </div>
            <div class="similarity-bar" style="width: ${movie.score * 100}%"></div>
        `;
        resultsContainer.appendChild(card);
    });
}
