/* ==========================================================================
   Guru Kula Desam — Persistent Cross-Page Music Player & Soft PJAX Router
   Keeps YouTube Music Art-Tracks & Google Drive Audio playing uninterrupted
   when the visitor navigates across pages on gurukuladesam.org.
   ========================================================================== */
(function () {
  "use strict";

  const STORE_KEY = "gkd_persistent_music_v1";
  let state = {
    active: false,
    expanded: false,
    kind: "release", // release | drive
    album: null,
    trackIndex: 0,
    playFullAlbum: false,
  };

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function bi(en, ta, hi, te) {
    if (window.VWA_BI) return window.VWA_BI(en, ta, hi, te);
    const rt = window.__GKD_I18N__ && window.__GKD_I18N__[en];
    return `<span class="t-en">${en}</span><span class="t-ta">${ta}</span><span class="t-hi">${hi || (rt && rt.hi) || en}</span><span class="t-te">${te || (rt && rt.te) || en}</span>`;
  }

  function saveState() {
    try {
      if (!state.active || !state.album) {
        sessionStorage.removeItem(STORE_KEY);
        return;
      }
      // Save compact payload (capped tracks list so sessionStorage stays light)
      const compactAlbum = {
        id: state.album.id,
        title: state.album.title,
        title_en: state.album.title_en,
        title_ta: state.album.title_ta,
        cover: state.album.cover,
        ytm_url: state.album.ytm_url,
        tracks: (state.album.tracks || []).slice(0, 150),
      };
      sessionStorage.setItem(
        STORE_KEY,
        JSON.stringify({
          active: state.active,
          expanded: state.expanded,
          kind: state.kind,
          album: compactAlbum,
          trackIndex: state.trackIndex,
          playFullAlbum: state.playFullAlbum,
        })
      );
    } catch {}
  }

  function loadState() {
    try {
      const raw = sessionStorage.getItem(STORE_KEY);
      if (!raw) return;
      const parsed = JSON.parse(raw);
      if (parsed && parsed.active && parsed.album) {
        state = { ...state, ...parsed };
      }
    } catch {}
  }

  function getCurrentTrack() {
    if (!state.album || !state.album.tracks || !state.album.tracks.length) return null;
    return state.album.tracks[state.trackIndex] || state.album.tracks[0];
  }

  function buildIframeSrc(autoplay) {
    const cur = getCurrentTrack();
    if (!cur) return "";
    if (state.kind === "drive") {
      return cur.drive_preview || "";
    }
    const ap = autoplay ? 1 : 0;
    if (state.playFullAlbum && state.album && state.album.id) {
      return `https://www.youtube.com/embed/videoseries?list=${encodeURIComponent(state.album.id)}&autoplay=${ap}&rel=0`;
    }
    return `https://www.youtube.com/embed/${encodeURIComponent(cur.yt_id)}?autoplay=${ap}&rel=0`;
  }

  function ensureDockEl() {
    let dock = document.getElementById("gkdGlobalMusicBar");
    if (!dock) {
      dock = document.createElement("aside");
      dock.id = "gkdGlobalMusicBar";
      dock.className = "gkd-global-music-dock no-print";
      dock.setAttribute("aria-label", "Persistent Music Player");
      document.body.appendChild(dock);
    }
    return dock;
  }

  function renderDock(autoplay) {
    const existing = document.getElementById("gkdGlobalMusicBar");
    if (!state.active || !state.album) {
      if (existing) existing.remove();
      document.body.classList.remove("gkd-has-music-dock");
      return;
    }

    const cur = getCurrentTrack();
    if (!cur) return;
    const dock = ensureDockEl();
    document.body.classList.add("gkd-has-music-dock");
    dock.classList.toggle("expanded", Boolean(state.expanded));

    const tracks = state.album.tracks || [];
    const src = buildIframeSrc(autoplay);
    const albTitle = state.album.title_en
      ? bi(esc(state.album.title_en), esc(state.album.title_ta || state.album.title_en))
      : esc(state.album.title || "Music");

    // Preserve existing iframe if src hasn't changed (prevents audio hiccup on expand/collapse!)
    const prevFrame = dock.querySelector("iframe");
    const sameTrack = prevFrame && prevFrame.dataset.trackKey === `${state.kind}:${cur.yt_id || cur.drive_id}:${state.playFullAlbum}`;

    if (sameTrack) {
      const expBtn = dock.querySelector("#gkdMusExpand");
      if (expBtn) expBtn.textContent = state.expanded ? "▾" : "▴";
      return;
    }

    const rootRel = (window.VWA_ROOT || ".").replace(/\/$/, "");
    dock.innerHTML = `
      <div class="gkd-gm-top">
        <div class="gkd-gm-player-box ${state.kind === "drive" ? "is-drive" : ""}">
          <iframe
            data-track-key="${esc(`${state.kind}:${cur.yt_id || cur.drive_id}:${state.playFullAlbum}`)}"
            src="${esc(src)}"
            title="${esc(cur.title)}"
            referrerpolicy="strict-origin-when-cross-origin"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
          ></iframe>
        </div>
        <div class="gkd-gm-meta">
          <div class="gkd-gm-kicker">♪ ${bi("Now Playing", "இப்போது ஒலிக்கிறது")} · ${state.trackIndex + 1}/${tracks.length}</div>
          <div class="gkd-gm-title" title="${esc(cur.title)}">${esc(cur.title)}</div>
          <div class="gkd-gm-album">${albTitle}</div>
          <div class="gkd-gm-controls">
            <button type="button" class="gkd-gm-btn" id="gkdMusPrev" ${state.trackIndex <= 0 ? "disabled" : ""} title="Previous">⏮</button>
            <button type="button" class="gkd-gm-btn" id="gkdMusNext" ${state.trackIndex >= tracks.length - 1 ? "disabled" : ""} title="Next">⏭</button>
            <button type="button" class="gkd-gm-btn" id="gkdMusExpand" title="Expand / Compact">${state.expanded ? "▾" : "▴"}</button>
            <a class="gkd-gm-btn" href="${rootRel}/audio/" title="Open Music Sanctuary">♫</a>
            <button type="button" class="gkd-gm-btn gkd-gm-close" id="gkdMusClose" title="Stop & Close">✕</button>
          </div>
        </div>
      </div>
    `;

    dock.querySelector("#gkdMusPrev")?.addEventListener("click", () => {
      if (state.trackIndex > 0) {
        state.trackIndex--;
        state.playFullAlbum = false;
        saveState();
        renderDock(true);
        window.dispatchEvent(new CustomEvent("gkd:music-changed", { detail: { ...state } }));
      }
    });
    dock.querySelector("#gkdMusNext")?.addEventListener("click", () => {
      if (state.trackIndex < tracks.length - 1) {
        state.trackIndex++;
        state.playFullAlbum = false;
        saveState();
        renderDock(true);
        window.dispatchEvent(new CustomEvent("gkd:music-changed", { detail: { ...state } }));
      }
    });
    dock.querySelector("#gkdMusExpand")?.addEventListener("click", () => {
      state.expanded = !state.expanded;
      saveState();
      renderDock(false);
    });
    dock.querySelector("#gkdMusClose")?.addEventListener("click", () => {
      state.active = false;
      saveState();
      renderDock(false);
      window.dispatchEvent(new CustomEvent("gkd:music-changed", { detail: { ...state } }));
    });
  }

  /* ========================================================================
     Soft Client-Side PJAX Navigation (keeps #gkdGlobalMusicBar playing 100%
     uninterrupted when navigating between pages while Music is active!)
     ======================================================================== */
  function shouldInterceptLink(a) {
    if (!state.active) return false;
    if (!a || !a.href) return false;
    if (a.target && a.target !== "_self") return false;
    if (a.hasAttribute("download")) return false;
    const rawHref = a.getAttribute("href") || "";
    if (!rawHref || rawHref.startsWith("#") || rawHref.startsWith("mailto:") || rawHref.startsWith("tel:") || rawHref.startsWith("javascript:")) return false;
    let url;
    try { url = new URL(a.href, location.href); } catch { return false; }
    if (url.origin !== location.origin) return false;
    // Let heavy bespoke full-viewport workspaces (/reader/, /pdf/, /my-learning/) do normal load (sessionStorage restores the dock!)
    if (/\/(reader|pdf|my-learning)(\/|$)/i.test(url.pathname)) return false;
    return true;
  }

  function loadScriptOnce(src) {
    return new Promise((resolve) => {
      const abs = new URL(src, location.href).href;
      const existing = Array.from(document.scripts).find((s) => s.src === abs);
      if (existing) {
        // Re-load dynamic module script cleanly by cloning so IIFE re-runs on the new <main>
        const clone = document.createElement("script");
        clone.src = abs + (abs.includes("?") ? "&" : "?") + "_r=" + Date.now();
        clone.onload = resolve;
        clone.onerror = resolve;
        document.body.appendChild(clone);
        return;
      }
      const s = document.createElement("script");
      s.src = abs;
      s.onload = resolve;
      s.onerror = resolve;
      document.body.appendChild(s);
    });
  }

  async function softNavigate(targetUrl, pushHistory) {
    try {
      const res = await fetch(targetUrl, { credentials: "same-origin" });
      if (!res.ok) { location.href = targetUrl; return; }
      const html = await res.text();
      const doc = new DOMParser().parseFromString(html, "text/html");
      const newMain = doc.querySelector("main");
      const curMain = document.querySelector("main");
      if (!newMain || !curMain) { location.href = targetUrl; return; }

      // Update VWA_ROOT from target document script
      const rootMatch = html.match(/window\.VWA_ROOT\s*=\s*"([^"]+)"/);
      if (rootMatch) window.VWA_ROOT = rootMatch[1];

      // Update header nav links & active state (so relative links stay valid at new depth!)
      const newHeader = doc.querySelector("header.vwa-header");
      const curHeader = document.querySelector("header.vwa-header");
      if (newHeader && curHeader) {
        curHeader.innerHTML = newHeader.innerHTML;
      }

      // Swap <main> & <footer> without touching #gkdGlobalMusicBar!
      curMain.innerHTML = newMain.innerHTML;
      const newFooter = doc.querySelector("footer.vwa-footer");
      const curFooter = document.querySelector("footer.vwa-footer");
      if (newFooter && curFooter) curFooter.innerHTML = newFooter.innerHTML;

      // Update title & URL
      document.title = doc.title || document.title;
      document.documentElement.dataset.baseTitle = doc.title || "";
      if (pushHistory) history.pushState({ pjax: true, url: targetUrl }, "", targetUrl);
      window.scrollTo({ top: 0, behavior: "instant" });

      // Re-bind global editorial.js handlers (menu, lang switcher, filters, video posters)
      if (typeof window.VWA_REINIT === "function") window.VWA_REINIT();

      // Re-run any page-specific scripts (media-vault.js, school-os.js, counseling-reader.js)
      const targetScripts = Array.from(doc.querySelectorAll("script[src]"))
        .map((s) => s.getAttribute("src"))
        .filter((src) => src && !src.includes("editorial.js") && !src.includes("persistent-music.js") && !src.includes("gkd-ai-assistant.js"));

      for (const src of targetScripts) {
        const resolved = new URL(src, targetUrl).href;
        await loadScriptOnce(resolved);
      }

      // Re-sync Music dock home link & active language
      window.dispatchEvent(new CustomEvent("vwa:page-swapped", { detail: { url: targetUrl } }));
    } catch {
      location.href = targetUrl;
    }
  }

  document.addEventListener("click", (ev) => {
    if (ev.defaultPrevented || ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    const a = ev.target && ev.target.closest ? ev.target.closest("a[href]") : null;
    if (!shouldInterceptLink(a)) return;
    ev.preventDefault();
    softNavigate(a.href, true);
  });

  window.addEventListener("popstate", () => {
    if (state.active) {
      softNavigate(location.href, false);
    }
  });

  // Public API used by /audio/ (Music Sanctuary)
  window.GkdMusicPlayer = {
    play(album, trackIndex, kind, playFullAlbum) {
      state.active = true;
      state.album = album;
      state.trackIndex = Number(trackIndex) || 0;
      state.kind = kind || "release";
      state.playFullAlbum = Boolean(playFullAlbum);
      state.expanded = true;
      saveState();
      renderDock(true);
      window.dispatchEvent(new CustomEvent("gkd:music-changed", { detail: { ...state } }));
    },
    stop() {
      state.active = false;
      saveState();
      renderDock(false);
    },
    getState() {
      return { ...state };
    },
    isActive() {
      return Boolean(state.active);
    },
  };

  function boot() {
    loadState();
    if (state.active && state.album) {
      renderDock(false);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
