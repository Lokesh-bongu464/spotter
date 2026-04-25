// Main application logic
document.addEventListener('DOMContentLoaded', () => {
    const startInput = document.getElementById('start-input');
    const endInput = document.getElementById('end-input');
    const mpgInput = document.getElementById('mpg-input');
    const tankInput = document.getElementById('tank-input');
    const rangeDisplay = document.getElementById('range-display');
    const heroRange = document.getElementById('hero-range');
    const heroMpg = document.getElementById('hero-mpg');
    const searchBtn = document.getElementById('search-btn');
    const heroSection = document.getElementById('hero-section');
    const resultsSection = document.getElementById('results-section');
    const loadingState = document.getElementById('loading-state');
    const errorState = document.getElementById('error-state');
    const errorMessage = document.getElementById('error-message');
    const errorDismiss = document.getElementById('error-dismiss');

    let mapInitialized = false;

    // ---- Autocomplete ----
    function setupAutocomplete(input, listEl) {
        let debounceTimer = null;
        let activeIndex = -1;

        function showList(items) {
            listEl.textContent = '';
            if (items.length === 0) {
                listEl.classList.add('hidden');
                return;
            }
            items.forEach((city, i) => {
                const li = document.createElement('li');
                li.textContent = city;
                li.addEventListener('mousedown', (e) => {
                    e.preventDefault();
                    input.value = city;
                    listEl.classList.add('hidden');
                });
                listEl.appendChild(li);
            });
            activeIndex = -1;
            listEl.classList.remove('hidden');
        }

        function updateActive() {
            const items = listEl.querySelectorAll('li');
            items.forEach((li, i) => {
                li.classList.toggle('ac-active', i === activeIndex);
            });
        }

        input.addEventListener('input', () => {
            const q = input.value.trim();
            clearTimeout(debounceTimer);
            if (q.length < 2) {
                listEl.classList.add('hidden');
                return;
            }
            debounceTimer = setTimeout(async () => {
                try {
                    const resp = await fetch('/api/cities/?q=' + encodeURIComponent(q));
                    const data = await resp.json();
                    showList(data);
                } catch (_) {
                    listEl.classList.add('hidden');
                }
            }, 200);
        });

        input.addEventListener('keydown', (e) => {
            const items = listEl.querySelectorAll('li');
            if (!items.length || listEl.classList.contains('hidden')) return;

            if (e.key === 'ArrowDown') {
                e.preventDefault();
                activeIndex = Math.min(activeIndex + 1, items.length - 1);
                updateActive();
            } else if (e.key === 'ArrowUp') {
                e.preventDefault();
                activeIndex = Math.max(activeIndex - 1, 0);
                updateActive();
            } else if (e.key === 'Enter' && activeIndex >= 0) {
                e.preventDefault();
                input.value = items[activeIndex].textContent;
                listEl.classList.add('hidden');
            } else if (e.key === 'Escape') {
                listEl.classList.add('hidden');
            }
        });

        input.addEventListener('blur', () => {
            setTimeout(() => listEl.classList.add('hidden'), 150);
        });
    }

    setupAutocomplete(startInput, document.getElementById('start-suggestions'));
    setupAutocomplete(endInput, document.getElementById('end-suggestions'));

    function updateRangeDisplay() {
        const mpg = parseFloat(mpgInput.value) || 10;
        const tank = parseFloat(tankInput.value) || 50;
        const range = Math.round(mpg * tank);
        rangeDisplay.textContent = range + ' mi';
        heroRange.textContent = range + ' mi';
        heroMpg.textContent = mpg + ' mpg';
    }

    mpgInput.addEventListener('input', updateRangeDisplay);
    tankInput.addEventListener('input', updateRangeDisplay);

    function showState(state) {
        heroSection.classList.add('hidden');
        resultsSection.classList.add('hidden');
        loadingState.classList.add('hidden');
        errorState.classList.add('hidden');

        if (state === 'hero') heroSection.classList.remove('hidden');
        if (state === 'results') resultsSection.classList.remove('hidden');
        if (state === 'loading') loadingState.classList.remove('hidden');
        if (state === 'error') errorState.classList.remove('hidden');
    }

    function showError(msg) {
        errorMessage.textContent = msg;
        showState('error');
    }

    function formatNumber(num) {
        return new Intl.NumberFormat('en-US').format(num);
    }

    function el(tag, attrs, children) {
        const element = document.createElement(tag);
        if (attrs) {
            Object.entries(attrs).forEach(([key, value]) => {
                if (key === 'style' && typeof value === 'object') {
                    Object.assign(element.style, value);
                } else if (key === 'className') {
                    element.className = value;
                } else {
                    element.setAttribute(key, value);
                }
            });
        }
        if (children !== undefined) {
            if (typeof children === 'string') {
                element.textContent = children;
            } else if (Array.isArray(children)) {
                children.forEach(child => {
                    if (child) element.appendChild(child);
                });
            }
        }
        return element;
    }

    function renderSummary(data) {
        document.getElementById('total-distance').textContent = formatNumber(data.route.distance_miles);
        document.getElementById('drive-time').textContent = data.route.duration_hours.toFixed(1);
        document.getElementById('total-cost').textContent = '$' + data.summary.total_fuel_cost.toFixed(2);
        document.getElementById('total-stops').textContent = data.summary.total_fuel_stops;
        document.getElementById('total-gallons').textContent = formatNumber(data.summary.total_gallons);
        document.getElementById('avg-price').textContent = '$' + data.summary.average_price_per_gallon.toFixed(3);
    }

    function renderStopsTable(stops) {
        const tbody = document.getElementById('stops-tbody');
        tbody.textContent = '';

        if (stops.length === 0) {
            const tr = el('tr', {}, [
                el('td', {
                    colspan: '8',
                    style: { textAlign: 'center', color: 'var(--text-muted)', padding: '32px' }
                }, 'No fuel stops needed — destination is within range!')
            ]);
            tbody.appendChild(tr);
            return;
        }

        stops.forEach(stop => {
            const tr = el('tr', {}, [
                el('td', { style: { fontFamily: 'var(--font-mono)', color: 'var(--green)', fontWeight: '700' } },
                    String(stop.stop_number)),
                el('td', {}, [
                    el('div', { className: 'station-name' }, stop.station_name),
                    el('div', { className: 'station-address' }, stop.address),
                ]),
                el('td', {}, stop.city + ', ' + stop.state),
                el('td', { className: 'price-cell' }, '$' + stop.price_per_gallon.toFixed(3)),
                el('td', { className: 'gallons-cell' }, String(stop.gallons_to_fill)),
                el('td', { className: 'cost-cell' }, '$' + stop.cost.toFixed(2)),
                el('td', { className: 'distance-cell' }, formatNumber(stop.distance_from_start_miles) + ' mi'),
                el('td', { className: 'range-cell' }, formatNumber(stop.remaining_range_on_arrival_miles) + ' mi'),
            ]);
            tbody.appendChild(tr);
        });
    }

    function renderMap(data) {
        if (!mapInitialized) {
            SpotterMap.init();
            mapInitialized = true;
        }
        SpotterMap.clear();

        SpotterMap.drawRoute(data.route.geometry);

        const startCoord = data.route.geometry[0];
        const endCoord = data.route.geometry[data.route.geometry.length - 1];
        SpotterMap.addStartMarker(startCoord[1], startCoord[0], data.start);
        SpotterMap.addEndMarker(endCoord[1], endCoord[0], data.end);

        data.fuel_stops.forEach(stop => {
            SpotterMap.addStopMarker(stop);
        });
    }

    async function fetchRoute() {
        const start = startInput.value.trim();
        const end = endInput.value.trim();

        if (!start || !end) {
            showError('Please enter both a start and end location.');
            return;
        }

        const mpg = parseFloat(mpgInput.value);
        const tankCapacity = parseFloat(tankInput.value);

        if (!mpg || mpg <= 0 || mpg > 100) {
            showError('Please enter a valid fuel efficiency (1-100 mpg).');
            return;
        }
        if (!tankCapacity || tankCapacity <= 0 || tankCapacity > 500) {
            showError('Please enter a valid tank capacity (1-500 gallons).');
            return;
        }

        showState('loading');
        searchBtn.disabled = true;

        try {
            const params = new URLSearchParams({
                start, end,
                mpg: mpg.toString(),
                tank_capacity: tankCapacity.toString(),
            });
            const response = await fetch('/api/route/?' + params);
            const data = await response.json();

            if (!response.ok) {
                showError(data.error || 'An unexpected error occurred.');
                return;
            }

            showState('results');
            renderSummary(data);
            renderStopsTable(data.fuel_stops);
            renderMap(data);
        } catch (err) {
            showError('Network error. Please check your connection and try again.');
        } finally {
            searchBtn.disabled = false;
        }
    }

    searchBtn.addEventListener('click', fetchRoute);

    endInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') fetchRoute();
    });

    startInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') endInput.focus();
    });

    errorDismiss.addEventListener('click', () => {
        showState('hero');
    });
});
