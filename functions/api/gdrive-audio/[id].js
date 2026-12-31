// Cloudflare Pages Function: streaming pass-through for public Google Drive audiobook MP3s.
// Keeps 100% of MP3 files strictly in Google Drive (zero MP3s stored in R2 or Pages)
// while removing Google Drive's `Cross-Origin-Resource-Policy: same-site` header so native
// HTML5 <audio> streaming + Range seeking work cleanly in every browser.

const ID_RE = /^[A-Za-z0-9_-]{15,64}$/;

export async function onRequestGet({ params, request }) {
  const id = String(params.id || "").trim();
  if (!ID_RE.test(id)) {
    return new Response("Invalid Drive file ID", { status: 400 });
  }

  const upstreamUrl = `https://drive.usercontent.google.com/download?id=${encodeURIComponent(id)}&export=download`;
  const reqHeaders = new Headers();
  const range = request.headers.get("Range");
  if (range) reqHeaders.set("Range", range);

  const up = await fetch(upstreamUrl, {
    method: "GET",
    headers: reqHeaders,
    redirect: "follow",
  });

  if (!up.ok && up.status !== 206) {
    return new Response(`Upstream Drive error ${up.status}`, { status: up.status });
  }

  const headers = new Headers();
  headers.set("Content-Type", up.headers.get("Content-Type") || "audio/mpeg");
  const cl = up.headers.get("Content-Length");
  if (cl) headers.set("Content-Length", cl);
  const cr = up.headers.get("Content-Range");
  if (cr) headers.set("Content-Range", cr);
  headers.set("Accept-Ranges", up.headers.get("Accept-Ranges") || "bytes");
  headers.set("Cache-Control", "public, max-age=86400");
  headers.set("Cross-Origin-Resource-Policy", "cross-origin");
  headers.set("Access-Control-Allow-Origin", "*");
  headers.set("Content-Disposition", "inline");

  return new Response(up.body, {
    status: up.status,
    headers,
  });
}
