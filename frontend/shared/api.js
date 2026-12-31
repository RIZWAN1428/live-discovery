export async function getJson(path, params, signal) {
  let response;
  try {
    response = await fetch(`${path}?${new URLSearchParams(params)}`, { signal });
  } catch (error) {
    if (error.name === "AbortError") throw error;
    throw new Error("Can't reach the server. Check your internet and try again.");
  }
  const body = await response.json().catch(() => ({}));
  signal?.throwIfAborted();
  if (!response.ok) {
    throw new Error(typeof body.detail === "string" ? body.detail : "Please check your input.");
  }
  return body;
}