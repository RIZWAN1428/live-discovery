import { getJson } from "/shared/api.js";
import { clearMap, focusPlace, showOnMap } from "./map.js";

const $ = (id) => document.getElementById(id);

let userLocation = null;    // { label, lat, lon }
let locationRequest = 0;    // number of the latest location request
let searchController = null;

// ---------- WHERE ----------

function setLocation(location, note = "") {
  userLocation = location;
  $("location-label").textContent = `Searching near: ${location.label}. ${note}`;
  $("area-options").replaceChildren();
  runSearch();
}

function useGps() {
  const request = ++locationRequest;
  const fail = () => {
    if (request !== locationRequest) return;
    $("location-label").textContent = "Couldn't get your location. Please enter your area above.";
  };
  if (!navigator.geolocation) return fail();

  $("location-label").textContent = "Getting your location...";
  navigator.geolocation.getCurrentPosition(
    ({ coords }) => {
      if (request !== locationRequest) return;
      const note = coords.accuracy > 1000 ? "This is approximate, enter your area if it looks wrong." : "";
      setLocation({ label: "your location", lat: coords.latitude, lon: coords.longitude }, note);
    },
    fail,
    { timeout: 10000, maximumAge: 60000 },
  );
}

async function findArea(event) {
  event.preventDefault();
  const text = $("area-text").value.trim();
  if (text.length < 2) return;
  const request = ++locationRequest;
  $("area-options").replaceChildren();
  $("location-label").textContent = "Finding this area...";
  try {
    const locations = await getJson("/api/locations", { q: text });
    if (request !== locationRequest) return;
    $("location-label").textContent = locations.length
      ? "Choose the right one:"
      : "Couldn't find this place. Try a nearby area or city.";
    $("area-options").replaceChildren(...locations.map(areaOption));
  } catch (error) {
    if (request === locationRequest) $("location-label").textContent = error.message;
  }
}

function areaOption(location) {
  const button = element("button", location.label);
  button.addEventListener("click", () => setLocation(location));
  const item = document.createElement("li");
  item.append(button);
  return item;
}

// ---------- WHAT + SHOW ----------

async function runSearch() {
  const text = $("search-text").value.trim();
  if (text.length < 2) return;

  searchController?.abort();
  searchController = new AbortController();
  const { signal } = searchController;

  $("results").replaceChildren();
  clearMap();
  showStatus("Searching...");

  const params = { q: text, radius_m: $("radius").value };
  if (userLocation) {
    params.lat = userLocation.lat;
    params.lon = userLocation.lon;
  }
  try {
    const data = await getJson("/api/search", params, signal);
    const where = data.near ?? userLocation.label;
    const km = data.radius_m / 1000;
    showStatus(data.places.length
      ? `${data.places.length} results for ${data.category} within ${km} km of ${where}`
      : `No ${data.category} found within ${km} km of ${where}. Try a bigger distance.`);
    $("results").replaceChildren(...data.places.map(placeCard));
    showOnMap(data, data.places);
  } catch (error) {
    if (error.name !== "AbortError") showStatus(error.message, true);
  }
}

function showStatus(message, canRetry = false) {
  $("status").textContent = message;
  $("retry").hidden = !canRetry;
}

function placeCard(place) {
  const card = element("li", "", "card");
  card.append(
    element("h2", place.name),
    element("p", `${formatDistance(place.distance_m)} away (straight line)`, "muted"),
  );
  if (place.address) card.append(element("p", place.address));
  if (place.opening_hours) card.append(element("p", `Hours: ${place.opening_hours}`));
  const mapButton = element("button", "Show on map");
  mapButton.addEventListener("click", () => focusPlace(place.id));

  const directions = link("Directions",
    `https://www.google.com/maps/dir/?api=1&destination=${place.lat},${place.lon}`);
  directions.className = "directions";

  const actions = element("div", "", "actions");
  actions.append(mapButton);
  if (place.phone) actions.append(link(`Call ${place.phone}`, `tel:${place.phone}`));
  actions.append(directions);
  card.append(actions);
  return card;
}

function formatDistance(metres) {
  return metres < 1000 ? `${metres} m` : `${(metres / 1000).toFixed(1)} km`;
}

function element(tag, text = "", className = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = className;
  return node;
}

function link(text, href) {
  const node = element("a", text);
  node.href = href;
  node.target = "_blank";
  node.rel = "noopener";
  return node;
}

// ---------- EVENTS ----------

$("area-form").addEventListener("submit", findArea);
$("use-gps").addEventListener("click", useGps);
$("search-form").addEventListener("submit", (event) => { event.preventDefault(); runSearch(); });
$("radius").addEventListener("change", runSearch);
$("retry").addEventListener("click", runSearch);
useGps();