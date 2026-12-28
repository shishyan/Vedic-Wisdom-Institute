#!/usr/bin/env python3
"""
Build SEO & PWA artifacts + minify large static JSON payloads for https://gurukuladesam.org/
Outputs:
  - sitemap.xml (all public HTML pages)
  - robots.txt
  - manifest.json (Android/iOS installable PWA)
  - sw.js (Network-First Service Worker with offline cache)
  - Minifies large JSON files (> 500 KB in data/) with strict round-trip verification
"""
from __future__ import annotations

import datetime
import json
import os
from pathlib import Path

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
BASE_URL = "https://gurukuladesam.org"
EXCLUDE_DIRS = {".git", ".github", "node_modules", "scripts", "tools", "__pycache__", ".venv", "tmp"}
HIGH_PRIORITY_DIRS = {"", "books", "reader", "thirukkural-classes", "academy", "boards", "sacred-lives", "puranas", "videos", "levels", "courses", "school", "college", "university"}


def build_sitemap_and_robots() -> int:
    urls = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS and not d.startswith("."))
        for fn in sorted(filenames):
            if not fn.endswith(".html") or fn.startswith("_"):
                continue
            p = Path(dirpath) / fn
            rel = p.relative_to(ROOT).as_posix()
            if rel == "index.html":
                loc = f"{BASE_URL}/"
                prio = "1.0"
                freq = "daily"
            elif rel.endswith("/index.html"):
                sub = rel[:-len("index.html")]
                loc = f"{BASE_URL}/{sub}"
                top = sub.split("/")[0]
                prio = "0.9" if top in HIGH_PRIORITY_DIRS and sub.count("/") == 1 else "0.7"
                freq = "weekly"
            else:
                loc = f"{BASE_URL}/{rel}"
                prio = "0.6"
                freq = "weekly"
            mtime = datetime.datetime.fromtimestamp(p.stat().st_mtime, tz=datetime.timezone.utc).strftime("%Y-%m-%d")
            urls.append((loc, mtime, freq, prio))

    urls.sort(key=lambda x: (-float(x[3]), x[0]))
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, mtime, freq, prio in urls:
        lines.append(
            f"  <url><loc>{loc}</loc><lastmod>{mtime}</lastmod><changefreq>{freq}</changefreq><priority>{prio}</priority></url>"
        )
    lines.append("</urlset>\n")
    (ROOT / "sitemap.xml").write_text("\n".join(lines), encoding="utf-8")

    robots = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /scripts/\n"
        "\n"
        f"Sitemap: {BASE_URL}/sitemap.xml\n"
    )
    (ROOT / "robots.txt").write_text(robots, encoding="utf-8")
    print(f"[SEO] Generated sitemap.xml ({len(urls)} URLs) and robots.txt")
    return len(urls)


def build_pwa() -> None:
    manifest = {
        "name": "Guru Kula Desam — Vedic Wisdom Institute",
        "short_name": "GuruKulaDesam",
        "description": "Free 4-language Vedic Gurukulam library (214 textbooks, 133 Thirukkural classes, 108 Sacred Lives, Indian School Boards & devotional media).",
        "start_url": "/?source=pwa",
        "scope": "/",
        "display": "standalone",
        "orientation": "portrait-primary",
        "background_color": "#fbf7ef",
        "theme_color": "#7b1d26",
        "icons": [
            {"src": "/assets/logo.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "/assets/logo.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    sw = """// Guru Kula Desam — Network-First Service Worker (always fresh when online, readable offline)
const CACHE_NAME = 'gkd-university-v1';
const CORE_SHELL = ['/', '/index.html', '/manifest.json', '/assets/logo.png'];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(CORE_SHELL)).catch(() => {})
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  // Skip large audio/video/PDF binaries from SW cache so mobile storage stays lean
  if (/\\.(mp3|mp4|wav|pdf|zip)$/i.test(url.pathname)) return;

  event.respondWith(
    fetch(req)
      .then((res) => {
        if (res && res.status === 200) {
          const clone = res.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(req, clone)).catch(() => {});
        }
        return res;
      })
      .catch(() => caches.match(req).then((cached) => cached || caches.match('/index.html')))
  );
});
"""
    (ROOT / "sw.js").write_text(sw, encoding="utf-8")
    print("[PWA] Generated manifest.json and Network-First sw.js")


def minify_large_json(min_bytes: int = 500_000) -> tuple[int, int, int]:
    data_dir = ROOT / "data"
    count = 0
    before_total = 0
    after_total = 0
    for p in sorted(data_dir.rglob("*.json")):
        sz = p.stat().st_size
        if sz < min_bytes:
            continue
        raw = p.read_text(encoding="utf-8")
        obj = json.loads(raw)
        compact = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        if len(compact.encode("utf-8")) < sz - 1024:
            # Verify round-trip parse before overwriting
            assert json.loads(compact) == obj
            p.write_text(compact, encoding="utf-8")
            new_sz = p.stat().st_size
            before_total += sz
            after_total += new_sz
            count += 1
    saved_mb = (before_total - after_total) / (1024 * 1024)
    print(f"[JSON] Minified {count} large JSON files: {before_total/1e6:.1f} MB -> {after_total/1e6:.1f} MB (saved {saved_mb:.1f} MB)")
    return count, before_total, after_total


def main() -> None:
    build_sitemap_and_robots()
    build_pwa()
    minify_large_json()


if __name__ == "__main__":
    main()
