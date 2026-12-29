/* ==========================================================================
   Guru Kula Desam — Vedic Wisdom Institute
   v8.0 Neo-Vedic Videos & Audio Sanctuary Engine (Google Drive + YouTube Dual Player)
   Powers:
     - /videos/ (#vwaVideosApp): Episode Series, Playlists, Full Episode Lists & Theater
     - /audio/  (#vwaAudioApp):  Devotional Songs, Chants, Podcasts & Drive Audio Vault
   ========================================================================== */
(function () {
  "use strict";

  const ROOT = (window.VWA_ROOT || "..").replace(/\/$/, "");
  const DATA_URL = `${ROOT}/data/media_vault.json?v=8.4`;

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function isTa() {
    return document.documentElement.dataset.lang === "ta";
  }

  function bi(en, ta, hi, te) {
    if (window.VWA_BI) return window.VWA_BI(en, ta, hi, te);
    const rt = window.__GKD_I18N__ && window.__GKD_I18N__[en];
    return `<span class="t-en">${en}</span><span class="t-ta">${ta}</span><span class="t-hi">${hi || (rt && rt.hi) || en}</span><span class="t-te">${te || (rt && rt.te) || en}</span>`;
  }

  function fmtDur(sec) {
    if (!sec || sec <= 0) return "";
    const h = Math.floor(sec / 3600);
    const m = Math.floor((sec % 3600) / 60);
    const s = sec % 60;
    if (h > 0) return `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
    return `${m}:${String(s).padStart(2, "0")}`;
  }

  function fmtMins(mins) {
    if (!mins) return "";
    if (mins >= 60) {
      const h = Math.floor(mins / 60);
      const m = mins % 60;
      return m ? `${h}h ${m}m` : `${h}h`;
    }
    return `${mins}m`;
  }

  function resolvePoster(p) {
    if (!p) return `${ROOT}/assets/logo.png`;
    if (p.startsWith("http")) return p;
    return `${ROOT}/${p.replace(/^\/+/, "")}`;
  }

  function channelBadge(key) {
    if (key === "gkd") return { en: "@guru-kula-desam", ta: "குரு குல தேசம்", color: "#B83814" };
    if (key === "karmicgenie") return { en: "@karmicgenie", ta: "கார்மிக் ஜீனி", color: "#6D28D9" };
    if (key === "influenzian") return { en: "@influenzian", ta: "இன்ஃப்ளூயன்சியன்", color: "#0F6E52" };
    return { en: "Google Drive", ta: "கூகுள் டிரைவ்", color: "#8A6214" };
  }

  /* ========================================================================
     1. VIDEOS PORTAL (/videos/)
     ======================================================================== */
  function initVideos(vault) {
    const mount = document.getElementById("vwaVideosApp");
    if (!mount) return;

    const EXCLUDED_PL_RE = /chess|magnus|gukesh|sindarov|tax\s*filing|epfo|nifty|sip\b|insurance|upi\s*safety|cyber\s*fraud|banking|aadhaar|passport|gov\s*portals|home\s*loan|consumer\s*rights|salary\s*guide|career\s*capital|vedic\s*money|operating\s*manual/i;
    const playlists = (vault.playlists || []).filter(
      (p) => p.in_videos && p.channel !== "influenzian" && p.category !== "operating_manuals" && !EXCLUDED_PL_RE.test(String(p.title || ""))
    );
    const driveVideoAlbums = (vault.drive_video_albums || []).filter(
      (a) => !EXCLUDED_PL_RE.test(String(a.title || "")) && !/influenzian/i.test(String(a.folder || a.title || ""))
    );
    const filteredUniqueCount = new Set(playlists.flatMap((pl) => (pl.items || []).map((i) => i.yt_id).filter(Boolean))).size;
    const statsEl = document.getElementById("vwaMediaHeroStats");
    if (statsEl && vault.stats) {
      statsEl.innerHTML = `
        <div><strong>${playlists.length}</strong>${bi("Series & Playlists", "தொடர்கள் & தொகுப்புகள்")}</div>
        <div><strong>${filteredUniqueCount.toLocaleString()}+</strong>${bi("Videos & Songs", "காணொளிகள் & பாடல்கள்")}</div>
        <div><strong>2</strong>${bi("Official Channels", "அதிகாரப்பூர்வ அலைவரிசைகள்")}</div>
        <div><strong>${vault.stats.drive_master_videos + vault.stats.drive_master_audios}</strong>${bi("Google Drive Masters", "Google Drive காப்பகம்")}</div>
      `;
    }

    // Flatten all unique videos with playlist context for Full Directory view
    const allVideos = [];
    const seen = new Set();
    playlists.forEach((pl) => {
      (pl.items || []).forEach((it) => {
        if (seen.has(it.yt_id)) return;
        seen.add(it.yt_id);
        allVideos.push({
          ...it,
          channel: pl.channel,
          category: pl.category,
          cat_en: pl.cat_en,
          cat_ta: pl.cat_ta,
          playlist_id: pl.id,
          playlist_title: pl.title,
        });
      });
    });

    const state = {
      channel: "gkd", // Tamil flagship default
      category: "all",
      view: "series", // series | all
      query: "",
      page: 1,
      perPage: 24,
      activePlaylist: null,
      activeIndex: 0,
      playerMode: "auto", // auto | drive | youtube | yt_playlist
      epSearch: "",
    };

    // Deep link support (?list=...&v=...&ch=...)
    const qs = new URLSearchParams(location.search);
    if (qs.get("ch") && ["all", "gkd", "karmicgenie"].includes(qs.get("ch"))) {
      state.channel = qs.get("ch");
    }
    if (qs.get("list")) {
      const found = playlists.find((p) => p.id === qs.get("list"));
      if (found) {
        state.channel = found.channel;
        state.activePlaylist = found;
        const vidQ = qs.get("v");
        if (vidQ) {
          const idx = found.items.findIndex((i) => i.yt_id === vidQ);
          state.activeIndex = idx >= 0 ? idx : 0;
        }
      }
    }

    const CAT_PILLS = [
      { id: "all", en: "All Series", ta: "அனைத்துத் தொடர்கள்" },
      { id: "thala_varalaru", en: "Temple Histories", ta: "கோயில் தல வரலாறு" },
      { id: "tamil_series", en: "Tamil Purana & Dharma Series", ta: "தமிழ் புராணத் தொடர்கள்" },
      { id: "devotional_songs", en: "Devotional Songs", ta: "பக்திப் பாடல்கள்" },
      { id: "thirukkural", en: "Thirukkural", ta: "திருக்குறள்" },
      { id: "karmic_series", en: "Karmic Genie & Counseling", ta: "கார்மிக் ஜீனி & ஆலோசனை" },
      { id: "meditation_audio", en: "Meditation & ASMR", ta: "தியானம் & அமைதி" },
      { id: "shorts", en: "Shorts", ta: "குறுங்காட்சிகள்" },
    ];

    function filteredPlaylists() {
      const q = state.query.trim().toLowerCase();
      return playlists.filter((pl) => {
        if (state.channel !== "all" && pl.channel !== state.channel) return false;
        if (state.category !== "all" && pl.category !== state.category) return false;
        if (!q) return true;
        if (pl.title.toLowerCase().includes(q)) return true;
        return (pl.items || []).some((it) => it.title.toLowerCase().includes(q));
      });
    }

    function filteredAllVideos() {
      const q = state.query.trim().toLowerCase();
      return allVideos.filter((v) => {
        if (state.channel !== "all" && v.channel !== state.channel) return false;
        if (state.category !== "all" && v.category !== state.category) return false;
        if (!q) return true;
        return (
          v.title.toLowerCase().includes(q) ||
          v.playlist_title.toLowerCase().includes(q)
        );
      });
    }

    function renderTheater() {
      const pl = state.activePlaylist;
      if (!pl) return "";
      const isDriveAlb = Boolean(pl.videos);
      const items = isDriveAlb ? (pl.videos || []) : (pl.items || []);
      const cur = items[state.activeIndex] || items[0];
      if (!cur) return "";

      const hasDrive = Boolean(cur.drive_preview);
      let mode = isDriveAlb ? "drive" : state.playerMode;
      if (mode === "auto") mode = hasDrive ? "drive" : "youtube";
      if (mode === "drive" && !hasDrive) mode = "youtube";

      let iframeSrc = "";
      if (mode === "drive") {
        iframeSrc = cur.drive_preview;
      } else if (mode === "yt_playlist") {
        iframeSrc = `https://www.youtube.com/embed/videoseries?list=${encodeURIComponent(pl.id)}&rel=0&modestbranding=1`;
      } else {
        iframeSrc = `https://www.youtube.com/embed/${encodeURIComponent(cur.yt_id)}?list=${encodeURIComponent(pl.id)}&rel=0&modestbranding=1`;
      }
      const isEmbedDisabled = mode !== "drive" && cur.embeddable === false && cur.yt_id;
      const ytDirectUrl = cur.yt_id ? `https://www.youtube.com/watch?v=${encodeURIComponent(cur.yt_id)}` : (pl.yt_playlist_url || "");
      const thumbPoster = cur.thumb || (cur.yt_id ? `https://i.ytimg.com/vi/${encodeURIComponent(cur.yt_id)}/hqdefault.jpg` : "");

      const epQ = state.epSearch.trim().toLowerCase();
      const visibleItems = items
        .map((it, idx) => ({ it, idx }))
        .filter(({ it }) => !epQ || it.title.toLowerCase().includes(epQ));

      const ch = isDriveAlb ? channelBadge("drive") : channelBadge(pl.channel);

      return `
        <div class="vwa-theater-box" id="vwaTheaterBox">
          <div class="vwa-theater-top">
            <div>
              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px;">
                <span class="vwa-media-chip" style="background:${ch.color};color:#FFF;">${bi(ch.en, ch.ta)}</span>
                <span class="vwa-media-chip" style="background:rgba(212,161,62,0.16);color:#D4A13E;border:1px solid rgba(212,161,62,0.45);">${isDriveAlb ? esc(pl.folder || "Google Drive Master") : bi(pl.cat_en, pl.cat_ta)} · ${items.length} ${bi("Episodes", "அத்தியாயங்கள்")}</span>
              </div>
              <h2 class="vwa-theater-title">${esc(pl.title)}</h2>
            </div>
            <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="vwaCloseTheater" style="color:#FFF !important;border-color:rgba(212,161,62,0.5) !important;">✕ ${bi("Close Theater", "மூடுக")}</button>
          </div>

          <div class="vwa-theater-grid">
            <div class="vwa-theater-stage">
              <div class="vwa-theater-frame">
                ${isEmbedDisabled
                  ? `<div style="position:relative;width:100%;height:100%;display:flex;align-items:center;justify-content:center;background:#070B14;overflow:hidden;">
                       <img src="${esc(thumbPoster)}" alt="${esc(cur.title)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0.42;filter:blur(2px) scale(1.03);">
                       <div style="position:relative;z-index:2;text-align:center;padding:24px;max-width:440px;">
                         <div style="font-size:0.74rem;font-weight:800;letter-spacing:0.08em;text-transform:uppercase;color:#FDE68A;margin-bottom:8px;">Official YouTube Stream</div>
                         <div style="font-size:1.1rem;font-weight:700;color:#FFF;margin-bottom:16px;line-height:1.35;">${esc(cur.title)}</div>
                         <a class="vwa-btn vwa-btn-crimson" href="${esc(ytDirectUrl)}" target="_blank" rel="noopener">▶ ${bi("Watch on YouTube ↗", "YouTube-இல் காண்க ↗")}</a>
                       </div>
                     </div>`
                  : `<iframe src="${iframeSrc}" title="${esc(cur.title)}" referrerpolicy="strict-origin-when-cross-origin" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen></iframe>`}
              </div>
              <div class="vwa-theater-meta">
                <div>
                  <div class="vwa-theater-ep-num">${bi(`Episode ${state.activeIndex + 1} of ${items.length}`, `அத்தியாயம் ${state.activeIndex + 1} / ${items.length}`)}${cur.duration_s ? ` · ${fmtDur(cur.duration_s)}` : cur.size_mb ? ` · ${cur.size_mb} MB` : ""}</div>
                  <h3 class="vwa-theater-ep-title">${esc(cur.title)}</h3>
                </div>
                <div class="vwa-theater-controls">
                  <button type="button" class="vwa-btn vwa-btn-sm vwa-btn-outline" id="vwaPrevEp" ${state.activeIndex <= 0 ? "disabled" : ""} style="color:#FFF !important;border-color:#2B3A4D !important;">← ${bi("Prev", "முந்தைய")}</button>
                  <button type="button" class="vwa-btn vwa-btn-sm vwa-btn-crimson" id="vwaNextEp" ${state.activeIndex >= items.length - 1 ? "disabled" : ""}>${bi("Next", "அடுத்தது")} →</button>
                </div>
              </div>
              <div class="vwa-player-source-bar">
                <span style="font-size:0.75rem;color:#94A3B8;font-weight:600;">${bi("Playback Source:", "இயக்க மூலம்:")}</span>
                ${hasDrive ? `<button type="button" class="vwa-src-pill ${mode === "drive" ? "active" : ""}" data-player-mode="drive">Google Drive (${bi("Direct Stream", "நேரடி ஒளிபரப்பு")})</button>` : ""}
                ${!isDriveAlb ? `<button type="button" class="vwa-src-pill ${mode === "youtube" ? "active" : ""}" data-player-mode="youtube">${bi("Fast Stream (Episode)", "வேக இயக்கம்")}</button>` : ""}
                ${!isDriveAlb ? `<button type="button" class="vwa-src-pill ${mode === "yt_playlist" ? "active" : ""}" data-player-mode="yt_playlist">${bi("Auto-Play Full Series", "தொடர் முழுதும் இயக்கு")}</button>` : ""}
                ${hasDrive ? `<a class="vwa-src-pill" href="${esc(cur.drive_preview)}" target="_blank" rel="noopener">Open in Drive ↗</a>` : `<a class="vwa-src-pill" href="${esc(pl.yt_playlist_url)}" target="_blank" rel="noopener">${bi("Watch on YouTube ↗", "YouTube-இல் காண்க ↗")}</a>`}
              </div>
            </div>

            <div class="vwa-episode-rail">
              <div class="vwa-rail-head">
                <strong>${bi(`Full Episode List (${items.length})`, `முழு அத்தியாயப் பட்டியல் (${items.length})`)}</strong>
                <input type="search" id="vwaEpFilter" class="vwa-rail-search" value="${esc(state.epSearch)}" placeholder="${isTa() ? "அத்தியாயம் தேடுக..." : "Filter episodes..."}">
              </div>
              <div class="vwa-rail-list">
                ${visibleItems
                  .map(
                    ({ it, idx }) => `
                  <button type="button" class="vwa-rail-item ${idx === state.activeIndex ? "active" : ""}" data-ep-idx="${idx}">
                    <span class="vwa-rail-num">${String(idx + 1).padStart(2, "0")}</span>
                    ${it.thumb ? `<img src="${esc(it.thumb)}" alt="" loading="lazy">` : ""}
                    <span class="vwa-rail-info">
                      <span class="vwa-rail-title">${esc(it.title)}</span>
                      <span class="vwa-rail-sub">
                        ${it.duration_s ? fmtDur(it.duration_s) : it.size_mb ? `${it.size_mb} MB` : ""}
                        ${it.drive_preview ? '<span class="vwa-drive-tag">Drive</span>' : ""}
                      </span>
                    </span>
                  </button>`
                  )
                  .join("")}
              </div>
            </div>
          </div>
        </div>
      `;
    }

    function render() {
      const fPlaylists = filteredPlaylists();
      const fVideos = filteredAllVideos();
      const totalPages = Math.max(1, Math.ceil(fVideos.length / state.perPage));
      if (state.page > totalPages) state.page = 1;
      const pageSlice = fVideos.slice((state.page - 1) * state.perPage, state.page * state.perPage);

      const channelTabs = [
        { key: "gkd", en: "Guru Kula Desam (Tamil)", ta: "குரு குல தேசம் (தமிழ்)", count: playlists.filter((p) => p.channel === "gkd").length },
        { key: "karmicgenie", en: "Karmic Genie", ta: "கார்மிக் ஜீனி", count: playlists.filter((p) => p.channel === "karmicgenie").length },
        { key: "all", en: "All Channels", ta: "அனைத்து அலைவரிசைகள்", count: playlists.length },
      ];

      mount.innerHTML = `
        ${renderTheater()}

        <div class="vwa-media-toolbar">
          <div class="vwa-channel-tabs" role="tablist">
            ${channelTabs
              .map(
                (t) => `<button type="button" class="vwa-ch-tab ${state.channel === t.key ? "active" : ""}" data-ch-tab="${t.key}">
                  ${bi(t.en, t.ta)} <span class="vwa-ch-cnt">${t.count}</span>
                </button>`
              )
              .join("")}
          </div>
          <div class="vwa-view-toggle">
            <button type="button" class="vwa-pill ${state.view === "series" ? "active" : ""}" data-view-mode="series">${bi(`Series & Playlists (${fPlaylists.length})`, `தொடர்கள் & தொகுப்புகள் (${fPlaylists.length})`)}</button>
            <button type="button" class="vwa-pill ${state.view === "drive" ? "active" : ""}" data-view-mode="drive">${bi(`Google Drive Vault (${driveVideoAlbums.length})`, `Google Drive காப்பகம் (${driveVideoAlbums.length})`)}</button>
            <button type="button" class="vwa-pill ${state.view === "all" ? "active" : ""}" data-view-mode="all">${bi(`Full Video List (${fVideos.length})`, `முழு காணொளிப் பட்டியல் (${fVideos.length})`)}</button>
          </div>
        </div>

        <div class="vwa-filter-bar" style="margin-bottom:24px;">
          <div class="vwa-pills">
            ${CAT_PILLS.map((c) => {
              const cnt = playlists.filter((p) => (state.channel === "all" || p.channel === state.channel) && (c.id === "all" || p.category === c.id)).length;
              if (c.id !== "all" && cnt === 0) return "";
              return `<button type="button" class="vwa-pill ${state.category === c.id ? "active" : ""}" data-cat-pick="${c.id}">${bi(c.en, c.ta)} (${cnt})</button>`;
            }).join("")}
          </div>
          <input id="vwaMediaSearch" class="vwa-search" type="search" value="${esc(state.query)}" placeholder="${isTa() ? "தொடர், பாடல் அல்லது கோயில் தேடுக..." : "Search series, song, temple or topic..."}">
        </div>

        ${
          state.view === "drive"
            ? `<div class="vwa-series-grid">
                ${driveVideoAlbums
                  .filter((a) => !state.query.trim() || a.title.toLowerCase().includes(state.query.trim().toLowerCase()) || (a.videos || []).some((v) => v.title.toLowerCase().includes(state.query.trim().toLowerCase())))
                  .map((alb) => {
                    const isOpen = state.activePlaylist && state.activePlaylist.id === alb.id;
                    return `
                      <article class="vwa-series-card ${isOpen ? "active" : ""}" data-open-drive-vid="${esc(alb.id)}">
                        <div class="vwa-series-body" style="padding:22px;">
                          <div class="vwa-series-kicker"><span style="color:#0F6E52;font-weight:700;">Google Drive Host</span><span>${alb.count} ${bi("Videos", "காணொளிகள்")}</span></div>
                          <h3 class="vwa-series-title" style="margin-top:6px;">${esc(alb.title)}</h3>
                          <div class="vwa-series-preview-eps">
                            ${(alb.videos || []).slice(0, 3).map((v, i) => `<div class="vwa-mini-ep"><span>${i + 1}.</span> ${esc(v.title)}</div>`).join("")}
                          </div>
                          <div class="vwa-series-foot"><span class="vwa-open-arrow">${bi("Play Direct from Google Drive →", "Google Drive-இல் காண்க →")}</span></div>
                        </div>
                      </article>`;
                  })
                  .join("")}
              </div>`
            : state.view === "series"
            ? fPlaylists.length
              ? `<div class="vwa-series-grid">
                  ${fPlaylists
                    .map((pl) => {
                      const ch = channelBadge(pl.channel);
                      const isOpen = state.activePlaylist && state.activePlaylist.id === pl.id;
                      return `
                        <article class="vwa-series-card ${isOpen ? "active" : ""}" data-open-pl="${esc(pl.id)}">
                          <div class="vwa-series-poster">
                            <img src="${esc(resolvePoster(pl.poster))}" alt="${esc(pl.title)}" loading="lazy">
                            <span class="vwa-series-count">${pl.count} ${bi("Episodes", "அத்தியாயம்")}</span>
                            ${pl.total_minutes ? `<span class="vwa-series-dur">${fmtMins(pl.total_minutes)}</span>` : ""}
                          </div>
                          <div class="vwa-series-body">
                            <div class="vwa-series-kicker">
                              <span style="color:${ch.color};font-weight:700;">${bi(ch.en, ch.ta)}</span>
                              <span>${bi(pl.cat_en, pl.cat_ta)}</span>
                            </div>
                            <h3 class="vwa-series-title">${esc(pl.title)}</h3>
                            <div class="vwa-series-preview-eps">
                              ${(pl.items || [])
                                .slice(0, 3)
                                .map((it, idx) => `<div class="vwa-mini-ep"><span>${idx + 1}.</span> ${esc(it.title)}</div>`)
                                .join("")}
                            </div>
                            <div class="vwa-series-foot">
                              <span class="vwa-open-arrow">${bi("Watch Full Series & List →", "தொடர் & முழுப் பட்டியல் →")}</span>
                            </div>
                          </div>
                        </article>`;
                    })
                    .join("")}
                </div>`
              : `<div class="vwa-empty-state">${bi("No matching series found. Try clearing filters.", "பொருத்தமான தொடர்கள் இல்லை.")}</div>`
            : `
              <div style="font-size:0.84rem;color:var(--ink-muted);margin-bottom:16px;">
                ${bi(`Showing ${pageSlice.length} of ${fVideos.length} videos (Page ${state.page}/${totalPages})`, `${fVideos.length} காணொளிகளில் ${pageSlice.length} காட்டப்படுகிறது (பக்கம் ${state.page}/${totalPages})`)}
              </div>
              <div class="vwa-video-grid">
                ${pageSlice
                  .map((v) => {
                    const ch = channelBadge(v.channel);
                    return `
                      <article class="vwa-vid-card" data-play-pl="${esc(v.playlist_id)}" data-play-yt="${esc(v.yt_id)}">
                        <div class="vwa-vid-thumb">
                          <img src="${esc(v.thumb)}" alt="${esc(v.title)}" loading="lazy">
                          ${v.duration_s ? `<span class="vwa-vid-dur">${fmtDur(v.duration_s)}</span>` : ""}
                          ${v.drive_preview ? `<span class="vwa-vid-drive-badge">Google Drive</span>` : ""}
                          <span class="vwa-vid-play-ico">▶</span>
                        </div>
                        <div class="vwa-vid-body">
                          <div class="vwa-vid-kicker"><span style="color:${ch.color};">${bi(ch.en, ch.ta)}</span> · ${esc(v.playlist_title)}</div>
                          <h3 class="vwa-vid-title">${esc(v.title)}</h3>
                        </div>
                      </article>`;
                  })
                  .join("")}
              </div>
              ${
                totalPages > 1
                  ? `<div class="vwa-pager-bar">
                      <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="vwaVidPrev" ${state.page <= 1 ? "disabled" : ""}>← ${bi("Previous", "முந்தைய")}</button>
                      <span style="font-size:0.85rem;color:var(--ink-muted);">${bi(`Page ${state.page} of ${totalPages}`, `பக்கம் ${state.page} / ${totalPages}`)}</span>
                      <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="vwaVidNext" ${state.page >= totalPages ? "disabled" : ""}>${bi("Next", "அடுத்தது")} →</button>
                    </div>`
                  : ""
              }
            `
        }
      `;

      // Bind handlers
      mount.querySelectorAll("[data-ch-tab]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.channel = btn.dataset.chTab;
          state.category = "all";
          state.page = 1;
          render();
        });
      });
      mount.querySelectorAll("[data-view-mode]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.view = btn.dataset.viewMode;
          state.page = 1;
          render();
        });
      });
      mount.querySelectorAll("[data-cat-pick]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.category = btn.dataset.catPick;
          state.page = 1;
          render();
        });
      });
      const searchInput = document.getElementById("vwaMediaSearch");
      if (searchInput) {
        searchInput.addEventListener("input", () => {
          state.query = searchInput.value;
          state.page = 1;
          render();
          const el = document.getElementById("vwaMediaSearch");
          if (el) { el.focus(); el.setSelectionRange(el.value.length, el.value.length); }
        });
      }
      mount.querySelectorAll("[data-open-pl]").forEach((card) => {
        card.addEventListener("click", () => {
          const found = playlists.find((p) => p.id === card.dataset.openPl);
          if (found) {
            state.activePlaylist = found;
            state.activeIndex = 0;
            state.epSearch = "";
            state.playerMode = "auto";
            render();
            const tb = document.getElementById("vwaTheaterBox");
            if (tb) tb.scrollIntoView({ behavior: "smooth", block: "start" });
          }
        });
      });
      mount.querySelectorAll("[data-open-drive-vid]").forEach((card) => {
        card.addEventListener("click", () => {
          const found = driveVideoAlbums.find((a) => a.id === card.dataset.openDriveVid);
          if (found) {
            state.activePlaylist = found;
            state.activeIndex = 0;
            state.epSearch = "";
            state.playerMode = "drive";
            render();
            const tb = document.getElementById("vwaTheaterBox");
            if (tb) tb.scrollIntoView({ behavior: "smooth", block: "start" });
          }
        });
      });
      mount.querySelectorAll("[data-play-pl]").forEach((card) => {
        card.addEventListener("click", () => {
          const found = playlists.find((p) => p.id === card.dataset.playPl);
          if (found) {
            state.activePlaylist = found;
            const idx = found.items.findIndex((i) => i.yt_id === card.dataset.playYt);
            state.activeIndex = idx >= 0 ? idx : 0;
            state.epSearch = "";
            state.playerMode = "auto";
            render();
            const tb = document.getElementById("vwaTheaterBox");
            if (tb) tb.scrollIntoView({ behavior: "smooth", block: "start" });
          }
        });
      });

      const closeBtn = document.getElementById("vwaCloseTheater");
      if (closeBtn) closeBtn.addEventListener("click", () => { state.activePlaylist = null; render(); });

      const prevEp = document.getElementById("vwaPrevEp");
      if (prevEp) prevEp.addEventListener("click", () => { if (state.activeIndex > 0) { state.activeIndex--; render(); } });

      const nextEp = document.getElementById("vwaNextEp");
      if (nextEp) nextEp.addEventListener("click", () => {
        const list = state.activePlaylist ? (state.activePlaylist.videos || state.activePlaylist.items || []) : [];
        if (state.activeIndex < list.length - 1) { state.activeIndex++; render(); }
      });

      mount.querySelectorAll("[data-player-mode]").forEach((btn) => {
        btn.addEventListener("click", () => { state.playerMode = btn.dataset.playerMode; render(); });
      });

      mount.querySelectorAll("[data-ep-idx]").forEach((btn) => {
        btn.addEventListener("click", () => { state.activeIndex = Number(btn.dataset.epIdx); render(); });
      });

      const epFilter = document.getElementById("vwaEpFilter");
      if (epFilter) {
        epFilter.addEventListener("input", () => {
          state.epSearch = epFilter.value;
          render();
          const el = document.getElementById("vwaEpFilter");
          if (el) { el.focus(); el.setSelectionRange(el.value.length, el.value.length); }
        });
      }

      const pPrev = document.getElementById("vwaVidPrev");
      if (pPrev) pPrev.addEventListener("click", () => { state.page--; render(); window.scrollTo({ top: 320, behavior: "smooth" }); });
      const pNext = document.getElementById("vwaVidNext");
      if (pNext) pNext.addEventListener("click", () => { state.page++; render(); window.scrollTo({ top: 320, behavior: "smooth" }); });
    }

    render();
    window.addEventListener("vwa:lang-changed", render);
  }

  /* ========================================================================
     2. AUDIO PORTAL (/audio/) — YouTube Music Official Releases (Square Album Art)
        + Google Drive Audio Masters (Zero Video Films!)
     ======================================================================== */
  function initAudio(vault) {
    const mount = document.getElementById("vwaAudioApp");
    if (!mount) return;

    const releases = vault.yt_music_releases || [];
    const driveAlbums = vault.drive_audio_albums || [];

    const devReleases = releases.filter((r) => r.group !== "thirukkural");
    const kuralReleases = releases.filter((r) => r.group === "thirukkural");

    const allReleaseTracks = [];
    const seenRelT = new Set();
    releases.forEach((rel) => {
      (rel.tracks || []).forEach((t, idx) => {
        if (seenRelT.has(t.yt_id)) return;
        seenRelT.add(t.yt_id);
        allReleaseTracks.push({
          ...t,
          album_id: rel.id,
          album_title: rel.title,
          album_cover: rel.cover,
          group: rel.group,
          track_idx: idx,
        });
      });
    });

    const totalDriveTracks = driveAlbums.reduce((acc, a) => acc + (a.tracks ? a.tracks.length : 0), 0);

    const statsEl = document.getElementById("vwaAudioHeroStats");
    if (statsEl) {
      statsEl.innerHTML = `
        <div><strong>${releases.length}</strong>${bi("YouTube Music Releases", "YouTube Music ஆல்பங்கள்")}</div>
        <div><strong>${allReleaseTracks.length.toLocaleString()}</strong>${bi("Published Audio Tracks", "வெளியிடப்பட்ட பாடல்கள்")}</div>
        <div><strong>${totalDriveTracks.toLocaleString()}</strong>${bi("Google Drive Audio Masters", "Google Drive ஆடியோ மாஸ்டர்")}</div>
        <div><strong>1:1 Art</strong>${bi("Album-Cover Audio Only", "ஆல்பம் அட்டை · ஒலி மட்டும்")}</div>
      `;
    }

    const state = {
      tab: "devotional", // devotional | thirukkural | all_tracks | drive
      query: "",
      page: 1,
      perPage: 36,
      activeAlbum: devReleases[0] || releases[0] || driveAlbums[0] || null,
      activeKind: (devReleases[0] || releases[0]) ? "release" : "drive",
      activeTrackIndex: 0,
      isPlaying: Boolean(devReleases[0] || releases[0]),
      playFullAlbum: false,
      trackSearch: "",
    };

    function renderAudioDeck() {
      if (!state.isPlaying || !state.activeAlbum) return "";
      // When the persistent global dock is actively playing, avoid rendering a duplicate playing iframe!
      if (window.GkdMusicPlayer && window.GkdMusicPlayer.isActive() && state.userTriggered) {
        const cur = (state.activeAlbum.tracks || [])[state.activeTrackIndex];
        return `
          <div class="vwa-audio-deck" id="vwaAudioDeck" style="padding:14px 20px;">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;">
              <div>
                <div class="vwa-audio-kicker">♪ ${bi("Playing in Persistent Music Dock — Keeps Playing Across Pages!", "தொடர் இசைப் பெட்டியில் ஒலிக்கிறது — பக்கங்களை மாற்றினாலும் இசை தொடரும்!")}</div>
                <div class="vwa-audio-now-title">${esc(cur ? cur.title : state.activeAlbum.title)}</div>
              </div>
              <span style="font-size:0.8rem;color:#D4A13E;font-weight:600;">↙ ${bi("Controls docked bottom-left", "கீழ்-இடது பெட்டியில் கட்டுப்பாடுகள்")}</span>
            </div>
          </div>`;
      }
      const album = state.activeAlbum;
      const tracks = album.tracks || [];
      const cur = tracks[state.activeTrackIndex] || tracks[0];
      if (!cur) return "";

      if (state.activeKind === "drive") {
        return `
          <div class="vwa-audio-deck" id="vwaAudioDeck">
            <div class="vwa-audio-deck-head">
              <div style="display:flex;align-items:center;gap:14px;min-width:0;">
                <div class="vwa-drive-album-ico" style="width:52px;height:52px;font-size:1.2rem;flex-shrink:0;">♪</div>
                <div style="min-width:0;">
                  <div class="vwa-audio-kicker">Google Drive Audio Master · ${bi(album.title_en || album.title, album.title_ta || album.title)} (${state.activeTrackIndex + 1}/${tracks.length})</div>
                  <div class="vwa-audio-now-title">${esc(cur.title)}</div>
                </div>
              </div>
              <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
                <button type="button" class="vwa-btn vwa-btn-sm vwa-btn-outline" id="vwaAudPrev" ${state.activeTrackIndex <= 0 ? "disabled" : ""} style="color:#FFF !important;border-color:#2B3A4D !important;">⏮ ${bi("Prev", "முந்தைய")}</button>
                <button type="button" class="vwa-btn vwa-btn-sm vwa-btn-crimson" id="vwaAudNext" ${state.activeTrackIndex >= tracks.length - 1 ? "disabled" : ""}>${bi("Next", "அடுத்தது")} ⏭</button>
                <a class="vwa-src-pill" href="${esc(cur.drive_download || cur.drive_preview)}" target="_blank" rel="noopener">⬇ ${bi("Download", "பதிவிறக்கம்")} (${esc(cur.ext || "MP3")})</a>
                <button type="button" class="vwa-btn vwa-btn-sm vwa-btn-outline" id="vwaAudClose" style="color:#FFF !important;border-color:#2B3A4D !important;">✕</button>
              </div>
            </div>
            <div class="vwa-drive-audio-frame">
              <iframe src="${esc(cur.drive_preview)}" title="${esc(cur.title)}" allow="autoplay"></iframe>
            </div>
          </div>
        `;
      }

      const embedSrc = state.playFullAlbum
        ? `https://www.youtube.com/embed/videoseries?list=${encodeURIComponent(album.id)}&autoplay=${state.userTriggered ? 1 : 0}&rel=0`
        : `https://www.youtube.com/embed/${encodeURIComponent(cur.yt_id)}?autoplay=${state.userTriggered ? 1 : 0}&rel=0`;

      return `
        <div class="vwa-audio-deck" id="vwaAudioDeck">
          <div class="vwa-audio-player-split">
            <div class="vwa-square-art-player">
              <iframe src="${embedSrc}" title="${esc(cur.title)}" referrerpolicy="strict-origin-when-cross-origin" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
            </div>
            <div class="vwa-audio-player-info">
              <div class="vwa-audio-kicker">♪ YouTube Music Release · ${esc(album.title)}</div>
              <h3 class="vwa-audio-now-title" style="font-size:1.3rem;margin:6px 0 8px;">${esc(cur.title)}</h3>
              <div style="font-size:0.84rem;color:#94A3B8;margin-bottom:16px;">
                ${bi(`Track ${state.activeTrackIndex + 1} of ${tracks.length}`, `பாடல் ${state.activeTrackIndex + 1} / ${tracks.length}`)}${cur.duration_s ? ` · ${fmtDur(cur.duration_s)}` : ""}
              </div>
              <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:14px;">
                <button type="button" class="vwa-btn vwa-btn-sm vwa-btn-outline" id="vwaAudPrev" ${state.activeTrackIndex <= 0 ? "disabled" : ""} style="color:#FFF !important;border-color:#2B3A4D !important;">⏮ ${bi("Prev Track", "முந்தைய பாடல்")}</button>
                <button type="button" class="vwa-btn vwa-btn-sm vwa-btn-crimson" id="vwaAudNext" ${state.activeTrackIndex >= tracks.length - 1 ? "disabled" : ""}>${bi("Next Track", "அடுத்த பாடல்")} ⏭</button>
                <button type="button" class="vwa-src-pill ${state.playFullAlbum ? "active" : ""}" id="vwaAudPlayAll">↻ ${bi("Play Full Album", "ஆல்பம் முழுதும்")}</button>
                <a class="vwa-src-pill" href="${esc(album.ytm_url || ("https://music.youtube.com/playlist?list=" + album.id))}" target="_blank" rel="noopener">YouTube Music ↗</a>
                <button type="button" class="vwa-btn vwa-btn-sm vwa-btn-outline" id="vwaAudClose" style="color:#FFF !important;border-color:#2B3A4D !important;">✕ ${bi("Close", "மூடுக")}</button>
              </div>
              <div style="font-size:0.78rem;color:#94A3B8;">
                ${bi("Official Art-Track Release (square album cover audio stream). Click any track below to switch immediately.", "அதிகாரப்பூர்வ YouTube Music ஆல்பம் வெளியீடு. கீழே உள்ள எந்தப் பாடலையும் தொட்டு உடனே கேட்கலாம்.")}
              </div>
            </div>
          </div>
        </div>
      `;
    }

    function renderActiveCollectionPanel() {
      if (!state.activeAlbum || state.tab === "all_tracks") return "";
      const album = state.activeAlbum;
      const isDrive = state.activeKind === "drive";
      const list = album.tracks || [];
      const q = state.trackSearch.trim().toLowerCase();
      const filtered = list
        .map((t, idx) => ({ t, idx }))
        .filter(({ t }) => !q || t.title.toLowerCase().includes(q) || (t.album || "").toLowerCase().includes(q));

      return `
        <div class="vwa-audio-detail-card" id="vwaAudioAlbumDetail">
          <div class="vwa-audio-detail-head">
            <div style="display:flex;align-items:center;gap:18px;flex-wrap:wrap;">
              ${!isDrive && album.cover ? `<img src="${esc(album.cover)}" alt="${esc(album.title)}" style="width:92px;height:92px;border-radius:12px;object-fit:cover;border:1.5px solid #D4A13E;box-shadow:0 8px 20px rgba(18,26,36,0.16);">` : `<div class="vwa-drive-album-ico">♪</div>`}
              <div>
                <div class="vwa-eyebrow" style="margin-bottom:4px;">${isDrive ? bi("Google Drive Audio Master Collection", "Google Drive ஆடியோ காப்பகம்") : bi("Official YouTube Music Album Release", "அதிகாரப்பூர்வ YouTube Music ஆல்பம்")}</div>
                <h2 class="vwa-h2" style="margin:0 0 4px;font-size:1.55rem !important;">${isDrive ? bi(esc(album.title_en || album.title), esc(album.title_ta || album.title)) : esc(album.title)}</h2>
                <div style="font-size:0.84rem;color:var(--ink-muted);">${list.length} ${bi("Tracks", "பாடல்கள்")}${album.total_minutes ? ` · ${fmtMins(album.total_minutes)}` : ""}</div>
              </div>
            </div>
            <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
              <button type="button" class="vwa-btn vwa-btn-crimson vwa-btn-sm" id="vwaPlayAlbumNow">▶ ${bi("Play Album Now", "ஆல்பம் இயக்கு")}</button>
              ${!isDrive && album.ytm_url ? `<a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="${esc(album.ytm_url)}" target="_blank" rel="noopener">YouTube Music ↗</a>` : ""}
              <input type="search" id="vwaAlbumTrackFilter" class="vwa-search" style="min-width:210px;" value="${esc(state.trackSearch)}" placeholder="${isTa() ? "பாடல் தேடுக..." : "Filter tracks..."}">
            </div>
          </div>

          <div class="vwa-track-table">
            ${filtered
              .slice(0, 150)
              .map(({ t, idx }) => {
                const isAct = state.isPlaying && state.activeAlbum && state.activeAlbum.id === album.id && state.activeTrackIndex === idx;
                return `
                  <div class="vwa-track-row ${isAct ? "active" : ""}" data-play-track="${idx}">
                    <span class="vwa-track-num">${isAct ? "♪" : String(idx + 1).padStart(2, "0")}</span>
                    ${!isDrive && t.thumb ? `<img src="${esc(t.thumb)}" alt="" style="width:44px;height:44px;border-radius:6px;object-fit:cover;" loading="lazy">` : ""}
                    <span class="vwa-track-title">
                      ${esc(t.title)}
                      ${t.album ? `<small style="display:block;color:var(--ink-muted);font-weight:500;">${esc(t.album)}</small>` : ""}
                    </span>
                    <span class="vwa-track-meta">
                      ${isDrive ? `<span class="vwa-drive-tag">${esc(t.ext || "AUDIO")}</span>` : ""}
                      ${t.size_mb ? `<span>${t.size_mb} MB</span>` : ""}
                      ${t.duration_s ? `<span>${fmtDur(t.duration_s)}</span>` : ""}
                    </span>
                    <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm">▶ ${bi("Listen", "கேள்")}</button>
                  </div>`;
              })
              .join("")}
            ${filtered.length > 150 ? `<div style="text-align:center;padding:12px;font-size:0.82rem;color:var(--ink-muted);">${bi(`Showing first 150 of ${filtered.length} tracks — use filter above to find any track.`, `${filtered.length} பாடல்களில் முதல் 150 காட்டப்படுகிறது.`)}</div>` : ""}
          </div>
        </div>
      `;
    }

    function renderReleaseGrid(list) {
      const q = state.query.trim().toLowerCase();
      const filtered = list.filter((r) => !q || r.title.toLowerCase().includes(q) || (r.tracks || []).some((t) => t.title.toLowerCase().includes(q)));
      if (!filtered.length) return `<div class="vwa-empty-state">${bi("No matching albums found.", "பொருத்தமான ஆல்பங்கள் இல்லை.")}</div>`;
      return `
        <div class="vwa-album-grid" style="margin-bottom:32px;">
          ${filtered
            .map((rel) => {
              const isOpen = state.activeAlbum && state.activeAlbum.id === rel.id;
              return `
                <article class="vwa-album-card ${isOpen ? "active" : ""}" data-open-rel="${esc(rel.id)}">
                  <div class="vwa-album-art">
                    <img src="${esc(rel.cover)}" alt="${esc(rel.title)}" loading="lazy">
                    <span class="vwa-series-count">♪ ${rel.count}</span>
                    <span class="vwa-album-play-fab" data-quick-play-rel="${esc(rel.id)}" title="Play Album">▶</span>
                  </div>
                  <div class="vwa-album-body">
                    <h3 class="vwa-album-title">${esc(rel.title)}</h3>
                    <div class="vwa-album-meta">${rel.count} ${bi("Tracks", "பாடல்கள்")}${rel.total_minutes ? ` · ${fmtMins(rel.total_minutes)}` : ""}</div>
                  </div>
                </article>`;
            })
            .join("")}
        </div>`;
    }

    function render() {
      const q = state.query.trim().toLowerCase();
      const fTr = allReleaseTracks.filter((t) => !q || t.title.toLowerCase().includes(q) || t.album_title.toLowerCase().includes(q));
      const totalPages = Math.max(1, Math.ceil(fTr.length / state.perPage));
      if (state.page > totalPages) state.page = 1;
      const slice = fTr.slice((state.page - 1) * state.perPage, state.page * state.perPage);

      mount.innerHTML = `
        ${renderAudioDeck()}

        <div class="vwa-media-toolbar">
          <div class="vwa-channel-tabs">
            <button type="button" class="vwa-ch-tab ${state.tab === "devotional" ? "active" : ""}" data-aud-tab="devotional">${bi("Devotional Albums", "பக்தி இசை ஆல்பங்கள்")} <span class="vwa-ch-cnt">${devReleases.length}</span></button>
            <button type="button" class="vwa-ch-tab ${state.tab === "thirukkural" ? "active" : ""}" data-aud-tab="thirukkural">${bi("Thirukkural Albums", "திருக்குறள் ஆல்பங்கள்")} <span class="vwa-ch-cnt">${kuralReleases.length}</span></button>
            <button type="button" class="vwa-ch-tab ${state.tab === "all_tracks" ? "active" : ""}" data-aud-tab="all_tracks">${bi("All Release Tracks", "முழுப் பாடல் பட்டியல்")} <span class="vwa-ch-cnt">${fTr.length}</span></button>
            <button type="button" class="vwa-ch-tab ${state.tab === "drive" ? "active" : ""}" data-aud-tab="drive">${bi("Google Drive Masters", "Google Drive காப்பகம்")} <span class="vwa-ch-cnt">${driveAlbums.length}</span></button>
          </div>
          <input id="vwaAudioSearch" class="vwa-search" type="search" value="${esc(state.query)}" placeholder="${isTa() ? "ஆல்பம், பாடல் அல்லது திருக்குறள் தேடுக..." : "Search album, song, or Thirukkural..."}">
        </div>

        ${
          state.tab === "devotional"
            ? `${renderReleaseGrid(devReleases)}${renderActiveCollectionPanel()}`
            : state.tab === "thirukkural"
              ? `${renderReleaseGrid(kuralReleases)}${renderActiveCollectionPanel()}`
              : state.tab === "drive"
                ? `
                  <div class="vwa-series-grid" style="margin-bottom:30px;">
                    ${driveAlbums
                      .map((alb) => {
                        const isOpen = state.activeAlbum && state.activeAlbum.id === alb.id;
                        return `
                          <article class="vwa-series-card ${isOpen ? "active" : ""}" data-open-drive-alb="${esc(alb.id)}">
                            <div class="vwa-series-body" style="padding:22px;">
                              <div class="vwa-series-kicker">
                                <span style="color:#0F6E52;font-weight:700;">♪ Google Drive Audio</span>
                                <span>${alb.count} ${bi("Tracks", "பாடல்கள்")}</span>
                              </div>
                              <h3 class="vwa-series-title" style="margin-top:6px;">${bi(esc(alb.title_en || alb.title), esc(alb.title_ta || alb.title))}</h3>
                              <div class="vwa-series-preview-eps">
                                ${(alb.tracks || []).slice(0, 3).map((t, i) => `<div class="vwa-mini-ep"><span>${i + 1}.</span> ${esc(t.title)}</div>`).join("")}
                              </div>
                              <div class="vwa-series-foot"><span class="vwa-open-arrow">${bi("Open Full Audio List →", "முழுப் பாடல் பட்டியல் →")}</span></div>
                            </div>
                          </article>`;
                      })
                      .join("")}
                  </div>
                  ${renderActiveCollectionPanel()}
                `
                : `
                  <div class="vwa-audio-detail-card">
                    <div class="vwa-track-table">
                      ${slice
                        .map(
                          (t, idx) => `
                        <div class="vwa-track-row" data-play-flat-rel="${esc(t.album_id)}" data-play-flat-idx="${t.track_idx}">
                          <span class="vwa-track-num">${String((state.page - 1) * state.perPage + idx + 1).padStart(3, "0")}</span>
                          <img src="${esc(t.thumb)}" alt="" style="width:44px;height:44px;border-radius:6px;object-fit:cover;" loading="lazy">
                          <span class="vwa-track-title">
                            ${esc(t.title)}
                            <small style="display:block;color:var(--ink-muted);font-weight:500;">${esc(t.album_title)}</small>
                          </span>
                          <span class="vwa-track-meta">${t.duration_s ? `<span>${fmtDur(t.duration_s)}</span>` : ""}</span>
                          <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm">▶ ${bi("Listen", "கேள்")}</button>
                        </div>`
                        )
                        .join("")}
                    </div>
                    ${
                      totalPages > 1
                        ? `<div class="vwa-pager-bar">
                            <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="vwaAudPagePrev" ${state.page <= 1 ? "disabled" : ""}>← ${bi("Previous", "முந்தைய")}</button>
                            <span style="font-size:0.85rem;color:var(--ink-muted);">${bi(`Page ${state.page} of ${totalPages}`, `பக்கம் ${state.page} / ${totalPages}`)}</span>
                            <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="vwaAudPageNext" ${state.page >= totalPages ? "disabled" : ""}>${bi("Next", "அடுத்தது")} →</button>
                          </div>`
                        : ""
                    }
                  </div>
                `
        }
      `;

      // Bind handlers
      mount.querySelectorAll("[data-aud-tab]").forEach((b) => {
        b.addEventListener("click", () => {
          state.tab = b.dataset.audTab;
          state.page = 1;
          state.trackSearch = "";
          if (state.tab === "devotional" && devReleases.length) {
            state.activeAlbum = devReleases[0];
            state.activeKind = "release";
          } else if (state.tab === "thirukkural" && kuralReleases.length) {
            state.activeAlbum = kuralReleases[0];
            state.activeKind = "release";
          } else if (state.tab === "drive" && driveAlbums.length) {
            state.activeAlbum = driveAlbums[0];
            state.activeKind = "drive";
          }
          render();
        });
      });

      const sEl = document.getElementById("vwaAudioSearch");
      if (sEl) {
        sEl.addEventListener("input", () => {
          state.query = sEl.value;
          state.page = 1;
          render();
          const el = document.getElementById("vwaAudioSearch");
          if (el) { el.focus(); el.setSelectionRange(el.value.length, el.value.length); }
        });
      }

      mount.querySelectorAll("[data-quick-play-rel]").forEach((fab) => {
        fab.addEventListener("click", (ev) => {
          ev.stopPropagation();
          const found = releases.find((r) => r.id === fab.dataset.quickPlayRel);
          if (found) {
            state.activeAlbum = found;
            state.activeKind = "release";
            state.activeTrackIndex = 0;
            state.isPlaying = true;
            state.userTriggered = true;
            state.playFullAlbum = false;
            if (window.GkdMusicPlayer) {
              window.GkdMusicPlayer.play(found, 0, "release", false);
            }
            render();
            const dk = document.getElementById("vwaAudioDeck");
            if (dk) dk.scrollIntoView({ behavior: "smooth", block: "start" });
          }
        });
      });

      mount.querySelectorAll("[data-open-rel]").forEach((card) => {
        card.addEventListener("click", () => {
          const found = releases.find((r) => r.id === card.dataset.openRel);
          if (found) {
            state.activeAlbum = found;
            state.activeKind = "release";
            state.activeTrackIndex = 0;
            state.trackSearch = "";
            render();
            const d = document.getElementById("vwaAudioAlbumDetail");
            if (d) d.scrollIntoView({ behavior: "smooth", block: "start" });
          }
        });
      });

      mount.querySelectorAll("[data-open-drive-alb]").forEach((card) => {
        card.addEventListener("click", () => {
          const found = driveAlbums.find((a) => a.id === card.dataset.openDriveAlb);
          if (found) {
            state.activeAlbum = found;
            state.activeKind = "drive";
            state.activeTrackIndex = 0;
            state.trackSearch = "";
            render();
            const d = document.getElementById("vwaAudioAlbumDetail");
            if (d) d.scrollIntoView({ behavior: "smooth", block: "start" });
          }
        });
      });

      const playNow = document.getElementById("vwaPlayAlbumNow");
      if (playNow) {
        playNow.addEventListener("click", () => {
          state.isPlaying = true;
          state.userTriggered = true;
          state.activeTrackIndex = 0;
          state.playFullAlbum = false;
          if (window.GkdMusicPlayer) {
            window.GkdMusicPlayer.play(state.activeAlbum, 0, state.activeKind, false);
          }
          render();
          const dk = document.getElementById("vwaAudioDeck");
          if (dk) dk.scrollIntoView({ behavior: "smooth", block: "start" });
        });
      }

      mount.querySelectorAll("[data-play-track]").forEach((row) => {
        row.addEventListener("click", () => {
          state.activeTrackIndex = Number(row.dataset.playTrack);
          state.isPlaying = true;
          state.userTriggered = true;
          state.playFullAlbum = false;
          if (window.GkdMusicPlayer) {
            window.GkdMusicPlayer.play(state.activeAlbum, state.activeTrackIndex, state.activeKind, false);
          }
          render();
          const dk = document.getElementById("vwaAudioDeck");
          if (dk) dk.scrollIntoView({ behavior: "smooth", block: "start" });
        });
      });

      mount.querySelectorAll("[data-play-flat-rel]").forEach((row) => {
        row.addEventListener("click", () => {
          const found = releases.find((r) => r.id === row.dataset.playFlatRel);
          if (found) {
            state.activeAlbum = found;
            state.activeKind = "release";
            state.activeTrackIndex = Number(row.dataset.playFlatIdx) || 0;
            state.isPlaying = true;
            state.userTriggered = true;
            state.playFullAlbum = false;
            if (window.GkdMusicPlayer) {
              window.GkdMusicPlayer.play(found, state.activeTrackIndex, "release", false);
            }
            render();
            const dk = document.getElementById("vwaAudioDeck");
            if (dk) dk.scrollIntoView({ behavior: "smooth", block: "start" });
          }
        });
      });

      const tf = document.getElementById("vwaAlbumTrackFilter");
      if (tf) {
        tf.addEventListener("input", () => {
          state.trackSearch = tf.value;
          render();
          const el = document.getElementById("vwaAlbumTrackFilter");
          if (el) { el.focus(); el.setSelectionRange(el.value.length, el.value.length); }
        });
      }

      const prevB = document.getElementById("vwaAudPrev");
      if (prevB) prevB.addEventListener("click", () => { if (state.activeTrackIndex > 0) { state.activeTrackIndex--; state.playFullAlbum = false; render(); } });
      const nextB = document.getElementById("vwaAudNext");
      if (nextB) nextB.addEventListener("click", () => {
        const list = state.activeAlbum ? (state.activeAlbum.tracks || []) : [];
        if (state.activeTrackIndex < list.length - 1) { state.activeTrackIndex++; state.playFullAlbum = false; render(); }
      });
      const playAllB = document.getElementById("vwaAudPlayAll");
      if (playAllB) playAllB.addEventListener("click", () => { state.playFullAlbum = !state.playFullAlbum; render(); });
      const closeB = document.getElementById("vwaAudClose");
      if (closeB) closeB.addEventListener("click", () => { state.isPlaying = false; render(); });

      const apPrev = document.getElementById("vwaAudPagePrev");
      if (apPrev) apPrev.addEventListener("click", () => { state.page--; render(); window.scrollTo({ top: 320, behavior: "smooth" }); });
      const apNext = document.getElementById("vwaAudPageNext");
      if (apNext) apNext.addEventListener("click", () => { state.page++; render(); window.scrollTo({ top: 320, behavior: "smooth" }); });
    }

    render();
    window.addEventListener("vwa:lang-changed", render);
  }

  /* Bootstrap */
  fetch(DATA_URL)
    .then((r) => {
      if (!r.ok) throw new Error("Failed to load media_vault.json");
      return r.json();
    })
    .then((vault) => {
      initVideos(vault);
      initAudio(vault);
    })
    .catch((err) => {
      const m = document.getElementById("vwaVideosApp") || document.getElementById("vwaAudioApp");
      if (m) m.innerHTML = `<div class="vwa-empty-state">Unable to load media catalog: ${esc(err.message)}</div>`;
    });
})();
