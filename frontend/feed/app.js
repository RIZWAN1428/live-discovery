import { getJson } from "/shared/api.js";
import { $, element, link } from "/shared/dom.js";

const PLATFORM_NAMES = { youtube: "YouTube", mastodon: "Mastodon", bluesky: "Bluesky" };

let posts = [];
let controller = null;

async function loadFeed() {
  const topics = $("topics").value.trim();
  if (topics.length < 2) return;

  controller?.abort();
  controller = new AbortController();
  const { signal } = controller;

  posts = [];
  renderPosts();
  showStatus("Loading posts...");
  try {
    const data = await getJson("/api/feed", { topics }, signal);
    posts = data.posts;
    const about = data.topics.join(", ");
    const missing = data.unavailable.length
      ? ` Not available right now: ${data.unavailable.join(", ")}.`
      : "";
    showStatus((posts.length
      ? `${posts.length} recent posts about ${about}.`
      : `No recent posts about ${about}. Try another topic.`) + missing);
    renderPosts();
  } catch (error) {
    if (error.name !== "AbortError") showStatus(error.message, true);
  }
}

function showStatus(message, canRetry = false) {
  $("status").textContent = message;
  $("retry").hidden = !canRetry;
}

function renderPosts() {
  const ordered = $("sort").value === "newest"
    ? [...posts].sort((a, b) => new Date(b.published_at) - new Date(a.published_at))
    : posts;
  $("posts").replaceChildren(...ordered.map(postCard));
}

function postCard(post) {
  const time = element("time", timeAgo(post.published_at), "muted");
  time.title = new Date(post.published_at).toLocaleString();

  const header = element("div", "", "post-header");
  header.append(
    element("span", PLATFORM_NAMES[post.platform], `badge ${post.platform}`),
    element("strong", post.author),
    time,
  );

  const card = element("li", "", "card");
  card.append(header);
  if (post.image) card.append(media(post));
  card.append(
    element("p", post.text),
    link(`Open on ${PLATFORM_NAMES[post.platform]}`, post.url),
  );
  return card;
}

function media(post) {
  const isYouTube = post.platform === "youtube";
  const box = isYouTube ? element("button") : link("", post.url);
  box.className = `media ${post.type}`;
  box.setAttribute("aria-label", isYouTube ? "Play video" : "Open original post");
  if (isYouTube) box.addEventListener("click", () => box.replaceWith(player(post)));

  const image = document.createElement("img");
  image.src = post.image;
  image.alt = "";
  image.loading = "lazy";
  image.addEventListener("error", () => box.remove());
  box.append(image);
  return box;
}

function player(post) {
  const videoId = post.id.replace("youtube/", "");
  const frame = document.createElement("iframe");
  frame.src = `https://www.youtube-nocookie.com/embed/${videoId}?autoplay=1`;
  frame.title = post.text;
  frame.allow = "autoplay; encrypted-media; fullscreen";
  return frame;
}

function timeAgo(date) {
  const minutes = Math.max(0, Math.round((Date.now() - new Date(date)) / 60000));
  if (minutes < 60) return `${minutes} min ago`;
  const hours = Math.round(minutes / 60);
  return hours < 24 ? `${hours} h ago` : `${Math.round(hours / 24)} d ago`;
}

$("topic-form").addEventListener("submit", (event) => { event.preventDefault(); loadFeed(); });
$("sort").addEventListener("change", renderPosts);
$("retry").addEventListener("click", loadFeed);
loadFeed();