const map = L.map("map").setView([28.61, 77.21], 11);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);

const layer = L.layerGroup().addTo(map);
const markers = new Map();

export function clearMap() {
  layer.clearLayers();
  markers.clear();
}

export function showOnMap(center, places) {
  clearMap();
  L.circleMarker([center.lat, center.lon], { radius: 9, color: "#c2410c", fillOpacity: 0.7 })
    .bindPopup("Search centre")
    .addTo(layer);

  for (const place of places) {
    const marker = L.marker([place.lat, place.lon], { title: place.name })
      .bindPopup(popup(place.name))
      .addTo(layer);
    markers.set(place.id, marker);
  }

  const points = [center, ...places].map(({ lat, lon }) => [lat, lon]);
  map.fitBounds(points, { padding: [30, 30], maxZoom: 15 });
}

export function focusPlace(id) {
  const marker = markers.get(id);
  if (!marker) return;
  map.setView(marker.getLatLng(), 17);
  marker.openPopup();
  document.getElementById("map").scrollIntoView({ behavior: "smooth", block: "center" });
}

function popup(name) {
  const node = document.createElement("strong");
  node.textContent = name;
  return node;
}