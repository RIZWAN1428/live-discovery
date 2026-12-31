const content = document.getElementById("content");
const toggle = document.getElementById("map-toggle");

const map = L.map("map").setView([28.61, 77.21], 11);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);

const layer = L.layerGroup().addTo(map);
const markers = new Map();
let points = [];

export function clearMap() {
  layer.clearLayers();
  markers.clear();
  points = [];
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
  points = [center, ...places].map(({ lat, lon }) => [lat, lon]);
  fitPoints();
}

export function focusPlace(id) {
  const marker = markers.get(id);
  if (!marker) return;
  setMapOpen(true);
  map.setView(marker.getLatLng(), 17);
  marker.openPopup();
  document.getElementById("map").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function fitPoints() {
  map.invalidateSize();
  const isVisible = map.getSize().x > 0;
  if (isVisible && points.length) map.fitBounds(points, { padding: [30, 30], maxZoom: 15 });
}

function setMapOpen(open) {
  content.classList.toggle("map-open", open);
  toggle.textContent = open ? "Hide map" : "Show map";
  map.invalidateSize();
}

function popup(name) {
  const node = document.createElement("strong");
  node.textContent = name;
  return node;
}

toggle.addEventListener("click", () => {
  const open = !content.classList.contains("map-open");
  setMapOpen(open);
  if (open) fitPoints();
});