/* ==========================================================================
   Guru Kula Desam — 7-Role Progress Tracking Hubs & Directory (v27.0)
   Powers:
     - /roles/       — Unified 7-Role Selector & Comparison Directory
     - /student/     — 1. Student Progress Hub (K-12 & Indian Boards)
     - /reader-hub/  — 2. Book Reader Progress Hub (Wooden Library & Yearly Goals)
     - /researcher/  — 3. Researcher Progress Hub (Dossiers & Citations)
     - /seeker/      — 4. Spiritual Seeker / Sadhaka Hub (Parayana & Sadhana)
     - /teacher/     — 5. Teacher / Acharya Progress Hub (Cohorts & Lessons)
     - /parent/      — 6. Parent / Guardian Progress Hub (Family & Children)
     - /counselor/   — 7. Counselor / Life Guide Hub (108 Mini-Books & Care Plans)
   ========================================================================== */
(function () {
  "use strict";

  function getRoot() { return (window.VWA_ROOT || "..").replace(/\/+$/, ""); }
  function getLang() {
    const l = document.documentElement.dataset.lang || "en";
    return (l === "ta" || l === "hi" || l === "te") ? l : "en";
  }
  function L(en, ta, hi, te) {
    const l = getLang();
    if (l === "ta") return ta || en;
    if (l === "hi") return hi || en;
    if (l === "te") return te || en;
    return en;
  }
  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderRolesDirectory(mount) {
    const root = getRoot();
    const roles = (window.GKD_ROLES && window.GKD_ROLES.list) || [];
    const active = window.GKD_ROLES ? window.GKD_ROLES.getActive() : "reader";
    const summary = window.GKD_PROGRESS ? window.GKD_PROGRESS.getSummary() : { reading: [], completed: [], saved: [], streakDays: 0 };

    mount.innerHTML = `
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px;">
        ${roles.map((r) => {
          const isAct = r.id === active;
          return `
            <article class="vwa-card" style="padding:22px;border-top:4px solid ${esc(r.color)};background:${isAct ? esc(r.bg) : "#FFFFFF"};display:flex;flex-direction:column;gap:10px;">
              <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;">
                <span style="font-size:1.7rem;line-height:1;">${r.icon}</span>
                <span style="font-size:0.72rem;font-weight:800;padding:3px 10px;border-radius:999px;background:${isAct ? esc(r.color) : "#F1F5F9"};color:${isAct ? "#FFFFFF" : "#334155"};">
                  ${isAct ? L("Active Role ✓", "செயலில் ✓", "सक्रिय ✓", "యాక్టివ్ ✓") : `${L("Role", "பங்கு", "भूमिका", "పాత్ర")} ${r.num}/7`}
                </span>
              </div>
              <h2 class="vwa-h3" style="margin:2px 0 0;">${esc(L(r.en, r.ta, r.hi, r.te))}</h2>
              <div style="font-size:0.82rem;font-weight:700;color:${esc(r.color)};">${esc(L(r.taglineEn, r.taglineTa, r.taglineHi, r.taglineTe))}</div>
              <p style="margin:0;font-size:0.86rem;color:var(--ink-2);line-height:1.58;">${esc(L(r.descEn, r.descTa, r.descHi, r.descTe))}</p>
              <div style="font-size:0.78rem;padding:9px 11px;border-radius:9px;background:rgba(15,23,42,0.04);color:#334155;">
                <strong>📚 ${L("Library View:", "நூலகப் பார்வை:", "पुस्तकालय दृश्य:", "గ్రంథాలయ వీక్షణ:")}</strong> ${esc(L(r.booksViewHintEn, r.booksViewHintTa, r.booksViewHintHi, r.booksViewHintTe))}
              </div>
              <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:auto;padding-top:8px;">
                <a class="vwa-btn vwa-btn-primary vwa-btn-sm" href="${root}${esc(r.path)}" data-pick-role="${esc(r.id)}">${L("Progress Hub →", "முன்னேற்ற மையம் →", "प्रगति हब →", "పురోగతి కేంద్రం →")}</a>
                <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="${root}/books/?role=${esc(r.id)}" data-pick-role="${esc(r.id)}">${L("Books View →", "நூலகப் பார்வை →", "पुस्तकें →", "పుస్తకాలు →")}</a>
              </div>
            </article>`;
        }).join("")}
      </div>
      <div class="vwa-card" style="margin-top:24px;padding:18px 22px;display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;background:#F8FAFC;">
        <div>
          <strong style="font-size:0.95rem;">📊 ${L("Your Unified Library Record", "உங்கள் ஒருங்கிணைந்த நூலகப் பதிவு", "आपका एकीकृत पुस्तकालय अभिलेख", "మీ సమగ్ర గ్రంథాలయ నమోదు")}</strong>
          <div style="font-size:0.84rem;color:var(--ink-2);margin-top:3px;">
            ${L(`${summary.reading.length} currently reading · ${summary.completed.length} completed · ${summary.saved.length} bookmarked · ${summary.streakDays}-day streak`, `${summary.reading.length} வாசிப்பில் · ${summary.completed.length} நிறைவு · ${summary.saved.length} சேமித்தவை · ${summary.streakDays} நாள் தொடர்ச்சி`, `${summary.reading.length} पठन में · ${summary.completed.length} पूर्ण · ${summary.saved.length} सहेजे · ${summary.streakDays}-दिन श्रृंखला`, `${summary.reading.length} చదువుతున్నవి · ${summary.completed.length} పూర్తి · ${summary.saved.length} సేవ్ · ${summary.streakDays} రోజుల వరుస`)}
          </div>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="gkdExportProgressBtn">⬇ ${L("Export Progress JSON", "முன்னேற்ற JSON பதிவிறக்கம்", "प्रगति JSON निर्यात", "పురోగతి JSON ఎగుమతి")}</button>
          <a class="vwa-btn vwa-btn-crimson vwa-btn-sm" href="${root}/books/?collection=my-progress">★ ${L("My Bookshelves →", "எனது அலமாரிகள் →", "मेरी बुकशेल्फ़ →", "నా పుస్తకాల అరలు →")}</a>
        </div>
      </div>`;

    mount.querySelectorAll("[data-pick-role]").forEach((a) => {
      a.addEventListener("click", () => {
        if (window.GKD_ROLES && window.GKD_ROLES.setActive) window.GKD_ROLES.setActive(a.dataset.pickRole);
      });
    });
    const expBtn = mount.querySelector("#gkdExportProgressBtn");
    if (expBtn && window.GKD_PROGRESS) {
      expBtn.onclick = () => {
        const blob = new Blob([window.GKD_PROGRESS.exportAllProgress()], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `gurukuladesam-progress-${new Date().toISOString().slice(0, 10)}.json`;
        a.click();
        URL.revokeObjectURL(url);
      };
    }
  }

  // Role-specific interactive tracker configurations
  const ROLE_TRACKER_SPEC = {
    student: {
      goalLabel: ["Weekly Study Target (chapters)", "வாராந்திர படிப்பு இலக்கு (இயல்கள்)", "साप्ताहिक अध्ययन लक्ष्य (अध्याय)", "వారపు అధ్యయన లక్ష్యం (అధ్యాయాలు)"],
      defaultGoal: 7,
      logTitle: ["Study & Board Revision Log", "பள்ளிப் பாட & திருப்புதல் பதிவு", "अध्ययन एवं बोर्ड अभ्यास लॉग", "అధ్యయన & బోర్డ్ రివిజన్ లాగ్"],
      logPlaceholder: ["e.g., CBSE Class 10 Science Ch.4 completed · asked AI Guru about Carbon bonds", "எ.கா., சமச்சீர் 10ஆம் வகுப்பு இயல் 4 நிறைவு"],
      quickLinks: [
        { href: "/books/?role=student&collection=indian-boards", label: ["Indian Board Textbooks →", "இந்தியப் பள்ளி வாரிய நூல்கள் →", "भारतीय बोर्ड पुस्तकें →", "భారతీయ బోర్డ్ పుస్తకాలు →"] },
        { href: "/boards/", label: ["Indian School Boards Room →", "பள்ளி வாரிய வகுப்பறை →", "बोर्ड अध्ययन कक्ष →", "బోర్డ్ అధ్యయన గది →"] },
        { href: "/books/?role=student&collection=vedic-wisdom", label: ["Vedic Foundation Books →", "வேத அடிப்படை நூல்கள் →", "वैदिक आधार पुस्तकें →", "వేద ప్రాథమిక పుస్తకాలు →"] }
      ]
    },
    reader: {
      goalLabel: ["Yearly Reading Goal (books)", "ஆண்டு வாசிப்பு இலக்கு (நூல்கள்)", "वार्षिक पठन लक्ष्य (पुस्तकें)", "వార్షిక పఠన లక్ష్యం (పుస్తకాలు)"],
      defaultGoal: 24,
      logTitle: ["Favorite Passages, Insights & Reading Notes", "பிடித்த வரிகள் & வாசிப்புக் குறிப்புகள்", "प्रिय अंश एवं पठन नोट्स", "ఇష్టమైన వాక్యాలు & పఠన నోట్స్"],
      logPlaceholder: ["Save a favorite quote, insight, or book reflection…", "பிடித்த கருத்து அல்லது வாசிப்புக் குறிப்பைப் பதிவு செய்க…"],
      quickLinks: [
        { href: "/books/?role=reader&collection=vedic-wisdom", label: ["Open Wooden Bookshelves →", "நூலக அலமாரிகள் →", "पुस्तकालय अलमारियाँ →", "గ్రంథాలయ అరలు →"] },
        { href: "/books/?role=reader&collection=my-progress", label: ["My Saved & Active Books →", "எனது வாசிப்புப் பட்டியல் →", "मेरी पठन सूची →", "నా పఠన జాబితా →"] },
        { href: "/sacred-lives/", label: ["108 Sacred Lives Pavilion →", "108 மகான்கள் பிரிவு →", "108 महापुरुष मंडप →", "108 మహనీయుల మండపం →"] }
      ]
    },
    researcher: {
      goalLabel: ["Research Dossiers & Primary Texts Target", "ஆராய்ச்சித் தலைப்புகள் & மூல நூல் இலக்கு", "शोध विषय एवं मूल ग्रंथ लक्ष्य", "పరిశోధన అంశాలు & మూల గ్రంథ లక్ష్యం"],
      defaultGoal: 12,
      logTitle: ["Cross-Text Citations, Manuscript Notes & Bibliography", "மூல நூல் மேற்கோள்கள் & ஆய்வுக் குறிப்புகள்", "मूल ग्रंथ उद्धरण एवं शोध नोट्स", "మూల గ్రంథ రిఫరెన్సులు & పరిశోధన నోట్స్"],
      logPlaceholder: ["e.g., Kamika Agama Ch.3 vs Thirumantiram 142 — temple orientation note…", "எ.கா., ஆகமம் & திருமந்திரம் ஒப்பீட்டுக் குறிப்பு…"],
      quickLinks: [
        { href: "/books/?role=researcher&collection=vedic-wisdom", label: ["Research & Philosophy Shelves →", "ஆராய்ச்சி & தத்துவ அலமாரிகள் →", "शोध एवं दर्शन अलमारियाँ →", "పరిశోధన & తత్వ అరలు →"] },
        { href: "/books/?role=researcher&collection=religious-sacred", label: ["Agamas, Puranas & Canons →", "ஆகமங்கள் & புராணங்கள் →", "आगम एवं पुराण →", "ఆగమాలు & పురాణాలు →"] },
        { href: "/comparative/", label: ["Comparative Metaphysics Archive →", "ஒப்பீட்டு ஆய்வுப் பிரிவு →", "तुलनात्मक अभिलेखागार →", "తులనాత్మక ఆర్కైవ్ →"] }
      ]
    },
    seeker: {
      goalLabel: ["Monthly Parayana & Sadhana Goal (chapters)", "மாதாந்திர பாராயண & சாதனா இலக்கு (இயல்கள்)", "मासिक पारायण एवं साधना लक्ष्य (अध्याय)", "నెలవారీ పారాయణ & సాధన లక్ష్యం (అధ్యాయాలు)"],
      defaultGoal: 30,
      logTitle: ["Daily Parayana, Contemplation & Gratitude Journal", "தினசரி பாராயணம், தியானம் & நன்றிப் பதிவு", "दैनिक पारायण, ध्यान एवं कृतज्ञता डायरी", "నిత్య పారాయణ, ధ్యానం & కృతజ్ఞతా డైరీ"],
      logPlaceholder: ["e.g., Read Bala Kanda Ch.1 peacefully · 10 min quiet breath reflection…", "எ.கா., பால காண்டம் இயல் 1 அமைதியாகப் படித்தேன்…"],
      quickLinks: [
        { href: "/books/?role=seeker&collection=religious-sacred", label: ["Religious & Sacred Bookshelves →", "சமய & புனித நூலகம் →", "धार्मिक एवं पावन ग्रंथ →", "ధార్మిక & పవిత్ర గ్రంథాలు →"] },
        { href: "/puranas/", label: ["18 Mahapuranas & 6 Great Epics →", "18 மகாபுராணங்கள் & இதிகாசங்கள் →", "18 महापुराण एवं इतिहास →", "18 మహాపురాణాలు & ఇతిహాసాలు →"] },
        { href: "/sanctuary/", label: ["Inner Sanctuary (Daily Soul Tools) →", "அக அமைதிப் பயிற்சிகள் →", "अंतर्मन अभयारण्य →", "అంతరంగ శాంతి నిలయం →"] }
      ]
    },
    teacher: {
      goalLabel: ["Weekly Lessons & Reading Circles Target", "வாராந்திர வகுப்பு & வாசிப்பு வட்ட இலக்கு", "साप्ताहिक कक्षा एवं पठन सत्र लक्ष्य", "వారపు తరగతులు & పఠన సభల లక్ష్యం"],
      defaultGoal: 10,
      logTitle: ["Cohort Assignments, Lesson Delivery & Q&A Notes", "வகுப்புப் பாடப் பணிகள் & கற்பித்தல் பதிவு", "कक्षा कार्य, पाठ वितरण एवं नोट्स", "తరగతి అసైన్‌మెంట్లు & బోధన నోట్స్"],
      logPlaceholder: ["e.g., Assigned Panbiyal Ch.2 + CBSE Class 6 Math Ch.3 to Saturday cohort…", "எ.கா., பண்பியல் இயல் 2 மாணவர் குழுவுக்கு வழங்கப்பட்டது…"],
      quickLinks: [
        { href: "/books/?role=teacher&collection=indian-boards", label: ["Teaching Board Textbooks →", "கற்பித்தல் பள்ளிப் பாடநூல்கள் →", "शिक्षण बोर्ड पाठ्यपुस्तकें →", "బోధన బోర్డ్ పాఠ్యపుస్తకాలు →"] },
        { href: "/classroom/", label: ["Live Classroom & Q&A Studio →", "நேரலை வகுப்பறை →", "लाइव कक्षा स्टूडियो →", "లైవ్ క్లాస్‌రూమ్ →"] },
        { href: "/thirukkural-classes/", label: ["Thirukkural Online Classes →", "திருக்குறள் இணைய வகுப்புகள் →", "तिरुक्कुरल कक्षाएँ →", "తిరుక్కురళ్ తరగతులు →"] }
      ]
    },
    parent: {
      goalLabel: ["Monthly Family Story & Reading Nights Target", "மாதாந்திர குடும்பக் கதை & வாசிப்பு இரவுகள் இலக்கு", "मासिक पारिवारिक कथा सत्र लक्ष्य", "నెలవారీ కుటుంబ కథా రాత్రుల లక్ష్యం"],
      defaultGoal: 15,
      logTitle: ["Children's Reading Milestones & Family Story Nights", "குழந்தைகள் வாசிப்பு & குடும்பக் கதைப் பதிவு", "बच्चों की प्रगति एवं पारिवारिक कथा लॉग", "పిల్లల పఠన మైలురాళ్ళు & కుటుంబ కథల లాగ్"],
      logPlaceholder: ["e.g., Read Anbiyal Ch.1 & Hanuman story together before bedtime…", "எ.கா., வேத எழுத்துகள் இயல் 1 குழந்தைகளுடன் இணைந்து படித்தோம்…"],
      quickLinks: [
        { href: "/books/?role=parent&collection=vedic-wisdom", label: ["Kids & Family Bookshelves →", "குழந்தைகள் & குடும்ப அலமாரிகள் →", "बाल एवं परिवार अलमारियाँ →", "పిల్లలు & కుటుంబ అరలు →"] },
        { href: "/assessment/", label: ["Child Placement Guide →", "குழந்தை திறன் வழிகாட்டி →", "बाल स्तर मार्गदर्शिका →", "పిల్లల స్థాయి మార్గదర్శి →"] },
        { href: "/courses/?track=family", label: ["Family & Parenting Mini-Books →", "குடும்ப & பெற்றோர் சிறுநூல்கள் →", "परिवार एवं अभिभावकत्व →", "కుటుంబ & పెంపకం కోర్సులు →"] }
      ]
    },
    counselor: {
      goalLabel: ["Counseling Modules & Reference Guides Target", "வாழ்வியல் ஆலோசனைத் தொகுதிகள் இலக்கு", "परामर्श मॉड्यूल एवं संदर्भ लक्ष्य", "కౌన్సెలింగ్ మాడ్యూల్స్ & రిఫరెన్స్ లక్ష్యం"],
      defaultGoal: 20,
      logTitle: ["Case-Study References, Wellness Playlists & Care Notes", "ஆலோசனைக் குறிப்புகள் & பரிந்துரைப் பட்டியல்கள்", "परामर्श संदर्भ, पठन अनुशंसाएँ एवं नोट्स", "కౌన్సెలింగ్ రిఫరెన్సులు & సంరక్షణ నోట్స్"],
      logPlaceholder: ["e.g., Compiled Exam Calm + Anger Healing playlist (Thirukkural Ch.31 + Gita Ch.2)…", "எ.கா., தேர்வு அமைதி & கோபத் தணிப்புப் பரிந்துரைப் பட்டியல்…"],
      quickLinks: [
        { href: "/books/?role=counselor&collection=vedic-wisdom", label: ["Life Guidance & Wisdom Shelves →", "வாழ்வியல் & ஞான அலமாரிகள் →", "जीवन मार्गदर्शन अलमारियाँ →", "జీవన మార్గదర్శక అరలు →"] },
        { href: "/courses/", label: ["108 Life & Healing Mini-Books →", "108 வாழ்வியல் & அக நல சிறுநூல்கள் →", "108 जीवन एवं उपचार लघु-पुस्तकें →", "108 జీవన & హీలింగ్ మినీ-పుస్తకాలు →"] },
        { href: "/sanctuary/", label: ["Inner Sanctuary Calm Tools →", "அக அமைதிப் பயிற்சிகள் →", "अंतर्मन शांति उपकरण →", "అంతరంగ శాంతి సాధనాలు →"] }
      ]
    }
  };

  function renderRoleHub(mount, roleId) {
    if (!mount || !window.GKD_ROLES || !window.GKD_PROGRESS) return;
    const root = getRoot();
    const role = window.GKD_ROLES.byId[roleId] || window.GKD_ROLES.list[0];
    const spec = ROLE_TRACKER_SPEC[role.id] || ROLE_TRACKER_SPEC.reader;
    const summary = window.GKD_PROGRESS.getSummary();
    const rData = window.GKD_ROLES.getRoleData(role.id);
    const goal = Number(rData.goal || spec.defaultGoal);
    const logs = Array.isArray(rData.logs) ? rData.logs : [];
    const metricVal = role.id === "reader" ? summary.completed.length : (logs.length + summary.totalStarted);
    const goalPct = Math.min(100, Math.round((metricVal / Math.max(1, goal)) * 100));

    const renderBookRow = (arr, emptyMsg) => {
      if (!arr.length) return `<p style="font-size:0.86rem;color:var(--ink-muted);margin:6px 0 0;">${esc(emptyMsg)}</p>`;
      return `<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px;margin-top:10px;">
        ${arr.slice(0, 8).map((b) => `
          <a href="${esc(b.url || `${root}/reader/?book=${encodeURIComponent(b.bookKey)}&ch=${b.currentChapter || 1}&view=book`)}" class="vwa-card" style="padding:13px 15px;text-decoration:none;color:inherit;display:flex;flex-direction:column;gap:6px;border-left:3.5px solid ${esc(role.color)};">
            <strong style="font-size:0.88rem;line-height:1.3;">${esc(b.title || `Book ${b.bookKey}`)}</strong>
            <div style="font-size:0.74rem;color:var(--ink-muted);">${b.currentChapter ? `${L("Ch.", "இயல்", "अ.", "అ.")} ${b.currentChapter}/${b.totalChapters || "?"}` : ""} · ${b.percent || 0}%</div>
            <div style="height:6px;border-radius:999px;background:#E2E8F0;overflow:hidden;">
              <div style="height:100%;width:${b.percent || 0}%;background:${esc(role.color)};"></div>
            </div>
          </a>`).join("")}
      </div>`;
    };

    mount.innerHTML = `
      <div style="display:flex;flex-direction:column;gap:22px;">
        <!-- Role Switcher Strip -->
        <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;padding:12px 16px;background:#F8FAFC;border:1px solid #E2E8F0;border-radius:14px;">
          <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
            ${window.GKD_ROLES.list.map((r) => `
              <a href="${root}${esc(r.path)}" data-set-role="${esc(r.id)}" style="display:inline-flex;align-items:center;gap:5px;padding:6px 12px;border-radius:999px;font-size:0.78rem;font-weight:700;text-decoration:none;border:1.5px solid ${r.id === role.id ? esc(r.color) : "#CBD5E1"};background:${r.id === role.id ? esc(r.color) : "#FFFFFF"};color:${r.id === role.id ? "#FFFFFF" : "#334155"};">
                <span>${r.icon}</span><span>${esc(L(r.en, r.ta, r.hi, r.te))}</span>
              </a>`).join("")}
          </div>
          <a href="${root}/books/?role=${esc(role.id)}" class="vwa-btn vwa-btn-primary vwa-btn-sm">📚 ${L("Open My Role Library View →", "எனது நூலகப் பார்வை →", "मेरा पुस्तकालय दृश्य →", "నా గ్రంథాలయ వీక్షణ →")}</a>
        </div>

        <!-- KPI Row -->
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;">
          <div class="vwa-card" style="padding:18px;border-top:3.5px solid ${esc(role.color)};">
            <div style="font-size:0.74rem;font-weight:700;color:var(--ink-muted);text-transform:uppercase;">${L("Books In Progress", "வாசிப்பில் உள்ளவை", "पठन में पुस्तकें", "చదువుతున్న పుస్తకాలు")}</div>
            <div style="font-size:1.9rem;font-weight:800;color:${esc(role.color)};margin-top:4px;">${summary.reading.length}</div>
          </div>
          <div class="vwa-card" style="padding:18px;border-top:3.5px solid #059669;">
            <div style="font-size:0.74rem;font-weight:700;color:var(--ink-muted);text-transform:uppercase;">${L("Completed Books", "முடித்த நூல்கள்", "पूर्ण पुस्तकें", "పూర్తయిన పుస్తకాలు")}</div>
            <div style="font-size:1.9rem;font-weight:800;color:#059669;margin-top:4px;">${summary.completed.length}</div>
          </div>
          <div class="vwa-card" style="padding:18px;border-top:3.5px solid #D97706;">
            <div style="font-size:0.74rem;font-weight:700;color:var(--ink-muted);text-transform:uppercase;">${L("Saved Reading List", "சேமித்த நூல்கள்", "सहेजी गई सूची", "సేవ్ చేసిన జాబితా")}</div>
            <div style="font-size:1.9rem;font-weight:800;color:#D97706;margin-top:4px;">${summary.saved.length}</div>
          </div>
          <div class="vwa-card" style="padding:18px;border-top:3.5px solid #B83814;">
            <div style="font-size:0.74rem;font-weight:700;color:var(--ink-muted);text-transform:uppercase;">${L("Reading Streak", "தொடர் நாட்கள்", "पठन श्रृंखला", "పఠన వరుస")}</div>
            <div style="font-size:1.9rem;font-weight:800;color:#B83814;margin-top:4px;">${summary.streakDays}d</div>
          </div>
        </div>

        <!-- Role Goal & Collection Breakdown -->
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:18px;">
          <section class="vwa-card" style="padding:20px;">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;">
              <h3 class="vwa-h3" style="margin:0;">🎯 ${esc(L(...spec.goalLabel))}</h3>
              <strong style="color:${esc(role.color)};">${metricVal} / ${goal} (${goalPct}%)</strong>
            </div>
            <div style="height:10px;border-radius:999px;background:#E2E8F0;overflow:hidden;margin:12px 0;">
              <div style="height:100%;width:${goalPct}%;background:${esc(role.color)};transition:width 0.3s ease;"></div>
            </div>
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:10px;">
              <label for="gkdRoleGoalInput" style="font-size:0.82rem;color:var(--ink-2);">${L("Adjust Target:", "இலக்கை மாற்று:", "लक्ष्य बदलें:", "లక్ష్యాన్ని మార్చు:")}</label>
              <input id="gkdRoleGoalInput" type="number" min="1" max="1000" value="${goal}" style="width:84px;padding:6px 10px;border-radius:8px;border:1px solid #CBD5E1;font-weight:700;">
              <button type="button" id="gkdRoleGoalSave" class="vwa-btn vwa-btn-outline vwa-btn-sm">${L("Save Goal", "சேமி", "सहेजें", "సేవ్")}</button>
            </div>
          </section>

          <section class="vwa-card" style="padding:20px;">
            <h3 class="vwa-h3" style="margin:0 0 10px;">🧭 ${L("Your Curated Library Shortcuts", "உங்கள் பங்கிற்கான நூலகப் பிரிவுகள்", "आपकी भूमिका के लिए पुस्तकालय", "మీ పాత్రకు తగిన గ్రంథాలయం")}</h3>
            <p style="margin:0 0 12px;font-size:0.84rem;color:var(--ink-2);">${esc(L(role.booksViewHintEn, role.booksViewHintTa, role.booksViewHintHi, role.booksViewHintTe))}</p>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              ${spec.quickLinks.map((ql) => `<a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="${root}${esc(ql.href)}">${esc(L(...ql.label))}</a>`).join("")}
            </div>
          </section>
        </div>

        <!-- Continue Reading & Saved Shelves -->
        <section class="vwa-card" style="padding:20px;">
          <h3 class="vwa-h3" style="margin:0;">📖 ${L("Continue Reading", "வாசிப்பைத் தொடரவும்", "पठन जारी रखें", "చదవడం కొనసాగించండి")}</h3>
          ${renderBookRow(summary.reading, L("No books in progress yet — open any book from the Library to start tracking automatically.", "இன்னும் வாசிப்பு தொடங்கவில்லை — நூலகத்திலிருந்து எந்த நூலையும் திறந்து தொடங்குங்கள்.", "अभी कोई पुस्तक प्रगति में नहीं है — पुस्तकालय से कोई पुस्तक खोलें।", "ఇంకా పుస్తకాలు ప్రారంభించలేదు — గ్రంథాలయం నుండి ఏదైనా పుస్తకం తెరవండి."))}
        </section>

        <section class="vwa-card" style="padding:20px;">
          <h3 class="vwa-h3" style="margin:0;">★ ${L("Saved Reading List & Completed Books", "சேமித்தவை & முடித்த நூல்கள்", "सहेजी गई एवं पूर्ण पुस्तकें", "సేవ్ చేసినవి & పూర్తయిన పుస్తకాలు")}</h3>
          ${renderBookRow(summary.saved.concat(summary.completed.filter((c) => !summary.saved.some((s) => s.bookKey === c.bookKey))), L("Bookmark any book on the wooden shelves (🔖) to build your personal list.", "நூலக அலமாரிகளில் 🔖 பொத்தானை அழுத்தி உங்கள் விருப்பப் பட்டியலை உருவாக்குங்கள்.", "अपनी सूची बनाने के लिए किसी भी पुस्तक पर 🔖 क्लिक करें।", "మీ వ్యక్తిగత జాబితా కోసం ఏదైనా పుస్తకంపై 🔖 నొక్కండి."))}
        </section>

        <!-- Role-Specific Progress Journal / Citations / Assignments / Sadhana Log -->
        <section class="vwa-card" style="padding:20px;">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px;">
            <h3 class="vwa-h3" style="margin:0;">✍️ ${esc(L(...spec.logTitle))}</h3>
            <button type="button" id="gkdRoleExportBtn" class="vwa-btn vwa-btn-outline vwa-btn-sm">⬇ ${L("Export Backup JSON", "JSON பதிவிறக்கம்", "बैकअप निर्यात", "బ్యాకప్ ఎగుమతి")}</button>
          </div>
          <form id="gkdRoleLogForm" style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px;">
            <input id="gkdRoleLogInput" type="text" required placeholder="${esc(L(...spec.logPlaceholder))}" style="flex:1 1 280px;padding:10px 14px;border-radius:10px;border:1.5px solid #CBD5E1;font-size:0.9rem;">
            <button type="submit" class="vwa-btn vwa-btn-primary vwa-btn-sm">＋ ${L("Add Entry", "சேர்", "जोड़ें", "జోడించు")}</button>
          </form>
          <div style="display:flex;flex-direction:column;gap:8px;">
            ${logs.length ? logs.map((item, idx) => `
              <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:12px;padding:10px 14px;border-radius:10px;background:#F8FAFC;border:1px solid #E2E8F0;">
                <div>
                  <div style="font-size:0.88rem;color:#0F172A;line-height:1.5;">${esc(item.text)}</div>
                  <small style="font-size:0.72rem;color:#64748B;">${esc((item.at || "").slice(0, 10))}</small>
                </div>
                <button type="button" data-del-log="${idx}" style="border:0;background:transparent;color:#94A3B8;cursor:pointer;font-size:1rem;" title="Remove">✕</button>
              </div>`).join("") : `<p style="font-size:0.84rem;color:var(--ink-muted);margin:0;">${L("No entries logged yet. Add your first milestone, note, or citation above.", "இன்னும் பதிவுகள் இல்லை. மேலே உங்கள் முதல் குறிப்பைச் சேர்க்கவும்.", "अभी कोई प्रविष्टि नहीं है। ऊपर अपनी पहली टिप्पणी जोड़ें।", "ఇంకా నమోదులు లేవు. పైన మీ మొదటి నోట్‌ను జోడించండి.")}</p>`}
          </div>
        </section>
      </div>`;

    // Bind role switch links
    mount.querySelectorAll("[data-set-role]").forEach((a) => {
      a.addEventListener("click", () => window.GKD_ROLES.setActive(a.dataset.setRole));
    });
    const saveGoalBtn = mount.querySelector("#gkdRoleGoalSave");
    if (saveGoalBtn) {
      saveGoalBtn.onclick = () => {
        const val = Math.max(1, Number(mount.querySelector("#gkdRoleGoalInput").value || spec.defaultGoal));
        window.GKD_ROLES.saveRoleData(role.id, { goal: val });
        renderRoleHub(mount, role.id);
      };
    }
    const logForm = mount.querySelector("#gkdRoleLogForm");
    if (logForm) {
      logForm.onsubmit = (ev) => {
        ev.preventDefault();
        const inp = mount.querySelector("#gkdRoleLogInput");
        const txt = (inp.value || "").trim();
        if (!txt) return;
        const nextLogs = [{ text: txt, at: new Date().toISOString() }].concat(logs);
        window.GKD_ROLES.saveRoleData(role.id, { logs: nextLogs });
        renderRoleHub(mount, role.id);
      };
    }
    mount.querySelectorAll("[data-del-log]").forEach((btn) => {
      btn.onclick = () => {
        const idx = Number(btn.dataset.delLog);
        const nextLogs = logs.filter((_, i) => i !== idx);
        window.GKD_ROLES.saveRoleData(role.id, { logs: nextLogs });
        renderRoleHub(mount, role.id);
      };
    });
    const expBtn = mount.querySelector("#gkdRoleExportBtn");
    if (expBtn) {
      expBtn.onclick = () => {
        const blob = new Blob([window.GKD_PROGRESS.exportAllProgress()], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `gurukuladesam-${role.id}-progress-${new Date().toISOString().slice(0, 10)}.json`;
        a.click();
        URL.revokeObjectURL(url);
      };
    }
  }

  function boot() {
    const dirMount = document.getElementById("gkdRolesDirectoryMount");
    if (dirMount) {
      const renderDir = () => renderRolesDirectory(dirMount);
      renderDir();
      window.addEventListener("vwa:lang-changed", renderDir);
      window.addEventListener("gkd:progress-changed", renderDir);
    }
    const hubMount = document.getElementById("gkdRoleProgressHubMount");
    if (hubMount) {
      const rId = hubMount.dataset.roleId || "reader";
      if (window.GKD_ROLES && window.GKD_ROLES.setActive) window.GKD_ROLES.setActive(rId);
      const renderHub = () => renderRoleHub(hubMount, rId);
      renderHub();
      window.addEventListener("vwa:lang-changed", renderHub);
      window.addEventListener("gkd:progress-changed", renderHub);
    }
  }

  window.GKD_ROLES_HUB = { boot };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => setTimeout(boot, 50));
  } else {
    setTimeout(boot, 50);
  }
})();
