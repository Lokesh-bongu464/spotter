// Map module — Leaflet map initialization and markers
const SpotterMap = {
    map: null,
    routeLayer: null,
    markersLayer: null,

    init() {
        this.map = L.map('map', {
            zoomControl: true,
            scrollWheelZoom: true,
        }).setView([39.8283, -98.5795], 4);

        const dark = L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
            attribution: '&copy; OpenStreetMap &copy; CARTO',
            subdomains: 'abcd',
            maxZoom: 19,
        });

        const light = L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
            attribution: '&copy; OpenStreetMap &copy; CARTO',
            subdomains: 'abcd',
            maxZoom: 19,
        });

        const satellite = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
            attribution: '&copy; Esri &mdash; Source: Esri, Maxar, Earthstar Geographics',
            maxZoom: 19,
        });

        // Default to dark
        dark.addTo(this.map);

        // Layer control (top-right)
        L.control.layers({
            'Dark': dark,
            'Light': light,
            'Satellite': satellite,
        }, null, { position: 'topright' }).addTo(this.map);

        this.routeLayer = L.layerGroup().addTo(this.map);
        this.markersLayer = L.layerGroup().addTo(this.map);
    },

    clear() {
        if (this.routeLayer) this.routeLayer.clearLayers();
        if (this.markersLayer) this.markersLayer.clearLayers();
    },

    drawRoute(geometry) {
        const latLngs = geometry.map(coord => [coord[1], coord[0]]);
        const polyline = L.polyline(latLngs, {
            color: '#3B82F6',
            weight: 4,
            opacity: 0.8,
        });
        this.routeLayer.addLayer(polyline);
        this.map.fitBounds(polyline.getBounds(), { padding: [40, 40] });
    },

    _createPopupContent(title, subtitle) {
        const container = document.createElement('div');
        const titleEl = document.createElement('div');
        titleEl.className = 'popup-title';
        titleEl.textContent = title;
        container.appendChild(titleEl);
        const subEl = document.createElement('div');
        subEl.className = 'popup-detail';
        subEl.textContent = subtitle;
        container.appendChild(subEl);
        return container;
    },

    addStartMarker(lat, lng, label) {
        const icon = L.divIcon({
            className: 'custom-marker marker-start',
            html: 'A',
            iconSize: [32, 32],
            iconAnchor: [16, 16],
        });
        const marker = L.marker([lat, lng], { icon });
        marker.bindPopup(this._createPopupContent(label, 'Start Location'));
        this.markersLayer.addLayer(marker);
    },

    addEndMarker(lat, lng, label) {
        const icon = L.divIcon({
            className: 'custom-marker marker-end',
            html: 'B',
            iconSize: [32, 32],
            iconAnchor: [16, 16],
        });
        const marker = L.marker([lat, lng], { icon });
        marker.bindPopup(this._createPopupContent(label, 'Destination'));
        this.markersLayer.addLayer(marker);
    },

    addStopMarker(stop) {
        const icon = L.divIcon({
            className: 'custom-marker marker-stop',
            html: stop.stop_number.toString(),
            iconSize: [28, 28],
            iconAnchor: [14, 14],
        });
        const marker = L.marker([stop.location.latitude, stop.location.longitude], { icon });

        // Build popup content with safe DOM methods
        const container = document.createElement('div');

        const title = document.createElement('div');
        title.className = 'popup-title';
        title.textContent = stop.station_name;
        container.appendChild(title);

        const addr = document.createElement('div');
        addr.className = 'popup-detail';
        addr.textContent = stop.address + ' — ' + stop.city + ', ' + stop.state;
        container.appendChild(addr);

        const price = document.createElement('div');
        price.className = 'popup-price';
        price.textContent = '$' + stop.price_per_gallon.toFixed(3) + '/gal';
        container.appendChild(price);

        const details = document.createElement('div');
        details.className = 'popup-detail';
        details.textContent = 'Fill: ' + stop.gallons_to_fill + ' gal | Cost: $' + stop.cost.toFixed(2) + ' | ' + stop.distance_from_start_miles + ' mi from start';
        container.appendChild(details);

        marker.bindPopup(container);
        this.markersLayer.addLayer(marker);
    },
};
