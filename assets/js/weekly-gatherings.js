/* Guru Kula Desam — Weekly Gatherings Schedule Widget (Staged Disabled Until enabled: true) */
(function () {
  "use strict";
  document.addEventListener("DOMContentLoaded", async () => {
    const mount = document.getElementById("gkdWeeklyGatheringsMount");
    if (!mount) return;
    const base = (window.VWA_ROOT || ".").replace(/\/+$/, "");
    try {
      const res = await fetch(`${base}/data/weekly_gatherings.json?v=22.1`);
      if (!res.ok) return;
      const cfg = await res.json();
      // Strictly render nothing while disabled!
      if (!cfg || !cfg.enabled) {
        mount.style.display = "none";
        return;
      }
      const rows = (cfg.schedule || []).slice(0, 6);
      mount.style.display = "";
      mount.innerHTML = `
        <div class="vwa-card" style="padding:26px;margin-top:24px;">
          <div class="vwa-eyebrow" style="margin-bottom:6px;">
            <span class="t-en">Weekly Live Gatherings · 3-Month Schedule</span>
            <span class="t-ta">வாராந்திர நேரலைச் சந்திப்புகள் · 3-மாத அட்டவணை</span>
            <span class="t-hi">साप्ताहिक लाइव सत्संग · 3-माह की समय-सारणी</span>
            <span class="t-te">వారాంతపు లైవ్ సమావేశాలు · 3-నెలల సమయపట్టిక</span>
          </div>
          <h2 class="vwa-h3" style="margin:0 0 14px;">
            <span class="t-en">Saturday Live Q&amp;A &amp; Sunday Sacred Chanting</span>
            <span class="t-ta">சனி நேரலை கேள்வி–பதில் &amp; ஞாயிறு புனித பாராயணம்</span>
            <span class="t-hi">शनिवार लाइव प्रश्नोत्तर एवं रविवार पावन पारायण</span>
            <span class="t-te">శనివారం లైవ్ ప్రశ్నోత్తరాలు &amp; ఆదివారం పవిత్ర పారాయణం</span>
          </h2>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px;">
            ${rows.map((w) => `
              <div style="padding:14px;border-radius:12px;border:1px solid #E2E8F0;background:#F8FAFC;">
                <div style="font-size:0.75rem;font-weight:800;color:#1D4ED8;margin-bottom:6px;">Week ${w.week}</div>
                <div style="font-size:0.86rem;margin-bottom:6px;"><strong>Sat ${w.saturday_qa.date} · 4 PM IST:</strong> ${w.saturday_qa.topic_en}</div>
                <div style="font-size:0.86rem;"><strong>Sun ${w.sunday_chanting.date} · 4 PM IST:</strong> ${w.sunday_chanting.chant_en}</div>
              </div>
            `).join("")}
          </div>
        </div>
      `;
    } catch {}
  });
})();
