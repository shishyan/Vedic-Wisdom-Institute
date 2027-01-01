/* Pure Zero-Iframe Floating Book Reader v2.9 — Oxford India-Paper Folio (c. 1910)
 * - Supports standard Books AND 7-Chapter Course Books (Book Reader default -> Video Narration -> Web View)
 * - Full-bleed archival cover, double-rule burgundy running headers, plain hairline TOC
 * - Chapter skip controls (« / ») centered cleanly on the bottom spine bar
 */
(() => {
  "use strict";

  const MEDIA_BASE = "https://media.gurukuladesam.org";
  const STYLE_ID = "gkd-pure-book-style";
  const ROOT_ID = "gkdPureBookOverlay";

  // Golden Scroll (Swarna Surul) strictly for Puranas, Itihasas & Upanishads
  const PURANA_KEYS = new Set(["211","212","213","214","215","216","217","218","219","220","221","222","223","224","225","226","227","228"]);
  const ITIHASA_KEYS = new Set(["229","230","231","232","233","234","46","47"]);
  function isScrollBook(key) {
    const k = String(key || "");
    if (PURANA_KEYS.has(k) || ITIHASA_KEYS.has(k)) return true;
    if (/^\d+$/.test(k)) {
      const n = parseInt(k, 10);
      if ((n >= 301 && n <= 500) || (n >= 601 && n <= 1200)) return true;
    }
    return false;
  }

  function injectStyles() {
    const old = document.getElementById(STYLE_ID);
    if (old) old.remove();
    if (!document.getElementById("gkd-pb-cormorant")) {
      const fl = document.createElement("link");
      fl.id = "gkd-pb-cormorant";
      fl.rel = "stylesheet";
      fl.href = "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,400;1,500&display=swap";
      document.head.appendChild(fl);
    }
    const st = document.createElement("style");
    st.id = STYLE_ID;
    st.textContent = `
      #${ROOT_ID} {
        position: fixed; inset: 0; z-index: 25000;
        display: flex; align-items: center; justify-content: center;
        background: rgba(3, 6, 14, 0.86);
        backdrop-filter: blur(14px) saturate(112%);
        -webkit-backdrop-filter: blur(14px) saturate(112%);
        opacity: 0; pointer-events: none;
        overflow: hidden;
        padding: 16px;
      }
      #${ROOT_ID}.open { opacity: 1; pointer-events: auto; }
      #${ROOT_ID} .pb-scene {
        position: relative;
        height: min(91vh, 820px);
        width: min(95vw, 1100px);
        aspect-ratio: 4 / 3;
        max-height: 91vh;
        display: flex; align-items: center; justify-content: center;
        perspective: 2600px;
      }
      #${ROOT_ID} .pb-book {
        position: relative;
        width: 100%; height: 100%; max-height: 100%; min-height: 0;
        display: grid;
        grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
        grid-template-rows: minmax(0, 1fr);
        padding: 2px 10px 6px 10px;
        border-radius: 9px 9px 10px 10px;
        overflow: visible;
        background:
          linear-gradient(180deg, #9A6E1C 0px, #F6E299 1px, #6A4B10 2px, transparent 2px),
          repeating-linear-gradient(90deg, #5B3E0A 0px, #D7AE46 0.9px, #FAF0BC 1.6px, #926718 2.4px, #C79A32 3.1px, #6E4D11 3.8px);
        box-shadow: 0 34px 90px rgba(0, 0, 0, 0.84), 0 0 0 1px #5A3D09, inset 1px 0 0 rgba(255, 245, 204, 0.42), inset -1px 0 0 rgba(255, 245, 204, 0.42);
        transform-style: preserve-3d;
        user-select: none;
        box-sizing: border-box;
      }
      /* Stacked horizontal gilded page sheets along bottom edge */
      #${ROOT_ID} .pb-book::before {
        content: ""; position: absolute; left: 2px; right: 2px; bottom: 0; height: 6px;
        border-radius: 0 0 8px 8px; z-index: 4; pointer-events: none;
        background: repeating-linear-gradient(180deg, #5B3E0A 0px, #E8C563 1px, #FBF2C4 1.8px, #8E6418 2.7px, #C99B32 3.5px, #5A3E0A 4.2px);
        box-shadow: inset 0 1px 0 rgba(90, 61, 9, 0.55);
      }
      #${ROOT_ID} .pb-book.single {
        grid-template-columns: 1fr;
        max-width: 550px;
      }
      /* Subtle center stitched gutter crease */
      #${ROOT_ID} .pb-book:not(.single)::after {
        content: ""; position: absolute; top: 6px; bottom: 6px; left: 50%; width: 2px;
        transform: translateX(-50%); z-index: 7; pointer-events: none;
        background: linear-gradient(90deg, rgba(107,75,14,0.10), rgba(255,248,220,0.45), rgba(107,75,14,0.10));
      }
      /* Delicate tiny S4 Navaratna jewelled-leaf vine along center spine */
      #${ROOT_ID} .pb-navaratna-spine {
        position: absolute; top: 10px; bottom: 56px; left: 50%;
        transform: translateX(-50%);
        width: 36px; z-index: 12; pointer-events: none;
        display: flex; align-items: stretch; justify-content: center;
      }
      #${ROOT_ID} .pb-navaratna-spine svg {
        width: 100%; height: 100%;
        filter: drop-shadow(0 1px 2.5px rgba(56, 36, 4, 0.28));
        overflow: visible;
      }
      #${ROOT_ID} .pb-book.single .pb-navaratna-spine { display: none; }
      /* === Golden Scroll (Swarna Surul) — strictly Puranas, Itihasas & Upanishads === */
      #${ROOT_ID} .pb-scene:has(.pb-book.pb-is-scroll) {
        height: min(82vh, 740px);
        width: min(90vw, 1040px);
      }
      #${ROOT_ID} .pb-book.pb-is-scroll {
        padding: 5px 4px 5px 4px;
        border-radius: 3px;
        background: linear-gradient(180deg, #6E4A0B 0%, #D9AE43 18%, #FAF0B8 50%, #C69529 82%, #5A3B07 100%);
        box-shadow: 0 34px 90px rgba(0, 0, 0, 0.86), 0 0 0 1px #4A3006;
      }
      #${ROOT_ID} .pb-book.pb-is-scroll::before {
        display: none;
      }
      #${ROOT_ID} .pb-book.pb-is-scroll > .pb-page.left {
        border-radius: 2px 0 0 2px;
        box-shadow: inset 18px 0 24px -14px rgba(56, 34, 4, 0.34), inset -22px 0 30px -20px rgba(23, 37, 84, 0.16);
      }
      #${ROOT_ID} .pb-book.pb-is-scroll > .pb-page.right {
        border-radius: 0 2px 2px 0;
        box-shadow: inset -18px 0 24px -14px rgba(56, 34, 4, 0.34), inset 22px 0 30px -20px rgba(23, 37, 84, 0.16);
      }
      #${ROOT_ID} .pb-book.pb-is-scroll.single > .pb-page.left {
        border-radius: 2px;
        box-shadow: inset 18px 0 24px -14px rgba(56, 34, 4, 0.34), inset -18px 0 24px -14px rgba(56, 34, 4, 0.34);
      }
      #${ROOT_ID} .pb-scroll-roller {
        position: absolute;
        top: -32px;
        bottom: -32px;
        width: 28px;
        z-index: 22;
        pointer-events: none;
        display: flex;
        flex-direction: column;
        align-items: center;
      }
      #${ROOT_ID} .pb-scroll-roller.left { left: -24px; }
      #${ROOT_ID} .pb-scroll-roller.right { right: -24px; }
      #${ROOT_ID} .pb-scroll-finial {
        width: 34px;
        height: 40px;
        flex-shrink: 0;
        display: block;
        filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.62));
      }
      #${ROOT_ID} .pb-scroll-shaft {
        position: relative;
        width: 22px;
        flex: 1 1 auto;
        background: linear-gradient(90deg,
          #4A2F05 0%,
          #8D6114 14%,
          #D7AC41 32%,
          #FFF4C4 48%,
          #E8C35F 62%,
          #A8771E 82%,
          #4B3006 100%);
        border-left: 1px solid rgba(58, 36, 4, 0.72);
        border-right: 1px solid rgba(58, 36, 4, 0.72);
        box-shadow: 0 0 14px rgba(0, 0, 0, 0.45);
      }
      #${ROOT_ID} .pb-scroll-shaft::before,
      #${ROOT_ID} .pb-scroll-shaft::after {
        content: "";
        position: absolute;
        left: -2px;
        right: -2px;
        height: 11px;
        border-radius: 3px;
        background: linear-gradient(90deg, #523406, #C9982D 28%, #FFF7CE 50%, #C29127 72%, #4B3006);
        box-shadow: 0 1px 0 rgba(56, 36, 4, 0.7), 0 -1px 0 rgba(56, 36, 4, 0.55), inset 0 2px 0 rgba(255, 252, 224, 0.5);
      }
      #${ROOT_ID} .pb-scroll-shaft::before { top: 14px; }
      #${ROOT_ID} .pb-scroll-shaft::after { bottom: 14px; }
      #${ROOT_ID} .pb-scroll-roller.left .pb-scroll-shaft {
        box-shadow: 6px 0 18px rgba(42, 25, 2, 0.48), -4px 0 12px rgba(0, 0, 0, 0.45);
      }
      #${ROOT_ID} .pb-scroll-roller.right .pb-scroll-shaft {
        box-shadow: -6px 0 18px rgba(42, 25, 2, 0.48), 4px 0 12px rgba(0, 0, 0, 0.45);
      }
      @media (max-width: 1160px) {
        #${ROOT_ID} .pb-scroll-roller { width: 20px; top: -22px; bottom: -22px; }
        #${ROOT_ID} .pb-scroll-roller.left { left: -14px; }
        #${ROOT_ID} .pb-scroll-roller.right { right: -14px; }
        #${ROOT_ID} .pb-scroll-finial { width: 24px; height: 28px; }
        #${ROOT_ID} .pb-scroll-shaft { width: 17px; }
      }
      @media (max-width: 820px) {
        #${ROOT_ID} .pb-scroll-roller { display: none; }
        #${ROOT_ID} .pb-book.pb-is-scroll {
          padding: 4px 7px;
          background: linear-gradient(90deg, #6E4A0B, #E8C35F 10px, #6E4A0B 14px, #D9AE43 50%, #6E4A0B calc(100% - 14px), #E8C35F calc(100% - 10px), #6E4A0B);
        }
      }
      /* Slim royal crimson B2/B1 bookmark at top-right corner */
      #${ROOT_ID} .pb-royal-bm {
        position: absolute; top: 1px; right: 48px; z-index: 26; pointer-events: none;
        filter: drop-shadow(0 5px 8px rgba(7, 11, 20, 0.34));
      }
      /* Left-page hollow two-line OM + L3 12-petal golden lotus watermark */
      #${ROOT_ID} .pb-om-lotus-wm {
        position: absolute !important; width: 288px; height: 288px;
        top: 50%; left: 50%; transform: translate(-50%, -50%);
        pointer-events: none; z-index: 1;
      }
      #${ROOT_ID} .pb-om-lotus-wm svg { width: 100%; height: 100%; display: block; }
      #${ROOT_ID} .pb-page:not(.cover) .pb-num { display: none; }
      #${ROOT_ID} .pb-book:not(.single) > .pb-page.right:not(.cover) .pb-head { padding-right: 48px; }
      /* Unified spread antique-gold inner hairline frame (outer edges only, open at center spine) */
      #${ROOT_ID} .pb-page:not(.cover)::after {
        content: ""; position: absolute; inset: 7px; pointer-events: none; z-index: 1;
        border: 1px solid rgba(166, 124, 40, 0.34);
        border-radius: 4px;
      }
      #${ROOT_ID} .pb-book:not(.single) > .pb-page.left:not(.cover)::after {
        right: 0; border-right: none; border-radius: 4px 0 0 4px;
      }
      #${ROOT_ID} .pb-book:not(.single) > .pb-page.right:not(.cover)::after {
        left: 0; border-left: none; border-radius: 0 4px 4px 0;
      }
      /* #4A Himalayan Dawn + Golden Borders + Golden W4 Corners (35%) + Pure Circular Golden W5 Center (25%) */
      #${ROOT_ID} .pb-page {
        position: relative;
        height: 100%; max-height: 100%; min-height: 0;
        padding: 30px 34px 52px;
        display: flex; flex-direction: column;
        overflow: hidden;
        background-image:
          linear-gradient(90deg, #9A6E1C 0%, #E7C462 30%, #FBF0B6 50%, #C5942E 72%, #8A6114 100%),
          url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20120%20120%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.35%22%20stroke-linecap=%22round%22%3E%3Cpath%20d=%22M5%205%20H90%20M5%205%20V90%22%20stroke-width=%221.2%22/%3E%3Cpath%20d=%22M11%2011%20H66%20M11%2011%20V66%22%20stroke-width=%220.6%22/%3E%3Cpath%20d=%22M18%2018%20C34%2010%2048%2022%2040%2038%20C32%2052%2014%2042%2018%2028%20C20%2022%2028%2020%2032%2026%20C35%2030%2030%2036%2026%2033%22%20stroke-width=%221.1%22/%3E%3Cpath%20d=%22M48%2014%20C60%2012%2068%2020%2060%2026%20C53%2031%2046%2024%2050%2018%22%20stroke-width=%220.88%22/%3E%3Cpath%20d=%22M14%2048%20C12%2060%2020%2068%2026%2060%20C31%2053%2024%2046%2018%2050%22%20stroke-width=%220.88%22/%3E%3Ccircle%20cx=%2278%22%20cy=%2210%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3Ccircle%20cx=%2210%22%20cy=%2278%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3C/svg%3E"),
          url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20120%20120%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.35%22%20stroke-linecap=%22round%22%3E%3Cg%20transform=%22translate(120%200)%20scale(-1%201)%22%3E%3Cpath%20d=%22M5%205%20H90%20M5%205%20V90%22%20stroke-width=%221.2%22/%3E%3Cpath%20d=%22M11%2011%20H66%20M11%2011%20V66%22%20stroke-width=%220.6%22/%3E%3Cpath%20d=%22M18%2018%20C34%2010%2048%2022%2040%2038%20C32%2052%2014%2042%2018%2028%20C20%2022%2028%2020%2032%2026%20C35%2030%2030%2036%2026%2033%22%20stroke-width=%221.1%22/%3E%3Cpath%20d=%22M48%2014%20C60%2012%2068%2020%2060%2026%20C53%2031%2046%2024%2050%2018%22%20stroke-width=%220.88%22/%3E%3Cpath%20d=%22M14%2048%20C12%2060%2020%2068%2026%2060%20C31%2053%2024%2046%2018%2050%22%20stroke-width=%220.88%22/%3E%3Ccircle%20cx=%2278%22%20cy=%2210%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3Ccircle%20cx=%2210%22%20cy=%2278%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3C/g%3E%3C/svg%3E"),
          url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20120%20120%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.35%22%20stroke-linecap=%22round%22%3E%3Cg%20transform=%22translate(0%20120)%20scale(1%20-1)%22%3E%3Cpath%20d=%22M5%205%20H90%20M5%205%20V90%22%20stroke-width=%221.2%22/%3E%3Cpath%20d=%22M11%2011%20H66%20M11%2011%20V66%22%20stroke-width=%220.6%22/%3E%3Cpath%20d=%22M18%2018%20C34%2010%2048%2022%2040%2038%20C32%2052%2014%2042%2018%2028%20C20%2022%2028%2020%2032%2026%20C35%2030%2030%2036%2026%2033%22%20stroke-width=%221.1%22/%3E%3Cpath%20d=%22M48%2014%20C60%2012%2068%2020%2060%2026%20C53%2031%2046%2024%2050%2018%22%20stroke-width=%220.88%22/%3E%3Cpath%20d=%22M14%2048%20C12%2060%2020%2068%2026%2060%20C31%2053%2024%2046%2018%2050%22%20stroke-width=%220.88%22/%3E%3Ccircle%20cx=%2278%22%20cy=%2210%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3Ccircle%20cx=%2210%22%20cy=%2278%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3C/g%3E%3C/svg%3E"),
          url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20120%20120%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.35%22%20stroke-linecap=%22round%22%3E%3Cg%20transform=%22translate(120%20120)%20scale(-1%20-1)%22%3E%3Cpath%20d=%22M5%205%20H90%20M5%205%20V90%22%20stroke-width=%221.2%22/%3E%3Cpath%20d=%22M11%2011%20H66%20M11%2011%20V66%22%20stroke-width=%220.6%22/%3E%3Cpath%20d=%22M18%2018%20C34%2010%2048%2022%2040%2038%20C32%2052%2014%2042%2018%2028%20C20%2022%2028%2020%2032%2026%20C35%2030%2030%2036%2026%2033%22%20stroke-width=%221.1%22/%3E%3Cpath%20d=%22M48%2014%20C60%2012%2068%2020%2060%2026%20C53%2031%2046%2024%2050%2018%22%20stroke-width=%220.88%22/%3E%3Cpath%20d=%22M14%2048%20C12%2060%2020%2068%2026%2060%20C31%2053%2024%2046%2018%2050%22%20stroke-width=%220.88%22/%3E%3Ccircle%20cx=%2278%22%20cy=%2210%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3Ccircle%20cx=%2210%22%20cy=%2278%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3C/g%3E%3C/svg%3E"),
          url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20260%20260%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.25%22%3E%3Ccircle%20cx=%22130%22%20cy=%22130%22%20r=%22118%22%20stroke-width=%220.7%22%20stroke-dasharray=%223%203%22/%3E%3Ccircle%20cx=%22130%22%20cy=%22130%22%20r=%22102%22%20stroke-width=%221.15%22/%3E%3Cg%20transform=%22rotate(0.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(22.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(45.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(67.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(90.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(112.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(135.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(157.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(180.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(202.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(225.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(247.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(270.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(292.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(315.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(337.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Ccircle%20cx=%22130%22%20cy=%22130%22%20r=%2272%22%20stroke-width=%221.05%22/%3E%3Cpolygon%20points=%22130%2C62%20188%2C164%2072%2C164%22%20stroke-width=%221.1%22/%3E%3Cpolygon%20points=%22130%2C198%2072%2C96%20188%2C96%22%20stroke-width=%221.1%22/%3E%3Cpolygon%20points=%22130%2C80%20172%2C154%2088%2C154%22%20stroke-width=%220.8%22/%3E%3Cpolygon%20points=%22130%2C180%2088%2C106%20172%2C106%22%20stroke-width=%220.8%22/%3E%3Ccircle%20cx=%22130%22%20cy=%22130%22%20r=%224.2%22%20fill=%22%23A67C28%22%20fill-opacity=%220.30%22%20stroke=%22none%22/%3E%3C/svg%3E"),
          linear-gradient(165deg, #F5F8FC 0%, #EDF3F9 100%);
        background-position: 0 0, 11px 11px, calc(100% - 11px) 11px, 11px calc(100% - 11px), calc(100% - 11px) calc(100% - 11px), center center, 0 0;
        background-size: 100% 2.5px, 98px 98px, 98px 98px, 98px 98px, 98px 98px, 286px 286px, 100% 100%;
        background-repeat: no-repeat, no-repeat, no-repeat, no-repeat, no-repeat, no-repeat, no-repeat;
        color: #1E2B3D;
        font-family: "Libre Baskerville", "Noto Serif Tamil", "Noto Sans Tamil", "Noto Sans Devanagari", "Noto Sans Telugu", Georgia, serif;
        cursor: pointer;
        box-sizing: border-box;
      }
      #${ROOT_ID} .pb-page::before {
        content: ""; position: absolute; inset: 0; pointer-events: none; z-index: 1;
        opacity: 0.035;
        background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 220 220' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.78' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.55'/%3E%3C/svg%3E");
        mix-blend-mode: multiply;
      }
      #${ROOT_ID} .pb-page > *:not(.pb-om-lotus-wm) { position: relative; z-index: 2; }
      #${ROOT_ID} .pb-book > .pb-page.left {
        border-radius: 4px 0 0 3px;
        box-shadow: inset -26px 0 34px -22px rgba(23, 37, 84, 0.18), -1px 0 0 rgba(90, 61, 9, 0.42);
      }
      #${ROOT_ID} .pb-book:not(.single) > .pb-page.left:not(.cover) {
        background-image:
          linear-gradient(90deg, #9A6E1C 0%, #E7C462 30%, #FBF0B6 50%, #C5942E 72%, #8A6114 100%),
          url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20120%20120%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.35%22%20stroke-linecap=%22round%22%3E%3Cpath%20d=%22M5%205%20H90%20M5%205%20V90%22%20stroke-width=%221.2%22/%3E%3Cpath%20d=%22M11%2011%20H66%20M11%2011%20V66%22%20stroke-width=%220.6%22/%3E%3Cpath%20d=%22M18%2018%20C34%2010%2048%2022%2040%2038%20C32%2052%2014%2042%2018%2028%20C20%2022%2028%2020%2032%2026%20C35%2030%2030%2036%2026%2033%22%20stroke-width=%221.1%22/%3E%3Cpath%20d=%22M48%2014%20C60%2012%2068%2020%2060%2026%20C53%2031%2046%2024%2050%2018%22%20stroke-width=%220.88%22/%3E%3Cpath%20d=%22M14%2048%20C12%2060%2020%2068%2026%2060%20C31%2053%2024%2046%2018%2050%22%20stroke-width=%220.88%22/%3E%3Ccircle%20cx=%2278%22%20cy=%2210%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3Ccircle%20cx=%2210%22%20cy=%2278%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3C/svg%3E"),
          url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20120%20120%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.35%22%20stroke-linecap=%22round%22%3E%3Cg%20transform=%22translate(0%20120)%20scale(1%20-1)%22%3E%3Cpath%20d=%22M5%205%20H90%20M5%205%20V90%22%20stroke-width=%221.2%22/%3E%3Cpath%20d=%22M11%2011%20H66%20M11%2011%20V66%22%20stroke-width=%220.6%22/%3E%3Cpath%20d=%22M18%2018%20C34%2010%2048%2022%2040%2038%20C32%2052%2014%2042%2018%2028%20C20%2022%2028%2020%2032%2026%20C35%2030%2030%2036%2026%2033%22%20stroke-width=%221.1%22/%3E%3Cpath%20d=%22M48%2014%20C60%2012%2068%2020%2060%2026%20C53%2031%2046%2024%2050%2018%22%20stroke-width=%220.88%22/%3E%3Cpath%20d=%22M14%2048%20C12%2060%2020%2068%2026%2060%20C31%2053%2024%2046%2018%2050%22%20stroke-width=%220.88%22/%3E%3Ccircle%20cx=%2278%22%20cy=%2210%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3Ccircle%20cx=%2210%22%20cy=%2278%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3C/g%3E%3C/svg%3E"),
          linear-gradient(165deg, #F5F8FC 0%, #EDF3F9 100%);
        background-position: 0 0, 11px 11px, 11px calc(100% - 11px), 0 0;
        background-size: 100% 2.5px, 98px 98px, 98px 98px, 100% 100%;
        background-repeat: no-repeat, no-repeat, no-repeat, no-repeat;
      }
      #${ROOT_ID} .pb-book > .pb-page.right {
        border-radius: 0 4px 3px 0;
        box-shadow: inset 26px 0 34px -22px rgba(23, 37, 84, 0.16), 1px 0 0 rgba(90, 61, 9, 0.42);
      }
      #${ROOT_ID} .pb-book:not(.single) > .pb-page.right:not(.cover) {
        background-image:
          linear-gradient(90deg, #9A6E1C 0%, #E7C462 30%, #FBF0B6 50%, #C5942E 72%, #8A6114 100%),
          url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20120%20120%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.35%22%20stroke-linecap=%22round%22%3E%3Cg%20transform=%22translate(120%200)%20scale(-1%201)%22%3E%3Cpath%20d=%22M5%205%20H90%20M5%205%20V90%22%20stroke-width=%221.2%22/%3E%3Cpath%20d=%22M11%2011%20H66%20M11%2011%20V66%22%20stroke-width=%220.6%22/%3E%3Cpath%20d=%22M18%2018%20C34%2010%2048%2022%2040%2038%20C32%2052%2014%2042%2018%2028%20C20%2022%2028%2020%2032%2026%20C35%2030%2030%2036%2026%2033%22%20stroke-width=%221.1%22/%3E%3Cpath%20d=%22M48%2014%20C60%2012%2068%2020%2060%2026%20C53%2031%2046%2024%2050%2018%22%20stroke-width=%220.88%22/%3E%3Cpath%20d=%22M14%2048%20C12%2060%2020%2068%2026%2060%20C31%2053%2024%2046%2018%2050%22%20stroke-width=%220.88%22/%3E%3Ccircle%20cx=%2278%22%20cy=%2210%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3Ccircle%20cx=%2210%22%20cy=%2278%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3C/g%3E%3C/svg%3E"),
          url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20120%20120%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.35%22%20stroke-linecap=%22round%22%3E%3Cg%20transform=%22translate(120%20120)%20scale(-1%20-1)%22%3E%3Cpath%20d=%22M5%205%20H90%20M5%205%20V90%22%20stroke-width=%221.2%22/%3E%3Cpath%20d=%22M11%2011%20H66%20M11%2011%20V66%22%20stroke-width=%220.6%22/%3E%3Cpath%20d=%22M18%2018%20C34%2010%2048%2022%2040%2038%20C32%2052%2014%2042%2018%2028%20C20%2022%2028%2020%2032%2026%20C35%2030%2030%2036%2026%2033%22%20stroke-width=%221.1%22/%3E%3Cpath%20d=%22M48%2014%20C60%2012%2068%2020%2060%2026%20C53%2031%2046%2024%2050%2018%22%20stroke-width=%220.88%22/%3E%3Cpath%20d=%22M14%2048%20C12%2060%2020%2068%2026%2060%20C31%2053%2024%2046%2018%2050%22%20stroke-width=%220.88%22/%3E%3Ccircle%20cx=%2278%22%20cy=%2210%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3Ccircle%20cx=%2210%22%20cy=%2278%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3C/g%3E%3C/svg%3E"),
          url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20260%20260%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.25%22%3E%3Ccircle%20cx=%22130%22%20cy=%22130%22%20r=%22118%22%20stroke-width=%220.7%22%20stroke-dasharray=%223%203%22/%3E%3Ccircle%20cx=%22130%22%20cy=%22130%22%20r=%22102%22%20stroke-width=%221.15%22/%3E%3Cg%20transform=%22rotate(0.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(22.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(45.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(67.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(90.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(112.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(135.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(157.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(180.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(202.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(225.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(247.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(270.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(292.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(315.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(337.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Ccircle%20cx=%22130%22%20cy=%22130%22%20r=%2272%22%20stroke-width=%221.05%22/%3E%3Cpolygon%20points=%22130%2C62%20188%2C164%2072%2C164%22%20stroke-width=%221.1%22/%3E%3Cpolygon%20points=%22130%2C198%2072%2C96%20188%2C96%22%20stroke-width=%221.1%22/%3E%3Cpolygon%20points=%22130%2C80%20172%2C154%2088%2C154%22%20stroke-width=%220.8%22/%3E%3Cpolygon%20points=%22130%2C180%2088%2C106%20172%2C106%22%20stroke-width=%220.8%22/%3E%3Ccircle%20cx=%22130%22%20cy=%22130%22%20r=%224.2%22%20fill=%22%23A67C28%22%20fill-opacity=%220.30%22%20stroke=%22none%22/%3E%3C/svg%3E"),
          linear-gradient(165deg, #F5F8FC 0%, #EDF3F9 100%);
        background-position: 0 0, calc(100% - 11px) 11px, calc(100% - 11px) calc(100% - 11px), center center, 0 0;
        background-size: 100% 2.5px, 98px 98px, 98px 98px, 286px 286px, 100% 100%;
        background-repeat: no-repeat, no-repeat, no-repeat, no-repeat, no-repeat;
      }
      #${ROOT_ID} .pb-book.single > .pb-page.left {
        border-radius: 8px;
        box-shadow: 0 24px 60px rgba(0, 0, 0, 0.48);
      }
      /* Hide any legacy floating Live Q&A pill while the book reader is open */
      body:has(#${ROOT_ID}.open) #gkdBookGuruLeftBtn,
      #${ROOT_ID}.open ~ #gkdBookGuruLeftBtn {
        display: none !important;
      }
      #${ROOT_ID} .pb-page.cover {
        position: relative;
        background: #0F0B12;
        background-image: none !important;
        border: none !important;
        color: #FAF5EA;
        padding: 0;
        overflow: hidden;
      }
      #${ROOT_ID} .pb-page.cover::before { display: none !important; }
      #${ROOT_ID} .pb-page.cover::after { display: none !important; }
      #${ROOT_ID} .pb-page.cover img.pb-cov {
        position: absolute; inset: 0; z-index: 0;
        width: 100%; height: 100%;
        border: none !important; border-radius: 0; box-shadow: none; outline: none;
        object-fit: cover;
        object-position: center center;
        background: #0F0B12;
        filter: none;
        display: block;
      }
      /* Never draw HTML title/scrim/page-number over real cover artwork; show ONLY if image fails */
      #${ROOT_ID} .pb-cover-scrim,
      #${ROOT_ID} .pb-cover-overlay,
      #${ROOT_ID} .pb-page.cover .pb-num {
        display: none !important;
      }
      #${ROOT_ID} .pb-page.cover.is-fallback .pb-cover-scrim {
        display: block !important;
        position: absolute; inset: 0; z-index: 1; pointer-events: none;
        background: linear-gradient(180deg, rgba(24,14,18,0.28) 0%, rgba(28,12,16,0.78) 65%, rgba(20,8,12,0.96) 100%);
      }
      #${ROOT_ID} .pb-page.cover.is-fallback .pb-cover-overlay {
        display: flex !important;
        position: absolute; left: 0; right: 0; bottom: 0; z-index: 3;
        padding: 28px 36px 72px;
        flex-direction: column; align-items: center; text-align: center; gap: 7px;
      }
      #${ROOT_ID} .pb-motto {
        font-family: "Cinzel", serif;
        font-size: 0.66rem; letter-spacing: 0.20em; text-transform: uppercase;
        color: #E2C7B0; font-weight: 600;
        text-shadow: 0 1px 8px rgba(0, 0, 0, 0.85);
      }
      #${ROOT_ID} .pb-cover-title {
        font-family: "Libre Baskerville", "Noto Serif Tamil", Georgia, serif;
        font-size: clamp(1.08rem, 1.65vw, 1.44rem);
        line-height: 1.32; margin: 0; color: #FAF5EA; font-weight: 700;
        text-shadow: 0 2px 14px rgba(0, 0, 0, 0.88);
      }
      #${ROOT_ID} .pb-head {
        display: flex; justify-content: space-between; align-items: center; gap: 14px;
        font-family: "Cinzel", serif;
        font-size: 0.65rem; font-weight: 700; text-transform: uppercase;
        letter-spacing: 0.14em; color: #3730A3;
        padding-bottom: 9px; margin-bottom: 14px;
        border-bottom: 1px solid rgba(55, 48, 163, 0.24); flex-shrink: 0;
      }
      #${ROOT_ID} .pb-head > span:first-child { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }
      #${ROOT_ID} .pb-head > span:last-child { flex-shrink: 0; white-space: nowrap; }
      #${ROOT_ID} .pb-head.is-toc > span:first-child { flex-shrink: 0; overflow: visible; }
      #${ROOT_ID} .pb-head.is-toc > span:last-child { flex-shrink: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }
      /* Authentic Scholarly Front Matter — Page 2 (Title Page) & Page 3 (Copyright & Author's Note) */
      #${ROOT_ID} .pb-titlepage {
        flex: 1 1 auto; display: flex; flex-direction: column;
        align-items: center; justify-content: space-between; text-align: center;
        padding: 26px 14px 18px; position: relative; z-index: 2;
      }
      #${ROOT_ID} .pb-tp-kicker {
        font-family: "Cinzel", serif; font-size: 0.64rem; font-weight: 700;
        letter-spacing: 0.22em; text-transform: uppercase; color: #7C5B18;
      }
      #${ROOT_ID} .pb-tp-series {
        margin-top: 8px; font-family: "Cinzel", serif; font-size: 0.66rem;
        letter-spacing: 0.10em; color: #3730A3; font-weight: 700;
      }
      #${ROOT_ID} .pb-tp-badge {
        display: inline-block; margin-top: 10px; padding: 4px 13px; border-radius: 999px;
        border: 1px solid rgba(166, 124, 40, 0.45);
        background: rgba(166, 124, 40, 0.08);
        font-family: "Cinzel", serif; font-size: 0.60rem; font-weight: 700;
        letter-spacing: 0.12em; color: #6B4B0E; text-transform: uppercase;
      }
      #${ROOT_ID} .pb-tp-main {
        display: flex; flex-direction: column; align-items: center; gap: 12px;
        max-width: 94%;
      }
      #${ROOT_ID} .pb-tp-title {
        margin: 0; font-family: "Libre Baskerville", "Noto Serif Tamil", Georgia, serif;
        font-size: clamp(1.18rem, 1.85vw, 1.56rem); line-height: 1.32;
        color: #172554; font-weight: 700;
      }
      #${ROOT_ID} .pb-tp-sub {
        margin: 0; font-family: "Libre Baskerville", "Noto Serif Tamil", Georgia, serif;
        font-size: 0.80rem; line-height: 1.52; color: #334155; font-style: italic;
        max-width: 92%;
      }
      #${ROOT_ID} .pb-tp-rule {
        width: 72px; height: 1.5px; border: 0; margin: 2px auto;
        background: linear-gradient(90deg, transparent, #A67C28, transparent);
      }
      #${ROOT_ID} .pb-tp-scope {
        font-family: "Cinzel", serif; font-size: 0.62rem; font-weight: 700;
        letter-spacing: 0.12em; color: #0F766E; text-transform: uppercase;
      }
      #${ROOT_ID} .pb-tp-foot {
        display: flex; flex-direction: column; gap: 4px; align-items: center;
        border-top: 1px solid rgba(166, 124, 40, 0.28); padding-top: 10px; width: 82%;
      }
      #${ROOT_ID} .pb-tp-imprint {
        font-family: "Cinzel", serif; font-size: 0.66rem; font-weight: 700;
        letter-spacing: 0.18em; color: #6B4B0E; text-transform: uppercase;
      }
      #${ROOT_ID} .pb-tp-motto {
        font-family: "Cinzel", serif; font-size: 0.54rem;
        letter-spacing: 0.18em; color: #64748B; text-transform: uppercase;
      }

      #${ROOT_ID} .pb-preface {
        flex: 1 1 auto; display: flex; flex-direction: column; justify-content: space-between;
        gap: 10px; font-size: calc(0.76rem * var(--pb-scale, 1)); line-height: 1.52;
        color: #1E2B3D; position: relative; z-index: 2; padding-top: 2px;
      }
      #${ROOT_ID} .pb-pf-sec h3 {
        margin: 0 0 5px; font-family: "Cinzel", serif; font-size: 0.64rem;
        font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase;
        color: #3730A3; border-bottom: 1px solid rgba(55,48,163,0.18); padding-bottom: 3px;
      }
      #${ROOT_ID} .pb-pf-sec p {
        margin: 0 0 6px; text-align: justify; color: #1E2B3D; font-size: 0.96em;
      }
      #${ROOT_ID} .pb-pf-grid {
        display: grid; grid-template-columns: 108px 1fr; gap: 3.5px 10px;
        font-size: 0.88em; line-height: 1.42;
      }
      #${ROOT_ID} .pb-pf-grid dt {
        font-family: "Cinzel", serif; font-size: 0.78em; font-weight: 700;
        color: #6B4B0E; text-transform: uppercase; letter-spacing: 0.06em;
      }
      #${ROOT_ID} .pb-pf-grid dd { margin: 0; color: #1E2B3D; }
      #${ROOT_ID} .pb-pf-colophon {
        border-top: 1px solid rgba(166, 124, 40, 0.28); padding-top: 8px;
        text-align: center; font-size: 0.78em; color: #475569; line-height: 1.45;
      }
      #${ROOT_ID} .pb-pf-colophon strong {
        font-family: "Cinzel", serif; color: #6B4B0E; letter-spacing: 0.10em;
      }
      #${ROOT_ID} .pb-pf-list {
        margin: 4px 0 6px; padding-left: 16px; font-size: 0.90em; line-height: 1.48; color: #1E2B3D;
      }
      #${ROOT_ID} .pb-pf-list li { margin-bottom: 3px; }
      #${ROOT_ID} .pb-ack-box {
        background: rgba(166, 124, 40, 0.07);
        border: 1px solid rgba(166, 124, 40, 0.28);
        border-radius: 6px;
        padding: 9px 12px;
        font-size: 0.90em;
        line-height: 1.50;
        color: #1E2B3D;
      }
      #${ROOT_ID} .pb-ack-box strong { color: #6B4B0E; }
      #${ROOT_ID} .pb-ornament {
        text-align: center; color: #0F766E; letter-spacing: 0.34em;
        font-size: 0.80rem; margin: 2px 0 8px; flex-shrink: 0;
      }
      #${ROOT_ID} .pb-body {
        flex: 1 1 auto; min-height: 0; overflow: hidden;
        display: flex; flex-direction: column; gap: 9px;
        font-size: calc(0.84rem * var(--pb-scale, 1));
        line-height: 1.66;
        padding-bottom: 4px;
      }
      #${ROOT_ID} .pb-body h2 {
        margin: 0 0 2px; font-size: 1.18em; line-height: 1.3; color: #172554; flex-shrink: 0;
        font-family: "Libre Baskerville", "Noto Serif Tamil", Georgia, serif;
        font-weight: 700;
      }
      #${ROOT_ID} .pb-body p { margin: 0; color: #1E2B3D; flex-shrink: 0; text-align: justify; hyphens: auto; }
      #${ROOT_ID} .pb-body p.is-dropcap::first-letter {
        float: left; font-family: "Cinzel", serif; font-size: 2.9em; font-weight: 700;
        line-height: 0.82; padding: 3px 9px 0 0; color: #3730A3;
      }
      #${ROOT_ID} .pb-art {
        width: 100%; max-height: 31%; object-fit: cover; border-radius: 3px;
        border: 1px solid rgba(55, 48, 163, 0.18);
        filter: none;
        box-shadow: 0 8px 22px rgba(23, 37, 84, 0.12); flex-shrink: 0;
      }
      #${ROOT_ID} .pb-verse {
        padding: 10px 16px; border-radius: 0 8px 8px 0;
        background: rgba(15, 118, 110, 0.055);
        border-left: 3px solid #0F766E;
        border-right: none;
        font-family: "Libre Baskerville", "Noto Serif Tamil", "Tiro Tamil", serif;
        font-style: italic; text-align: left;
        color: #134E4A; font-size: 0.94em; line-height: 1.56; flex-shrink: 0;
      }
      #${ROOT_ID} .pb-note {
        padding: 9px 14px; border-radius: 8px;
        background: rgba(126, 34, 206, 0.06);
        border: 1px solid rgba(126, 34, 206, 0.20);
        border-left: 3px solid #7E22CE;
        color: #3B1D5C; font-size: 0.88em; line-height: 1.54; flex-shrink: 0;
      }
      #${ROOT_ID} .pb-page.is-toc-page .pb-head.is-toc {
        color: #581C87;
        border-bottom-color: rgba(184, 138, 45, 0.50);
      }
      #${ROOT_ID} .pb-page.is-toc-page .pb-head.is-toc > span:last-child {
        color: #6B21A8;
      }
      #${ROOT_ID} .pb-toc-hdr {
        text-align: center;
        margin: 2px 0 14px;
        flex-shrink: 0;
      }
      #${ROOT_ID} .pb-toc-hdr h2 {
        margin: 0;
        font-family: "Cormorant Garamond", "Libre Baskerville", "Noto Serif Tamil", Georgia, serif;
        font-size: clamp(1.75rem, 2.5vw, 2.18rem);
        font-weight: 700;
        letter-spacing: 0.08em;
        font-variant: small-caps;
        color: #111016;
        line-height: 1.06;
        border: none;
        padding: 0;
      }
      #${ROOT_ID} .pb-toc-rule {
        width: 64px;
        height: 1.6px;
        background: #B88A2D;
        margin: 7px auto 4px;
      }
      #${ROOT_ID} .pb-toc-orn {
        font-size: 0.72rem;
        color: #581C87;
        letter-spacing: 0.30em;
        line-height: 1;
      }
      #${ROOT_ID} .pb-toc-list {
        display: flex; flex-direction: column; justify-content: flex-start;
        gap: 15px; overflow-y: auto; scrollbar-width: none;
        padding: 2px 14px 4px; text-align: center;
      }
      #${ROOT_ID} .pb-toc-list.is-dense { gap: 10px; padding: 2px 10px 4px; }
      #${ROOT_ID} .pb-toc-list.is-very-dense { gap: 6px; padding: 0 6px 4px; }
      #${ROOT_ID} .pb-toc-list::-webkit-scrollbar { display: none; }
      #${ROOT_ID} .pb-toc-item {
        display: flex; flex-direction: column; align-items: center; justify-content: center;
        width: 100%; text-align: center; padding: 3px 8px; border-radius: 6px;
        border: none; background: transparent;
        color: #111016; font: inherit;
        cursor: pointer; transition: background 0.16s ease, transform 0.16s ease;
      }
      #${ROOT_ID} .pb-toc-item:hover {
        background: rgba(124, 58, 237, 0.06);
        transform: translateY(-1px);
      }
      #${ROOT_ID} .pb-toc-rom {
        display: inline-flex; align-items: center; gap: 9px;
        font-family: "Cinzel", serif; font-size: 0.68rem; font-weight: 700;
        letter-spacing: 0.22em; color: #581C87; margin-bottom: 1px; line-height: 1.2;
      }
      #${ROOT_ID} .pb-toc-dash {
        display: inline-block; width: 18px; height: 1.2px;
        background: #581C87; opacity: 0.68;
      }
      #${ROOT_ID} .pb-toc-title {
        font-family: "Cormorant Garamond", "Libre Baskerville", "Noto Serif Tamil", "Noto Sans Devanagari", "Noto Sans Telugu", Georgia, serif;
        font-size: 1.22em; font-weight: 700; color: #111016; line-height: 1.18;
        max-width: 96%;
      }
      #${ROOT_ID} .pb-toc-list.is-dense .pb-toc-title { font-size: 1.04em; line-height: 1.16; }
      #${ROOT_ID} .pb-toc-list.is-very-dense .pb-toc-title { font-size: 0.90em; line-height: 1.15; }
      #${ROOT_ID} .pb-toc-meta {
        font-family: "Libre Baskerville", "Noto Serif Tamil", Georgia, serif;
        font-size: 0.72em; font-style: italic; color: #4B4453; margin-top: 2px; line-height: 1.25;
      }
      #${ROOT_ID} .pb-toc-dia { color: #B88A2D; font-style: normal; margin: 0 6px; font-size: 0.85em; }
      #${ROOT_ID} .pb-toc-pg {
        color: #7C3AED; font-family: "Cinzel", serif; font-size: 0.96em;
        font-weight: 700; font-style: normal; letter-spacing: 0.06em;
        font-variant-numeric: tabular-nums;
      }
      #${ROOT_ID} .pb-toc-item:hover .pb-toc-pg { color: #581C87; }

      /* Page numbers anchored cleanly on the bottom outer edges of left & right pages */
      #${ROOT_ID} .pb-num {
        position: absolute; bottom: 18px;
        font-family: "Cinzel", serif;
        font-size: 0.72rem; font-weight: 700; letter-spacing: 0.14em;
        color: #7E22CE; pointer-events: none; z-index: 4;
      }
      #${ROOT_ID} .pb-page.left .pb-num { left: 98px; color: #3730A3; }
      #${ROOT_ID} .pb-page.right .pb-num { right: 98px; }
      #${ROOT_ID} .pb-page.cover .pb-num {
        left: 34px;
        font-family: "Libre Baskerville", serif;
        color: rgba(250, 245, 234, 0.78);
        text-shadow: 0 1px 6px rgba(0, 0, 0, 0.85);
      }
      #${ROOT_ID} .pb-book.single .pb-page.left .pb-num { display: none; }

      /* Inline Spine Controls centered right between the two page numbers (ZERO hamburger menu) */
      #${ROOT_ID} .pb-spine-controls {
        position: absolute; bottom: 8px; left: 50%; transform: translateX(-50%);
        z-index: 30;
        display: inline-flex; align-items: center; gap: 6px; flex-wrap: nowrap;
        padding: 4px 10px; border-radius: 999px;
        background: rgba(15, 23, 42, 0.72);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.18);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.34);
        color: #F8FAFC; font-size: 0.73rem;
        opacity: 0.72;
        transition: opacity 0.22s ease, background 0.22s ease;
        white-space: nowrap;
      }
      #${ROOT_ID} .pb-spine-controls:hover,
      #${ROOT_ID} .pb-spine-controls:focus-within {
        opacity: 0.98;
        background: rgba(10, 15, 28, 0.92);
      }
      #${ROOT_ID} .pb-spine-controls input[type="range"] {
        width: 96px; accent-color: #E8B844; cursor: pointer; margin: 0 2px;
      }
      #${ROOT_ID} .pb-ico-btn {
        height: 24px; min-width: 24px; padding: 0 7px; border-radius: 999px;
        border: 1px solid rgba(255, 255, 255, 0.16);
        background: rgba(255, 255, 255, 0.08); color: #F8FAFC;
        font: inherit; font-size: 0.72rem; font-weight: 700;
        cursor: pointer; display: inline-flex; align-items: center; justify-content: center;
      }
      #${ROOT_ID} .pb-ico-btn:hover { background: rgba(255, 255, 255, 0.22); }
      #${ROOT_ID} .pb-ico-btn:disabled { opacity: 0.34; cursor: default; pointer-events: none; }
      #${ROOT_ID} .pb-ico-btn.is-mode { font-size: 0.68rem; letter-spacing: 0.03em; padding: 0 8px; }
      #${ROOT_ID} .pb-ico-btn.is-mode.active { background: #E8B844; color: #160F06; border-color: #E8B844; }
      #${ROOT_ID} .pb-mode-sep { width: 1px; height: 14px; background: rgba(255,255,255,0.18); margin: 0 2px; flex-shrink: 0; }
      #${ROOT_ID} .pb-qa-wrap { position: relative; display: inline-flex; align-items: center; }
      #${ROOT_ID} .pb-qa-btn { gap: 4px; padding: 0 9px; border-color: rgba(232, 184, 68, 0.42); color: #FDE68A; }
      #${ROOT_ID} .pb-qa-btn:hover, #${ROOT_ID} .pb-qa-btn[aria-expanded="true"] { background: rgba(232, 184, 68, 0.20); border-color: #E8B844; }
      #${ROOT_ID} .pb-qa-menu {
        position: absolute; right: 0; bottom: calc(100% + 10px);
        min-width: 196px; padding: 6px; border-radius: 12px;
        background: rgba(12, 18, 32, 0.96);
        backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(232, 184, 68, 0.36);
        box-shadow: 0 14px 36px rgba(0, 0, 0, 0.56);
        display: none; flex-direction: column; gap: 2px; z-index: 40;
      }
      #${ROOT_ID} .pb-qa-menu.open { display: flex; }
      #${ROOT_ID} .pb-qa-menu button {
        width: 100%; text-align: left; padding: 7px 10px; border-radius: 8px;
        border: none; background: transparent; color: #F1F5F9;
        font: inherit; font-size: 0.74rem; font-weight: 600; cursor: pointer;
        display: flex; align-items: center; gap: 7px; white-space: nowrap;
      }
      #${ROOT_ID} .pb-qa-menu button:hover { background: rgba(232, 184, 68, 0.16); color: #FDE68A; }
      #${ROOT_ID} .pb-spine-lbl {
        min-width: 48px; text-align: center; font-weight: 600; opacity: 0.9; font-variant-numeric: tabular-nums;
      }
      #${ROOT_ID} .pb-video-panel {
        width: 100%; height: 100%; display: flex; flex-direction: column;
        background: #070B14; border-radius: 10px; overflow: hidden;
        padding: 20px 24px 56px; box-sizing: border-box; gap: 12px;
      }
      #${ROOT_ID} .pb-video-head {
        display: flex; align-items: baseline; justify-content: space-between; gap: 14px; flex-wrap: wrap;
        border-bottom: 1px solid rgba(232,184,68,0.28); padding-bottom: 8px;
      }
      #${ROOT_ID} .pb-video-head h3 {
        margin: 0; font-family: "Libre Baskerville", "Noto Serif Tamil", serif;
        font-size: 1.06rem; color: #FAF5EA; font-weight: 700;
      }
      #${ROOT_ID} .pb-video-frame-wrap {
        flex: 1 1 auto; min-height: 0; width: 100%; max-width: 1080px; margin: 0 auto;
        border-radius: 10px; overflow: hidden; background: #000;
        border: 1px solid rgba(255,255,255,0.12);
      }
      #${ROOT_ID} .pb-video-frame-wrap iframe { width: 100%; height: 100%; border: 0; display: block; }
      #${ROOT_ID} .pb-video-links {
        display: flex; align-items: center; justify-content: center; gap: 12px; flex-wrap: wrap;
      }
      #${ROOT_ID} .pb-video-links a {
        color: #F6DE9C; text-decoration: none; font-size: 0.78rem; font-weight: 600;
        padding: 5px 12px; border-radius: 999px; border: 1px solid rgba(232,184,68,0.34);
        background: rgba(232,184,68,0.08);
      }
      #${ROOT_ID} .pb-video-links a:hover { background: rgba(232,184,68,0.18); }

      @media (max-width: 820px) {
        #${ROOT_ID} { padding: 8px; }
        #${ROOT_ID} .pb-scene { width: 98vw; height: 94vh; }
        #${ROOT_ID} .pb-book { grid-template-columns: 1fr; }
        #${ROOT_ID} .pb-book::after, #${ROOT_ID} .pb-navaratna-spine { display: none; }
        #${ROOT_ID} .pb-royal-bm { right: 20px; top: 2px; transform: scale(0.9); transform-origin: top right; }
        #${ROOT_ID} .pb-om-lotus-wm { width: 210px; height: 210px; }
        #${ROOT_ID} .pb-book:not(.single) > .pb-page.left:not(.cover),
        #${ROOT_ID} .pb-book:not(.single) > .pb-page.right:not(.cover) {
          background-image:
            linear-gradient(90deg, #9A6E1C 0%, #E7C462 30%, #FBF0B6 50%, #C5942E 72%, #8A6114 100%),
            url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20120%20120%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.35%22%20stroke-linecap=%22round%22%3E%3Cpath%20d=%22M5%205%20H90%20M5%205%20V90%22%20stroke-width=%221.2%22/%3E%3Cpath%20d=%22M11%2011%20H66%20M11%2011%20V66%22%20stroke-width=%220.6%22/%3E%3Cpath%20d=%22M18%2018%20C34%2010%2048%2022%2040%2038%20C32%2052%2014%2042%2018%2028%20C20%2022%2028%2020%2032%2026%20C35%2030%2030%2036%2026%2033%22%20stroke-width=%221.1%22/%3E%3Cpath%20d=%22M48%2014%20C60%2012%2068%2020%2060%2026%20C53%2031%2046%2024%2050%2018%22%20stroke-width=%220.88%22/%3E%3Cpath%20d=%22M14%2048%20C12%2060%2020%2068%2026%2060%20C31%2053%2024%2046%2018%2050%22%20stroke-width=%220.88%22/%3E%3Ccircle%20cx=%2278%22%20cy=%2210%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3Ccircle%20cx=%2210%22%20cy=%2278%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3C/svg%3E"),
            url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20120%20120%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.35%22%20stroke-linecap=%22round%22%3E%3Cg%20transform=%22translate(120%200)%20scale(-1%201)%22%3E%3Cpath%20d=%22M5%205%20H90%20M5%205%20V90%22%20stroke-width=%221.2%22/%3E%3Cpath%20d=%22M11%2011%20H66%20M11%2011%20V66%22%20stroke-width=%220.6%22/%3E%3Cpath%20d=%22M18%2018%20C34%2010%2048%2022%2040%2038%20C32%2052%2014%2042%2018%2028%20C20%2022%2028%2020%2032%2026%20C35%2030%2030%2036%2026%2033%22%20stroke-width=%221.1%22/%3E%3Cpath%20d=%22M48%2014%20C60%2012%2068%2020%2060%2026%20C53%2031%2046%2024%2050%2018%22%20stroke-width=%220.88%22/%3E%3Cpath%20d=%22M14%2048%20C12%2060%2020%2068%2026%2060%20C31%2053%2024%2046%2018%2050%22%20stroke-width=%220.88%22/%3E%3Ccircle%20cx=%2278%22%20cy=%2210%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3Ccircle%20cx=%2210%22%20cy=%2278%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3C/g%3E%3C/svg%3E"),
            url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20120%20120%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.35%22%20stroke-linecap=%22round%22%3E%3Cg%20transform=%22translate(0%20120)%20scale(1%20-1)%22%3E%3Cpath%20d=%22M5%205%20H90%20M5%205%20V90%22%20stroke-width=%221.2%22/%3E%3Cpath%20d=%22M11%2011%20H66%20M11%2011%20V66%22%20stroke-width=%220.6%22/%3E%3Cpath%20d=%22M18%2018%20C34%2010%2048%2022%2040%2038%20C32%2052%2014%2042%2018%2028%20C20%2022%2028%2020%2032%2026%20C35%2030%2030%2036%2026%2033%22%20stroke-width=%221.1%22/%3E%3Cpath%20d=%22M48%2014%20C60%2012%2068%2020%2060%2026%20C53%2031%2046%2024%2050%2018%22%20stroke-width=%220.88%22/%3E%3Cpath%20d=%22M14%2048%20C12%2060%2020%2068%2026%2060%20C31%2053%2024%2046%2018%2050%22%20stroke-width=%220.88%22/%3E%3Ccircle%20cx=%2278%22%20cy=%2210%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3Ccircle%20cx=%2210%22%20cy=%2278%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3C/g%3E%3C/svg%3E"),
            url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20120%20120%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.35%22%20stroke-linecap=%22round%22%3E%3Cg%20transform=%22translate(120%20120)%20scale(-1%20-1)%22%3E%3Cpath%20d=%22M5%205%20H90%20M5%205%20V90%22%20stroke-width=%221.2%22/%3E%3Cpath%20d=%22M11%2011%20H66%20M11%2011%20V66%22%20stroke-width=%220.6%22/%3E%3Cpath%20d=%22M18%2018%20C34%2010%2048%2022%2040%2038%20C32%2052%2014%2042%2018%2028%20C20%2022%2028%2020%2032%2026%20C35%2030%2030%2036%2026%2033%22%20stroke-width=%221.1%22/%3E%3Cpath%20d=%22M48%2014%20C60%2012%2068%2020%2060%2026%20C53%2031%2046%2024%2050%2018%22%20stroke-width=%220.88%22/%3E%3Cpath%20d=%22M14%2048%20C12%2060%2020%2068%2026%2060%20C31%2053%2024%2046%2018%2050%22%20stroke-width=%220.88%22/%3E%3Ccircle%20cx=%2278%22%20cy=%2210%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3Ccircle%20cx=%2210%22%20cy=%2278%22%20r=%221.65%22%20fill=%22%23A67C28%22%20stroke=%22none%22/%3E%3C/g%3E%3C/svg%3E"),
            url("data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20260%20260%22%20fill=%22none%22%20stroke=%22%23A67C28%22%20stroke-opacity=%220.25%22%3E%3Ccircle%20cx=%22130%22%20cy=%22130%22%20r=%22118%22%20stroke-width=%220.7%22%20stroke-dasharray=%223%203%22/%3E%3Ccircle%20cx=%22130%22%20cy=%22130%22%20r=%22102%22%20stroke-width=%221.15%22/%3E%3Cg%20transform=%22rotate(0.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(22.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(45.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(67.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(90.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(112.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(135.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(157.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(180.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(202.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(225.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(247.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(270.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(292.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(315.0%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Cg%20transform=%22rotate(337.5%20130%20130)%22%3E%3Cpath%20d=%22M130%2032%20C137%2045%20137%2052%20130%2058%20C123%2052%20123%2045%20130%2032%20Z%22%20stroke-width=%220.8%22/%3E%3C/g%3E%3Ccircle%20cx=%22130%22%20cy=%22130%22%20r=%2272%22%20stroke-width=%221.05%22/%3E%3Cpolygon%20points=%22130%2C62%20188%2C164%2072%2C164%22%20stroke-width=%221.1%22/%3E%3Cpolygon%20points=%22130%2C198%2072%2C96%20188%2C96%22%20stroke-width=%221.1%22/%3E%3Cpolygon%20points=%22130%2C80%20172%2C154%2088%2C154%22%20stroke-width=%220.8%22/%3E%3Cpolygon%20points=%22130%2C180%2088%2C106%20172%2C106%22%20stroke-width=%220.8%22/%3E%3Ccircle%20cx=%22130%22%20cy=%22130%22%20r=%224.2%22%20fill=%22%23A67C28%22%20fill-opacity=%220.30%22%20stroke=%22none%22/%3E%3C/svg%3E"),
            linear-gradient(165deg, #F5F8FC 0%, #EDF3F9 100%);
          background-position: 0 0, 11px 11px, calc(100% - 11px) 11px, 11px calc(100% - 11px), calc(100% - 11px) calc(100% - 11px), center center, 0 0;
          background-size: 100% 2.5px, 84px 84px, 84px 84px, 84px 84px, 84px 84px, 220px 220px, 100% 100%;
          background-repeat: no-repeat, no-repeat, no-repeat, no-repeat, no-repeat, no-repeat, no-repeat;
        }
        #${ROOT_ID} .pb-book:not(.single) > .pb-page.left:not(.cover)::after,
        #${ROOT_ID} .pb-book:not(.single) > .pb-page.right:not(.cover)::after {
          inset: 7px; border: 1px solid rgba(166, 124, 40, 0.34); border-radius: 4px;
        }
        #${ROOT_ID} .pb-book { padding: 4px; border-radius: 11px; }
        #${ROOT_ID} .pb-page { padding: 20px 20px 52px; }
        #${ROOT_ID} .pb-page.left .pb-num { left: 20px; }
        #${ROOT_ID} .pb-page.right .pb-num { right: 20px; }
        #${ROOT_ID} .pb-spine-controls { gap: 4px; padding: 4px 7px; max-width: calc(100% - 12px); }
        #${ROOT_ID} .pb-spine-controls input[type="range"] { display: none; }
        #${ROOT_ID} .pb-ico-btn { min-width: 22px; height: 24px; padding: 0 5px; font-size: 0.68rem; }
        #${ROOT_ID} .pb-spine-lbl { min-width: 34px; font-size: 0.68rem; }
      }
    `;
    document.head.appendChild(st);
  }

  const esc = (s) =>
    String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

  const getLang = () => document.documentElement.dataset.lang || "en";

  // === Per-book hash-keyed gzipped prose i18n (matches univ-portal.js 100%) ===
  const PROSE_I18N_CACHE = {};
  const PROSE_I18N_PROMISE = {};
  function hashProseKey(s) {
    const norm = String(s || "").replace(/\s+/g, " ").trim();
    let h1 = 0x811c9dc5 | 0;
    let h2 = 0x9e3779b9 | 0;
    for (let i = 0; i < norm.length; i++) {
      const c = norm.charCodeAt(i);
      h1 = Math.imul(h1 ^ c, 0x01000193);
      h2 = Math.imul(h2 ^ (c + i), 0x85ebca6b);
    }
    return (h1 >>> 0).toString(36) + "_" + (h2 >>> 0).toString(36);
  }
  async function fetchMaybeGzJson(gzUrl, rawUrl) {
    if (typeof DecompressionStream !== "undefined") {
      try {
        const r = await fetch(gzUrl);
        if (r.ok && r.body) {
          const ds = new DecompressionStream("gzip");
          const txt = await new Response(r.body.pipeThrough(ds)).text();
          return JSON.parse(txt);
        }
      } catch {}
    }
    try {
      const r2 = await fetch(rawUrl);
      if (r2.ok) return await r2.json();
    } catch {}
    return {};
  }
  function ensureBookProseI18n(bookKey, lang) {
    if (!bookKey || lang === "ta") return Promise.resolve({});
    if (lang !== "en" && lang !== "hi" && lang !== "te") return Promise.resolve({});
    const ck = `${lang}:${bookKey}`;
    if (PROSE_I18N_CACHE[ck]) return Promise.resolve(PROSE_I18N_CACHE[ck]);
    if (PROSE_I18N_PROMISE[ck]) return PROSE_I18N_PROMISE[ck];
    const base = (window.GKD_PORTAL_BASE || window.VWA_ROOT || ".").replace(/\/+$/, "");
    const encBk = encodeURIComponent(bookKey);
    const gzUrl = `${base}/data/books/i18n/${lang}/book${encBk}.json.gz?v=25.0`;
    const rawUrl = `${base}/data/books/i18n/${lang}/book${encBk}.json?v=25.0`;
    PROSE_I18N_PROMISE[ck] = fetchMaybeGzJson(gzUrl, rawUrl)
      .then((d) => {
        PROSE_I18N_CACHE[ck] = d || {};
        return PROSE_I18N_CACHE[ck];
      })
      .catch(() => {
        PROSE_I18N_CACHE[ck] = {};
        return {};
      });
    return PROSE_I18N_PROMISE[ck];
  }
  function trProse(s, langOverride) {
    if (s == null || s === "") return "";
    const str = String(s);
    const l = langOverride || getLang();
    if (l === "ta" || !state.key) return str;
    const tbl = PROSE_I18N_CACHE[`${l}:${state.key}`];
    if (tbl) {
      const hit = tbl[hashProseKey(str)];
      if (hit) return String(hit);
    }
    return str;
  }
  function locLabel(k, lang) {
    const M = {
      padavurai: { en: "Word Meaning", ta: "பதவுரை", hi: "पदार्थ", te: "పదార్థం" },
      meaning: { en: "Meaning", ta: "பொருள்", hi: "अर्थ", te: "అర్థం" },
      moral: { en: "Moral", ta: "நீதி", hi: "शिक्षा", te: "నీతి" },
      source: { en: "Source", ta: "ஆதாரம்", hi: "स्रोत", te: "మూలం" },
      kadamai: { en: "Duty", ta: "கடமை", hi: "कर्तव्य", te: "కర్తవ్యం" },
      kattuppadu: { en: "Discipline", ta: "கட்டுப்பாடு", hi: "अनुशासन", te: "క్రమశిక్షణ" },
      kanniyam: { en: "Dignity", ta: "கண்ணியம்", hi: "गरिमा", te: "గౌరవం" },
    };
    return (M[k] && (M[k][lang] || M[k].en)) || k;
  }

  const pickLoc = (obj, baseKey, fallback = "") => {
    const l = getLang();
    if (!obj) return fallback;
    return obj[`${baseKey}_${l}`] || obj[`${baseKey}_en`] || obj[`${baseKey}_ta`] || fallback;
  };

  function chapterImgUrl(les) {
    if (!les) return "";
    const raw = les.image || les.image_2 || "";
    if (!raw) return "";
    if (/^https?:\/\//.test(raw)) return raw;
    if (String(raw).startsWith("recovery/")) {
      return `${MEDIA_BASE}/assets/${String(raw).replace(/\.[^.]+$/, ".jpg")}`;
    }
    if (String(raw).startsWith("chapters/")) {
      return `${MEDIA_BASE}/assets/${String(raw).replace(/\.[^.]+$/, ".jpg")}`;
    }
    return `${MEDIA_BASE}/assets/chapters/${String(raw).replace(/\.[^.]+$/, ".jpg")}`;
  }

  function coverUrl(bookKey, bookMeta) {
    const l = getLang();
    if (bookMeta && bookMeta.coverUrlOverride) return bookMeta.coverUrlOverride;
    if (bookMeta && bookMeta.isCourse && bookMeta.num) {
      return `${MEDIA_BASE}/assets/covers/courses/${encodeURIComponent(l)}/course_${encodeURIComponent(bookMeta.num)}_${encodeURIComponent(l)}.jpg`;
    }
    const kn = parseInt(bookKey, 10);
    const cb = String(bookKey) === "A"
      ? (l === "ta" ? "?v=19.0" : (l === "en" ? "?v=17.0" : "?v=20.0"))
      : (!isNaN(kn) && kn >= 601 && kn <= 710 ? "?v=clean2" : "");
    return `${MEDIA_BASE}/assets/covers/${encodeURIComponent(l)}/book_${encodeURIComponent(bookKey)}_${encodeURIComponent(l)}.jpg${cb}`;
  }

  function coverFallbackUrl(bookKey, bookMeta) {
    if (bookMeta && bookMeta.coverFallbackOverride) return bookMeta.coverFallbackOverride;
    if (bookMeta && bookMeta.isCourse && bookMeta.num) {
      return `${MEDIA_BASE}/assets/covers/courses/en/course_${encodeURIComponent(bookMeta.num)}_en.jpg`;
    }
    const kn = parseInt(bookKey, 10);
    const cb = !isNaN(kn) && kn >= 601 && kn <= 710 ? "?v=clean2" : "";
    return `${MEDIA_BASE}/assets/covers/en/book_${encodeURIComponent(bookKey)}_en.jpg${cb}`;
  }

  function buildPages(bookMeta, bookData) {
    const title = pickLoc(bookData, "title", pickLoc(bookMeta, "title", `Book ${bookMeta.key}`));
    const chapters = Array.isArray(bookData && bookData.chapters) ? bookData.chapters : [];
    const pages = [];

    pages.push({
      type: "cover",
      headerLeft: "",
      headerRight: "",
      title,
      cover: coverUrl(bookMeta.key, bookMeta),
      coverFallback: coverFallbackUrl(bookMeta.key, bookMeta),
    });

    const lLangFm = getLang();
    const altTitle = lLangFm === "en"
      ? (bookData.title_ta || bookMeta.title_ta || "")
      : (bookData.title_en || bookMeta.title_en || "");
    const subtitleRaw = lLangFm === "ta"
      ? (bookData.subtitle_ta || bookMeta.subtitle_ta || bookData.subtitle_en || bookMeta.subtitle_en || "")
      : (bookData.subtitle_en || bookMeta.subtitle_en || bookData.desc_en || bookMeta.desc_en || "");
    const seriesLabel = lLangFm === "ta"
      ? (bookData.series_ta || bookMeta.series_ta || bookData.series || bookMeta.series || "")
      : (bookData.series || bookMeta.series || "");
    const editionBadge = (bookData.volume_no && bookData.total_volumes)
      ? `Volume ${bookData.volume_no} of ${bookData.total_volumes} · Book ${bookMeta.key}`
      : (bookData.edition_badge || bookMeta.edition_badge || (bookData.tier || bookMeta.tier ? `${bookData.tier || bookMeta.tier} Edition` : `Book ${bookMeta.key}`));
    const totalLessons = chapters.reduce((s, c) => s + ((Array.isArray(c.lessons) && c.lessons.length) ? c.lessons.length : 1), 0);
    const sourcesLine = bookData.sources_line || bookMeta.sources_line || "";
    const stageLine = (lLangFm === "ta" ? (bookData.stage_ta || bookMeta.stage_ta) : (bookData.stage_en || bookMeta.stage_en || bookData.stage_ta)) || "";

    // Helper: parse distinct sources cleanly for Acknowledgements page
    const rawSources = String(sourcesLine || "").trim();
    const parsedSources = rawSources
      ? rawSources
          .split(/\s*(?:;|•|·|\||\u2022|\u00b7|,|\band\b|\s+&\s+)\s*/i)
          .map((s) => s.replace(/^[\s\-–—]+|[\s\-–—.]+$/g, "").trim())
          .filter((s) => s.length >= 3)
      : [];
    const seenSrc = new Set();
    const uniqueSources = parsedSources.filter((s) => {
      const k = s.toLowerCase();
      if (seenSrc.has(k)) return false;
      seenSrc.add(k);
      return true;
    });
    if (!uniqueSources.length) {
      uniqueSources.push("Classical Vedic, Tamil, Sanskrit & Indian Canonical Lineage");
    }

    // Helper: build rich content-focused overview from chapters (NOT author bio)
    const chHighlights = chapters.slice(0, 8).map((c, idx) => {
      const cn = c.num || idx + 1;
      const ct = pickLoc(c, "title", `Chapter ${cn}`);
      return `Ch.${cn}: ${ct}`;
    });
    const cleanSubtitle = String(subtitleRaw || "").trim();
    const cleanStage = String(stageLine || "").trim();
    const showStage = cleanStage && cleanStage.toLowerCase() !== cleanSubtitle.toLowerCase() &&
      !cleanSubtitle.toLowerCase().includes(cleanStage.toLowerCase().slice(0, 40));

    // Page 2 (Right of Cover): Authentic Title / Half-Title Page
    pages.push({
      type: "titlepage",
      title,
      altTitle: altTitle && altTitle !== title ? altTitle : "",
      subtitle: cleanSubtitle,
      series: seriesLabel,
      badge: editionBadge,
      scope: `${chapters.length || 1} Chapters · ${totalLessons} Lessons · EN · TA · HI · TE`,
    });

    // Page 3 (Left): About This Book (rich content-focused overview, NOT author)
    pages.push({
      type: "about",
      headerLeft: "ABOUT THIS BOOK",
      headerRight: `BOOK ${bookMeta.key}`,
      bookKey: String(bookMeta.key || ""),
      title,
      series: seriesLabel || "Guru Kula Desam Core Library",
      edition: (bookData.edition === "unabridged_scholarly" || bookMeta.edition === "unabridged_scholarly")
        ? "Unabridged Scholarly Folio Edition"
        : ((bookData.edition === "essence" || bookMeta.edition === "essence") ? "Complete Essence Edition" : (bookData.tier || bookMeta.tier || "Illustrated Educational Edition")),
      badge: editionBadge,
      extent: `${chapters.length || 1} Chapters · ${totalLessons} Structured Lessons${bookMeta.pages ? ` · ${bookMeta.pages} Print Pages` : ""}`,
      overview: cleanSubtitle
        ? `${cleanSubtitle}${/[.!?।]$/.test(cleanSubtitle) ? "" : "."} Inside this volume, readers move calmly through ${chapters.length || 1} structured chapter${chapters.length === 1 ? "" : "s"} and ${totalLessons} lesson${totalLessons === 1 ? "" : "s"}, uniting original verses, plain-language meaning, narrative context, and reflective study notes.`
        : `This volume guides readers through ${chapters.length || 1} structured chapter${chapters.length === 1 ? "" : "s"} and ${totalLessons} lesson${totalLessons === 1 ? "" : "s"}, presenting original source teachings alongside clear explanations, stories, and practical reflection for everyday living.`,
      highlights: chHighlights,
      extraChapterCount: Math.max(0, chapters.length - chHighlights.length),
      stage: showStage ? cleanStage : "",
    });

    // Page 4 (Right): Acknowledgements & Reading Intent (before Table of Contents)
    pages.push({
      type: "acknowledgements",
      headerLeft: "ACKNOWLEDGEMENTS",
      headerRight: "SOURCES & INTENT",
      title,
      sourcesList: uniqueSources,
      sourcesRaw: rawSources,
      bookKey: String(bookMeta.key || ""),
    });

    // Page 5 (Left): Table of Contents (body page numbering starts at p.1 right AFTER TOC!)
    const tocIdx = pages.length;
    pages.push({ type: "toc", headerLeft: "TABLE OF CONTENTS", headerRight: title, toc: [] });

    const tocEntries = [];
    chapters.forEach((ch, ci) => {
      const chNum = ch.num || ci + 1;
      const chTitle = pickLoc(ch, "title", `Chapter ${chNum}`);
      tocEntries.push({ chNum, chTitle, lessonCount: (Array.isArray(ch.lessons) && ch.lessons.length) ? ch.lessons.length : 1, pageNum: pages.length - tocIdx, targetIdx: pages.length });

      const lessons = Array.isArray(ch.lessons) && ch.lessons.length ? ch.lessons : [ch];
      lessons.forEach((les, li) => {
        const lTitle = pickLoc(les, "title", chTitle);
        const lNum = les.num || les.code || `${chNum}.${li + 1}`;
        const lLang = getLang();
        const locParas = les[`body_paragraphs_${lLang}`] || les[`body_paragraphs_en`] || les.story_paragraphs || les.exposition_paragraphs || [];
        const expArr = Array.isArray(les.exposition_paragraphs) ? les.exposition_paragraphs.filter(Boolean) : [];
        const stArr = Array.isArray(les.story_paragraphs) ? les.story_paragraphs.filter(Boolean) : [];
        const isRich = !bookMeta.isCourse && (
          expArr.length >= 2 ||
          (les.sacred_text_study && typeof les.sacred_text_study === "object") ||
          (Array.isArray(les.scholarly_reading) && les.scholarly_reading.length > 0) ||
          stArr.join(" ").length > 680
        );
        const verse = lLang === "ta"
          ? (les.verse_ta || pickLoc(les, "verse", ""))
          : (pickLoc(les, "verse", "") || les.translit || les.verse_en || "");
        const note = pickLoc(les, "note", "") || trProse(les.story_moral || les.key_takeaway || "", lLang);

        const lessonMeta = { chNum: String(chNum), lessonNum: li + 1, lessonCode: String(lNum) };
        if (isRich) {
          // Multi-page zero-truncation Oxford Folio expansion (matches print PDF + 4-lang prose i18n!)
          const hL = `CH. ${chNum} · ${chTitle}`;
          const padavTxt = les.padavurai ? trProse(les.padavurai, lLang) : "";
          const meanTxt = les.meaning ? trProse(les.meaning, lLang) : "";
          const padav = padavTxt ? `<p><strong>${esc(locLabel("padavurai", lLang))}:</strong> ${esc(padavTxt)}</p>` : "";
          const mean = meanTxt ? `<p><strong>${esc(locLabel("meaning", lLang))}:</strong> ${esc(meanTxt)}</p>` : "";
          const srcTxt = les.source ? trProse(les.source, lLang) : "";
          pages.push({
            type: "lesson", headerLeft: hL, headerRight: `${lNum} · VERSE`, title: lTitle,
            ...lessonMeta,
            img: chapterImgUrl(les), verse: String(les.verse_ta || verse || ""),
            rawHtml: `${les.translit ? `<p style="font-style:italic;color:#475569;font-size:0.86em;">${esc(les.translit)}</p>` : ""}${padav}${mean}`,
            note: srcTxt ? `${locLabel("source", lLang)}: ${srcTxt}` : "",
          });
          for (let ei = 0; ei < expArr.length; ei += 2) {
            pages.push({
              type: "lesson", headerLeft: hL, headerRight: `${lNum} · EXPOSITION`, title: lTitle,
              rawHtml: expArr.slice(ei, ei + 2).map((p) => `<p>${esc(trProse(p, lLang))}</p>`).join(""),
              note: (ei + 2 >= expArr.length && les.key_takeaway) ? trProse(les.key_takeaway, lLang) : "",
            });
          }
          const dupSt = stArr.length > 0 && expArr.length > 0 && stArr[0].slice(0, 120) === expArr[0].slice(0, 120);
          if (stArr.length && !dupSt) {
            const stMoral = les.story_moral ? trProse(les.story_moral, lLang) : "";
            pages.push({
              type: "lesson", headerLeft: hL, headerRight: `${lNum} · STORY`,
              title: les.story_title ? trProse(les.story_title, lLang) : lTitle,
              rawHtml: stArr.map((p) => `<p>${esc(trProse(p, lLang))}</p>`).join(""),
              note: stMoral ? `${locLabel("moral", lLang)}: ${stMoral}` : "",
            });
          }
          const sts = les.sacred_text_study;
          if (sts && typeof sts === "object") {
            const wbw = Array.isArray(sts.word_by_word) ? `<ul style="margin:2px 0 4px 16px;font-size:0.85em;">${sts.word_by_word.map((w) => `<li>${esc(trProse(w, lLang))}</li>`).join("")}</ul>` : "";
            const dc = (Array.isArray(sts.deep_commentary) ? sts.deep_commentary : []).map((p) => `<p style="font-size:0.88em;">${esc(trProse(p, lLang))}</p>`).join("");
            pages.push({
              type: "lesson", headerLeft: hL, headerRight: `${lNum} · STUDY`,
              title: `Sacred Text Study (${sts.text_type_ta ? trProse(sts.text_type_ta, lLang) : ""})`,
              rawHtml: `${sts.stanzas_en ? `<div class="pb-verse" style="font-size:0.86em;">${esc(sts.stanzas_en)}</div>` : ""}${wbw}${dc}`,
              note: sts.recitation_note ? trProse(sts.recitation_note, lLang) : "",
            });
          }
          const sr = Array.isArray(les.scholarly_reading) ? les.scholarly_reading : [];
          if (sr.length) {
            const d3 = les.duty_3ds || {};
            const d3Note = (d3.kadamai || d3.kattuppadu || d3.kanniyam)
              ? `${locLabel("kadamai", lLang)}: ${trProse(d3.kadamai || "", lLang)} | ${locLabel("kattuppadu", lLang)}: ${trProse(d3.kattuppadu || "", lLang)} | ${locLabel("kanniyam", lLang)}: ${trProse(d3.kanniyam || "", lLang)}`
              : "";
            const renderSr = (list) => list.map((s) => `<p style="font-weight:700;color:#6B1D2A;margin-top:6px;">${esc(trProse(s.heading_ta || "", lLang))}</p>${(s.paragraphs || []).map((p) => `<p style="font-size:0.90em;line-height:1.56;">${esc(trProse(p, lLang))}</p>`).join("")}`).join("");
            if (sr.length >= 2) {
              const weights = sr.map((s) => String(s.heading_ta || "").length + (Array.isArray(s.paragraphs) ? s.paragraphs.reduce((acc, p) => acc + String(p || "").length, 0) : 0) + String(s.callout_ta || "").length + 40);
              const totalW = weights.reduce((a, b) => a + b, 0);
              let accW = 0, splitIdx = 1;
              for (let i = 0; i < sr.length - 1; i++) {
                accW += weights[i];
                splitIdx = i + 1;
                if (accW >= totalW * 0.48) break;
              }
              const part1 = sr.slice(0, splitIdx);
              const part2 = sr.slice(splitIdx);
              pages.push({
                type: "lesson", headerLeft: hL, headerRight: `${lNum} · ESSAYS I`,
                title: "Scholarly Reading (1/2)",
                rawHtml: renderSr(part1),
                note: "",
              });
              pages.push({
                type: "lesson", headerLeft: hL, headerRight: `${lNum} · ESSAYS II`,
                title: "Scholarly Reading & 3Ds (2/2)",
                rawHtml: renderSr(part2),
                note: d3Note,
              });
            } else {
              pages.push({
                type: "lesson", headerLeft: hL, headerRight: `${lNum} · ESSAYS`,
                title: "Scholarly Reading & 3Ds",
                rawHtml: renderSr(sr),
                note: d3Note,
              });
            }
          }
          if (les.questions && les.question_answers) {
            const qrows = ["what","how","who","when","where","why","while"]
              .filter((qk) => les.questions[qk])
              .map((qk) => `<li style="margin-bottom:3px;"><strong>${qk.toUpperCase()}:</strong> ${esc(trProse(les.questions[qk], lLang))} — <em>${esc(trProse(les.question_answers[qk] || "", lLang))}</em></li>`).join("");
            pages.push({
              type: "lesson", headerLeft: hL, headerRight: `${lNum} · 7W Q&A`,
              title: "Seven-W Inquiry",
              rawHtml: `<ul style="margin:0 0 0 16px;padding:0;font-size:0.82em;line-height:1.42;">${qrows}</ul>`,
              note: trProse(les.activity || les.parent_note || "", lLang),
            });
          }
          return;
        }

        const paras = Array.isArray(locParas) ? locParas : [];
        const bodyTxt = paras.length
          ? paras.map((p) => trProse(p, lLang)).join(" ")
          : trProse(pickLoc(les, "body", "") || les.story || les.explanation || les.meaning || "", lLang);
        pages.push({
          type: "lesson",
          headerLeft: `CH. ${chNum} · ${chTitle}`,
          headerRight: String(lNum),
          title: lTitle,
          ...lessonMeta,
          img: chapterImgUrl(les),
          verse: String(verse || ""),
          body: String(bodyTxt || ""),
          note: String(note || ""),
        });
      });
    });

    pages[tocIdx].toc = tocEntries;
    return pages;
  }

  function renderPageHtml(pg, num, side) {
    if (!pg) return `<div class="pb-page ${side}" style="visibility:hidden;pointer-events:none;"></div>`;
    if (pg.type === "cover") {
      const fbEsc = esc(pg.coverFallback || "");
      return `
        <div class="pb-page ${side} cover${pg.cover ? "" : " is-fallback"}" data-side="${side}">
          ${pg.cover ? `<img class="pb-cov" src="${esc(pg.cover)}" data-fb="${fbEsc}" onerror="if(this.dataset.fb && !this.dataset.tried){this.dataset.tried='1';this.src=this.dataset.fb;}else{this.style.display='none';this.parentNode.classList.add('is-fallback');}" alt="${esc(pg.title)}" loading="eager">` : ""}
          <div class="pb-cover-scrim"></div>
          <div class="pb-cover-overlay">
            <div class="pb-motto">Duty. &nbsp;Dignity. &nbsp;Discipline. &nbsp;Divinity.</div>
            <h2 class="pb-cover-title">${esc(pg.title)}</h2>
          </div>
        </div>`;
    }
    if (pg.type === "titlepage") {
      return `
        <div class="pb-page ${side}" data-side="${side}">
          <div class="pb-titlepage">
            <div>
              <div class="pb-tp-kicker">Guru Kula Desam · Vedic Wisdom Institute</div>
              ${pg.series ? `<div class="pb-tp-series">${esc(pg.series)}</div>` : ""}
              ${pg.badge ? `<div class="pb-tp-badge">${esc(pg.badge)}</div>` : ""}
            </div>
            <div class="pb-tp-main">
              <hr class="pb-tp-rule">
              <h1 class="pb-tp-title">${esc(pg.title)}</h1>
              ${pg.altTitle ? `<p class="pb-tp-sub" style="font-style:normal;color:#3730A3;font-size:0.86rem;">${esc(pg.altTitle)}</p>` : ""}
              <div class="pb-ornament" style="margin:2px 0;">· ✦ ·</div>
              ${pg.subtitle ? `<p class="pb-tp-sub">${esc(pg.subtitle.slice(0, 220))}</p>` : ""}
              <div class="pb-tp-scope">${esc(pg.scope)}</div>
              <hr class="pb-tp-rule">
            </div>
            <div class="pb-tp-foot">
              <div class="pb-tp-imprint">Published by Guru Kula Desam | Vedic Wisdom Institute</div>
              <div class="pb-tp-motto">Duty · Dignity · Discipline · Divinity</div>
            </div>
          </div>
        </div>`;
    }
    if (pg.type === "about" || pg.type === "preface") {
      const hlItems = Array.isArray(pg.highlights) && pg.highlights.length
        ? `<ul class="pb-pf-list">${pg.highlights.map((h) => `<li>${esc(h)}</li>`).join("")}${pg.extraChapterCount ? `<li style="color:#64748B;font-style:italic;">…and ${pg.extraChapterCount} more chapter${pg.extraChapterCount === 1 ? "" : "s"} inside</li>` : ""}</ul>`
        : "";
      return `
        <div class="pb-page ${side}" data-side="${side}">
          <div class="pb-head"><span>${esc(pg.headerLeft || "ABOUT THIS BOOK")}</span><span>${esc(pg.headerRight || "")}</span></div>
          <div class="pb-preface">
            <div class="pb-pf-sec">
              <h3>About This Book</h3>
              <p>${esc(pg.overview || pg.note || "")}</p>
              ${pg.stage ? `<p style="font-size:0.88em;color:#475569;"><em>Reading Focus:</em> ${esc(pg.stage)}</p>` : ""}
            </div>
            ${hlItems ? `<div class="pb-pf-sec"><h3>What Is Inside</h3>${hlItems}</div>` : ""}
            <div class="pb-pf-sec">
              <h3>Edition Summary</h3>
              <dl class="pb-pf-grid">
                <dt>Catalog ID</dt><dd>Book ${esc(pg.bookKey)}${pg.badge ? ` (${esc(pg.badge)})` : ""}</dd>
                <dt>Series</dt><dd>${esc(pg.series)}</dd>
                <dt>Edition</dt><dd>${esc(pg.edition)}</dd>
                <dt>Contents</dt><dd>${esc(pg.extent)}</dd>
                <dt>Languages</dt><dd>English · தமிழ் · हिन्दी · తెలుగు</dd>
                <dt>Publisher</dt><dd>Published by Guru Kula Desam | Vedic Wisdom Institute</dd>
              </dl>
            </div>
            <div class="pb-pf-sec">
              <h3>How to Read This Folio</h3>
              <p style="font-size:0.88em;">Take one chapter at a time—read the root verse, reflect on the story and meaning, and open the <strong>Q&amp;A ▾</strong> menu in the bottom controls bar whenever you wish to ask a question, summarize a page, or try a short quiz.</p>
            </div>
          </div>
        </div>`;
    }
    if (pg.type === "acknowledgements") {
      const sList = Array.isArray(pg.sourcesList) && pg.sourcesList.length
        ? pg.sourcesList
        : ["Classical Vedic, Tamil, Sanskrit & Indian Canonical Lineage"];
      return `
        <div class="pb-page ${side}" data-side="${side}">
          <div class="pb-head"><span>${esc(pg.headerLeft || "ACKNOWLEDGEMENTS")}</span><span>${esc(pg.headerRight || "SOURCES & INTENT")}</span></div>
          <div class="pb-preface">
            <div class="pb-pf-sec">
              <h3>Acknowledgements &amp; Gratitude to Our Sources</h3>
              <p>With deep humility and heartfelt gratitude, we offer our kind thanks to the sages, poets, commentators, translators, editors, archivists, libraries, and living lineages who preserved the sacred works drawn upon in this book:</p>
              <ul class="pb-pf-list">
                ${sList.map((src) => `<li><strong>${esc(src)}</strong> — with respectful thanks to every teacher, scholar, and steward who kept this wisdom accessible across generations.</li>`).join("")}
              </ul>
              <p style="font-size:0.88em;color:#475569;">If any name, translator, or source steward was inadvertently overlooked, we offer our sincere apologies and heartfelt gratitude in advance.</p>
            </div>
            <div class="pb-pf-sec">
              <h3>Intent of This Book</h3>
              <div class="pb-ack-box">
                <strong>Made for calm, joyful reading — without cost or stress.</strong><br>
                This edition was prepared solely to make timeless knowledge simple, clear, and welcoming to read at your own pace. There are no paywalls, no fees, no exams, and no rush. Whether you read one page a week or an entire chapter in a sitting, our wish is that these pages bring quiet clarity, kindness, and steady strength to your daily life.
              </div>
            </div>
            <div class="pb-pf-colophon">
              <strong>Published by Guru Kula Desam | Vedic Wisdom Institute</strong><br>
              Free Open Reading Edition · gurukuladesam.org<br>
              <em>Duty. Dignity. Discipline. Divinity.</em>
            </div>
          </div>
        </div>`;
    }
    if (pg.type === "toc") {
      const toRoman = (n) => {
        const v = Number(n);
        if (!Number.isInteger(v) || v <= 0 || v > 3999) return String(n);
        const map = [[1000,"M"],[900,"CM"],[500,"D"],[400,"CD"],[100,"C"],[90,"XC"],[50,"L"],[40,"XL"],[10,"X"],[9,"IX"],[5,"V"],[4,"IV"],[1,"I"]];
        let x = v, out = "";
        for (const [val, sym] of map) { while (x >= val) { out += sym; x -= val; } }
        return out;
      };
      const items = pg.toc || [];
      const denseCls = items.length >= 13 ? " is-very-dense" : (items.length >= 8 ? " is-dense" : "");
      const rows = items.map((c) => {
        const rawT = String(c.chTitle || "");
        const mParen = rawT.match(/^(.*?)\s*\(([^()]+)\)\s*$/);
        const mainT = (mParen && mParen[1].trim().length >= 8) ? mParen[1].trim() : rawT;
        const subT = (mParen && mParen[1].trim().length >= 8)
          ? mParen[2].trim()
          : (c.lessonCount ? `${c.lessonCount} lesson${c.lessonCount === 1 ? "" : "s"}` : "");
        const metaInner = subT
          ? `${esc(subT)}<span class="pb-toc-dia">◆</span><span class="pb-toc-pg">page ${c.pageNum}</span>`
          : `<span class="pb-toc-pg">page ${c.pageNum}</span>`;
        return `<button type="button" class="pb-toc-item" data-jump="${c.targetIdx}">
          <span class="pb-toc-rom"><span class="pb-toc-dash"></span>${esc(toRoman(c.chNum))}<span class="pb-toc-dash"></span></span>
          <span class="pb-toc-title">${esc(mainT)}</span>
          <span class="pb-toc-meta">${metaInner}</span>
        </button>`;
      }).join("");
      return `
        <div class="pb-page ${side} is-toc-page" data-side="${side}">
          <div class="pb-head is-toc"><span>${esc(pg.headerLeft)}</span><span>${esc(pg.headerRight)}</span></div>
          <div class="pb-body" style="gap:4px;">
            <div class="pb-toc-hdr">
              <h2>Contents</h2>
              <div class="pb-toc-rule"></div>
              <div class="pb-toc-orn">· ✦ ·</div>
            </div>
            <div class="pb-toc-list${denseCls}">${rows}</div>
          </div>
          ${num ? `<div class="pb-num">— ${num} —</div>` : ""}
        </div>`;
    }
    const bodyStr = pg.body ? String(pg.body).trim() : "";
    const dropCls = /^[A-Za-z]/.test(bodyStr) ? ' class="is-dropcap"' : "";
    return `
      <div class="pb-page ${side}" data-side="${side}">
        <div class="pb-head"><span>${esc(pg.headerLeft)}</span><span>${esc(pg.headerRight)}</span></div>
        <div class="pb-body">
          <h2>${esc(pg.title)}</h2>
          <div class="pb-ornament">· ✦ ·</div>
          ${pg.img ? `<img class="pb-art" src="${esc(pg.img)}" alt="${esc(pg.title)}" loading="eager" decoding="async" fetchpriority="high" onerror="this.style.display='none'">` : ""}
          ${pg.verse ? `<div class="pb-verse">${esc(pg.verse)}</div>` : ""}
          ${pg.rawHtml ? pg.rawHtml : ""}
          ${bodyStr ? `<p${dropCls}>${esc(bodyStr)}</p>` : ""}
          ${pg.note ? `<div class="pb-note">${esc(pg.note)}</div>` : ""}
        </div>
        ${num ? `<div class="pb-num">— ${num} —</div>` : ""}
      </div>`;
  }

  let state = { pages: [], chapters: [], tocIdx: -1, idx: 0, single: window.innerWidth < 820, scale: 1.0, key: null, bookData: null, bookMeta: null, mode: "book" };
  let rootEl = null;
  let flipTimer = null;

  function preloadAround(idx) {
    for (let i = idx; i <= Math.min(state.pages.length - 1, idx + 5); i++) {
      const pg = state.pages[i];
      if (pg && pg.img) {
        const im = new Image();
        im.decoding = "async";
        im.src = pg.img;
      }
    }
  }

  function clearFlip() {
    if (flipTimer) { clearTimeout(flipTimer); flipTimer = null; }
    const oldStage = rootEl && rootEl.querySelector(".pb-leaf-stage");
    if (oldStage) oldStage.remove();
  }

  function getChapterJumpTargets() {
    const chs = Array.isArray(state.chapters) ? state.chapters : [];
    const curEnd = state.single ? state.idx : state.idx + 1;
    let prevTarget = null;
    let nextTarget = null;
    for (let i = 0; i < chs.length; i++) {
      const t = chs[i].targetIdx;
      if (t < state.idx) prevTarget = t;
      if (nextTarget === null && t > curEnd) nextTarget = t;
    }
    return { prevTarget, nextTarget };
  }

  function jumpChapter(dir) {
    const { prevTarget, nextTarget } = getChapterJumpTargets();
    const target = dir < 0 ? prevTarget : nextTarget;
    if (target !== null) goTo(target);
  }

  function updateControls() {
    if (!rootEl) return;
    const total = state.pages.length;
    const rng = rootEl.querySelector("#pbRange");
    const lbl = rootEl.querySelector("#pbRangeLbl");
    if (rng) { rng.max = String(Math.max(0, total - 1)); rng.value = String(state.idx); }
    if (lbl) {
      const tIdx = state.tocIdx;
      const bodyTotal = tIdx >= 0 ? Math.max(0, total - tIdx - 1) : total;
      if (tIdx >= 0 && bodyTotal > 0) {
        if (state.single) {
          if (state.idx <= tIdx) {
            const fmNames = { cover: "Cover", titlepage: "Title", about: "About", acknowledgements: "Thanks", toc: "Contents" };
            const cur = state.pages[state.idx];
            lbl.textContent = (cur && fmNames[cur.type]) || "Front";
          } else {
            lbl.textContent = `p.${state.idx - tIdx}/${bodyTotal}`;
          }
        } else {
          const lIdx = state.idx;
          const rIdx = Math.min(total - 1, state.idx + 1);
          if (rIdx <= tIdx) {
            lbl.textContent = lIdx === 0 ? "Cover · Title" : "Front Matter";
          } else if (lIdx <= tIdx && rIdx > tIdx) {
            lbl.textContent = `TOC · p.${rIdx - tIdx}/${bodyTotal}`;
          } else {
            lbl.textContent = `p.${lIdx - tIdx}–${rIdx - tIdx}/${bodyTotal}`;
          }
        }
      } else {
        lbl.textContent = state.single
          ? `${state.idx + 1}/${total}`
          : `${state.idx + 1}–${Math.min(total, state.idx + 2)}/${total}`;
      }
    }
    const { prevTarget, nextTarget } = getChapterJumpTargets();
    const prevCh = rootEl.querySelector("#pbPrevCh");
    const nextCh = rootEl.querySelector("#pbNextCh");
    const prevBtn = rootEl.querySelector("#pbPrev");
    const nextBtn = rootEl.querySelector("#pbNext");
    if (prevCh) prevCh.disabled = prevTarget === null;
    if (nextCh) nextCh.disabled = nextTarget === null;
    if (prevBtn) prevBtn.disabled = state.idx <= 0;
    if (nextBtn) nextBtn.disabled = (state.single ? state.idx : state.idx + 1) >= total - 1;
  }

  function bindPageEvents(bookEl) {
    bookEl.querySelectorAll("[data-jump]").forEach((btn) => {
      btn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        const target = Number(btn.dataset.jump);
        goTo(target);
      });
    });
    bookEl.querySelectorAll(".pb-page").forEach((pgEl) => {
      pgEl.addEventListener("click", (ev) => {
        if (ev.target.closest("[data-jump]") || ev.target.closest(".pb-spine-controls")) return;
        const side = pgEl.dataset.side;
        if (state.single) {
          const rect = pgEl.getBoundingClientRect();
          step(ev.clientX - rect.left < rect.width * 0.35 ? -1 : 1);
        } else {
          step(side === "left" ? -1 : 1);
        }
      });
    });
  }

  function autoFitPages(bookEl) {
    if (!bookEl) return;
    bookEl.querySelectorAll(".pb-page:not(.cover) .pb-body").forEach((body) => {
      if (body.querySelector(".pb-toc-list")) return;
      const art = body.querySelector(".pb-art");
      let fs = 0.84 * state.scale;
      let lh = 1.66;
      let artPct = 31;
      body.style.fontSize = `${fs.toFixed(3)}rem`;
      body.style.lineHeight = String(lh);
      if (art) art.style.maxHeight = `${artPct}%`;
      let guard = 0;
      while (body.scrollHeight > body.clientHeight + 2 && guard < 18) {
        if (art && artPct > 20) {
          artPct -= 2;
          art.style.maxHeight = `${artPct}%`;
        }
        fs = Math.max(0.56, fs * 0.94);
        lh = Math.max(1.30, lh - 0.02);
        body.style.fontSize = `${fs.toFixed(3)}rem`;
        body.style.lineHeight = lh.toFixed(2);
        guard++;
      }
    });
  }

  function renderCourseVideoMode(bookEl, ctrlEl) {
    const bm = state.bookMeta || {};
    const bd = state.bookData || {};
    const vid = bd.video || bm.video || {};
    const ytId = vid.full_youtube_id || vid.short_youtube_id || "";
    const shortUrl = vid.short_url || "";
    const fullUrl = vid.full_url || (ytId ? `https://youtu.be/${encodeURIComponent(ytId)}` : "");
    const title = pickLoc(bd, "title", pickLoc(bm, "title", "Course Video"));
    bookEl.classList.add("single");
    bookEl.classList.remove("pb-is-scroll");
    bookEl.style.maxWidth = "1160px";
    bookEl.innerHTML = `
      <div class="pb-video-panel">
        <div class="pb-video-head">
          <h3>${esc(title)} — Video Narration</h3>
          <span style="font-size:0.74rem;color:#94A3B8;">Second Mode · @karmicgenie</span>
        </div>
        <div class="pb-video-frame-wrap">
          ${ytId
            ? `<iframe src="https://www.youtube-nocookie.com/embed/${encodeURIComponent(ytId)}?rel=0" title="${esc(title)}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>`
            : `<div style="height:100%;display:flex;align-items:center;justify-content:center;color:#94A3B8;">Video narration not linked yet.</div>`}
        </div>
        <div class="pb-video-links">
          ${fullUrl ? `<a href="${esc(fullUrl)}" target="_blank" rel="noopener">Open Full Video on YouTube ↗</a>` : ""}
          ${shortUrl ? `<a href="${esc(shortUrl)}" target="_blank" rel="noopener">Watch 60-Second Short ↗</a>` : ""}
          ${bm.webUrl ? `<a href="${esc(bm.webUrl)}?view=web">Open Web View ↗</a>` : ""}
        </div>
      </div>`;
    if (ctrlEl) bookEl.appendChild(ctrlEl);
    syncModeButtons();
  }

  function syncModeButtons() {
    if (!rootEl) return;
    const isCourse = Boolean(state.bookMeta && state.bookMeta.isCourse);
    const bar = rootEl.querySelector("#pbCourseModes");
    if (bar) bar.style.display = isCourse ? "inline-flex" : "none";
    const bookBtn = rootEl.querySelector("#pbModeBook");
    const vidBtn = rootEl.querySelector("#pbModeVideo");
    const webBtn = rootEl.querySelector("#pbModeWeb");
    if (bookBtn) bookBtn.classList.toggle("active", state.mode === "book");
    if (vidBtn) vidBtn.classList.toggle("active", state.mode === "video");
    if (webBtn) webBtn.classList.toggle("active", state.mode === "web");
    const navIds = ["#pbPrevCh", "#pbPrev", "#pbRangeLbl", "#pbRange", "#pbNext", "#pbNextCh", "#pbZoomOut", "#pbZoomIn", "#pbToggleView"];
    navIds.forEach((sel) => {
      const el = rootEl.querySelector(sel);
      if (el) el.style.display = state.mode === "book" ? "" : "none";
    });
  }



  function buildBookmarkHtml(num) {
    const s = String(num || 1);
    const fs = s.length >= 4 ? 8.8 : s.length === 3 ? 10.4 : s.length === 2 ? 11.6 : 12.6;
    return `<div class="pb-royal-bm" aria-label="Page ${s}">` +
      `<svg width="35" height="84" viewBox="0 0 35 84" xmlns="http://www.w3.org/2000/svg">` +
      `<defs>` +
      `<linearGradient id="pbbmSilk" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#4A0815"/><stop offset="40%" stop-color="#8A142B"/><stop offset="100%" stop-color="#3E0611"/></linearGradient>` +
      `<linearGradient id="pbbmGold" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#FBF0B6"/><stop offset="55%" stop-color="#C99B32"/><stop offset="100%" stop-color="#6B4B0E"/></linearGradient>` +
      `</defs>` +
      `<path d="M0 0 H35 V53 Q23 56 17.5 63 Q12 56 0 53 Z" fill="url(#pbbmSilk)"/>` +
      `<path d="M2.8 0 V51 Q13 53.5 17.5 59 Q22 53.5 32.2 51 V0" fill="none" stroke="url(#pbbmGold)" stroke-width="0.95"/>` +
      `<circle cx="17.5" cy="11.5" r="1.8" fill="url(#pbbmGold)"/>` +
      `<text x="17.5" y="38" text-anchor="middle" font-family="Cinzel, Georgia, serif" font-size="${fs}" font-weight="700" fill="#FBF0B6">${s}</text>` +
      `<line x1="17.5" y1="63" x2="17.5" y2="75" stroke="#C99B32" stroke-width="1"/>` +
      `<circle cx="17.5" cy="65" r="1.7" fill="url(#pbbmGold)"/>` +
      `<path d="M14 81 L17.5 72 L21 81 Z" fill="url(#pbbmGold)"/>` +
      `</svg></div>`;
  }

  function buildOmLotusWmHtml() {
    // Universal single sacred Pranava glyph (ॐ) across ALL languages (EN / TA / HI / TE)
    const cfg = { g: "ॐ", font: '"Noto Serif Devanagari", "Noto Sans Devanagari", Georgia, serif', fs: 102, dy: 134 };

    // L3 base: 12 double-layered lotus petals seated EXACTLY on r=66 (130 - 66 = 64), ZERO crossing!
    const petals = Array.from({ length: 12 }, (_, i) =>
      `<g transform="rotate(${i * 30} 130 130)">` +
      `<path d="M130 14 C149 36 147 54 130 64 C113 54 111 36 130 14 Z" stroke-width="0.9"/>` +
      `<path d="M130 25 C140 41 140 53 130 64 C120 53 120 41 130 25 Z" stroke-width="0.52" opacity="0.82"/>` +
      `</g>`
    ).join("");
    const dots = Array.from({ length: 12 }, (_, i) => {
      const a = (15 + i * 30) * Math.PI / 180;
      const cx = (130 + Math.cos(a) * 74).toFixed(1);
      const cy = (130 + Math.sin(a) * 74).toFixed(1);
      return `<circle cx="${cx}" cy="${cy}" r="1.45" fill="#A67C28" fill-opacity="0.30" stroke="none"/>`;
    }).join("");

    // True transparent two-line hollow engraved OM via SVG mask (zero heavy solid fill)
    return `<div class="pb-om-lotus-wm" aria-hidden="true">` +
      `<svg viewBox="0 0 260 260" fill="none" stroke="#A67C28" stroke-opacity="0.26" stroke-linejoin="round">` +
      `<defs>` +
      `<mask id="pbOmHollowMask">` +
      `<rect x="0" y="0" width="260" height="260" fill="#000"/>` +
      `<text x="130" y="${cfg.dy}" text-anchor="middle" dominant-baseline="central" font-family='${cfg.font}' font-size="${cfg.fs}" font-weight="600" fill="none" stroke="#FFF" stroke-width="3.2" stroke-linejoin="round">${cfg.g}</text>` +
      `<text x="130" y="${cfg.dy}" text-anchor="middle" dominant-baseline="central" font-family='${cfg.font}' font-size="${cfg.fs}" font-weight="600" fill="none" stroke="#000" stroke-width="1.35" stroke-linejoin="round">${cfg.g}</text>` +
      `</mask>` +
      `</defs>` +
      `${petals}` +
      `${dots}` +
      `<circle cx="130" cy="130" r="66" stroke-width="1.05"/>` +
      `<circle cx="130" cy="130" r="61.5" stroke-width="0.45" stroke-dasharray="2 3" opacity="0.72"/>` +
      `<rect x="0" y="0" width="260" height="260" fill="#A67C28" fill-opacity="0.38" mask="url(#pbOmHollowMask)" stroke="none"/>` +
      `</svg></div>`;
  }

  function buildNavaratnaSpineSvg() {
    const gems = [
      ["Ruby", "#FF98A8", "#BF1A38", "#540514"],
      ["Pearl", "#FFFFFF", "#EFEAE0", "#AEA695"],
      ["Coral", "#FFB09C", "#DC4E30", "#731E0E"],
      ["Emerald", "#86EFAC", "#0C8F5C", "#053F28"],
      ["Diamond", "#FFFFFF", "#E0F0FF", "#769EC5"],
      ["Yellow Sapphire", "#FEF08A", "#E2A408", "#754D04"],
      ["Blue Sapphire", "#93C5FD", "#1B4AD4", "#101F54"],
      ["Hessonite", "#FDBA74", "#BC3E0A", "#521803"],
      ["Cat's Eye", "#EEF2DE", "#879165", "#3D442B"],
    ];
    const gDefs = gems.map((g, i) =>
      `<radialGradient id="pbnvG${i}" cx="32%" cy="28%" r="70%">` +
      `<stop offset="0%" stop-color="${g[1]}"/>` +
      `<stop offset="50%" stop-color="${g[2]}"/>` +
      `<stop offset="100%" stop-color="${g[3]}"/>` +
      `</radialGradient>`
    ).join("");
    // Very dainty Manga Mala / teardrop golden leaves (9 leaves, ~9px protrusion)
    const leaves = gems.map((g, i) => {
      const y = 78 + i * 70;
      const dir = i % 2 === 0 ? -1 : 1;
      const rot = dir < 0 ? -32 : 32;
      const xB = dir < 0 ? 17.5 : 18.5;
      const opp = -dir;
      return `<g transform="translate(${xB},${y}) rotate(${rot})">` +
        `<path d="M0 0 C${dir*2.2} -5 ${dir*8.5} -6 ${dir*11.2} -1.6 C${dir*12.5} 1.8 ${dir*7.8} 4.8 ${dir*3.2} 2.4 Z" fill="url(#pbnvBezel)" stroke="#6B4B0E" stroke-width="0.45"/>` +
        `<path d="M${dir*1.8} -0.2 C${dir*3.5} -3.4 ${dir*7.6} -4.2 ${dir*9.4} -1.2 C${dir*10.4} 1.0 ${dir*7.0} 3.1 ${dir*3.6} 1.4 Z" fill="url(#pbnvG${i})" stroke="#F6E299" stroke-width="0.28"/>` +
        `<ellipse cx="${dir*5.6}" cy="-1.3" rx="1.4" ry="0.55" fill="#FFFFFF" opacity="0.78"/>` +
        `<circle cx="${dir*11.8}" cy="-2.2" r="0.65" fill="#E8C25B"/>` +
        `<title>${g[0]}</title>` +
        `</g>` +
        `<path d="M18 ${y+2} Q${18+opp*4.2} ${y+0.5} ${18+opp*5.2} ${y+4.2}" stroke="#B88B2E" stroke-width="0.45" fill="none" opacity="0.75"/>` +
        `<circle cx="${18+opp*5.3}" cy="${y+4.4}" r="0.85" fill="url(#pbnvBezel)" stroke="#6B4B0E" stroke-width="0.22"/>`;
    }).join("");
    return `<div class="pb-navaratna-spine" aria-hidden="true">` +
      `<svg viewBox="0 0 36 720" preserveAspectRatio="xMidYMid meet">` +
      `<defs>` +
      `<linearGradient id="pbnvStem" x1="0" y1="0" x2="1" y2="0">` +
      `<stop offset="0%" stop-color="#6B4B0E"/><stop offset="45%" stop-color="#F6E299"/><stop offset="100%" stop-color="#9A6D18"/>` +
      `</linearGradient>` +
      `<radialGradient id="pbnvBezel" cx="32%" cy="28%" r="72%">` +
      `<stop offset="0%" stop-color="#FBF0B6"/><stop offset="55%" stop-color="#C99B32"/><stop offset="100%" stop-color="#6B4B0E"/>` +
      `</radialGradient>` +
      `${gDefs}` +
      `</defs>` +
      // Finial bud at top
      `<circle cx="18" cy="18" r="2.2" fill="url(#pbnvBezel)" stroke="#6B4B0E" stroke-width="0.4"/>` +
      `<path d="M18 20 C14.5 52 21.5 84 18 116 C14.5 148 21.5 180 18 212 C14.5 244 21.5 276 18 308 C14.5 340 21.5 372 18 404 C14.5 436 21.5 468 18 500 C14.5 532 21.5 564 18 596 C14.5 628 21.5 660 18 696" stroke="url(#pbnvStem)" stroke-width="1.05" fill="none" stroke-linecap="round"/>` +
      `${leaves}` +
      // Finial bud at bottom
      `<circle cx="18" cy="698" r="2.2" fill="url(#pbnvBezel)" stroke="#6B4B0E" stroke-width="0.4"/>` +
      `</svg>` +
      `</div>`;
  }

  function buildScrollRollersHtml() {
    const finialSvg = (flip, idx) =>
      `<svg class="pb-scroll-finial" viewBox="0 0 36 44" aria-hidden="true"${flip ? ' style="transform:scaleY(-1);"' : ""}>` +
        `<defs>` +
          `<linearGradient id="pbSg${idx}" x1="0" y1="0" x2="1" y2="0">` +
            `<stop offset="0%" stop-color="#4A2F05"/>` +
            `<stop offset="22%" stop-color="#B98824"/>` +
            `<stop offset="46%" stop-color="#FFF5C4"/>` +
            `<stop offset="68%" stop-color="#D4A63B"/>` +
            `<stop offset="100%" stop-color="#4B3006"/>` +
          `</linearGradient>` +
        `</defs>` +
        `<rect x="3" y="34" width="30" height="7" rx="3" fill="url(#pbSg${idx})" stroke="#4A2F05" stroke-width="0.8"/>` +
        `<rect x="6" y="29" width="24" height="5" rx="2" fill="url(#pbSg${idx})" stroke="#5C3C08" stroke-width="0.7"/>` +
        `<path d="M18 2 C21 8 28 15 27 23 C26 27 23 29 18 29 C13 29 10 27 9 23 C8 15 15 8 18 2 Z" fill="url(#pbSg${idx})" stroke="#523406" stroke-width="0.8"/>` +
        `<circle cx="18" cy="20" r="2.2" fill="#FFFBE0" opacity="0.72"/>` +
        `<path d="M12 29 C14 25 22 25 24 29" fill="none" stroke="#FFF4C2" stroke-width="0.9" opacity="0.6"/>` +
      `</svg>`;
    return (
      `<div class="pb-scroll-roller left" aria-hidden="true">${finialSvg(false, "lt")}<div class="pb-scroll-shaft"></div>${finialSvg(true, "lb")}</div>` +
      `<div class="pb-scroll-roller right" aria-hidden="true">${finialSvg(false, "rt")}<div class="pb-scroll-shaft"></div>${finialSvg(true, "rb")}</div>`
    );
  }

  function renderSpread() {
    if (!rootEl) return;
    clearFlip();
    const bookEl = rootEl.querySelector(".pb-book");
    if (!bookEl) return;
    const ctrlEl = rootEl.querySelector(".pb-spine-controls");
    if (state.mode === "video") {
      renderCourseVideoMode(bookEl, ctrlEl);
      return;
    }
    bookEl.style.maxWidth = "";
    const total = state.pages.length;
    if (total === 0) return;
    if (state.idx < 0) state.idx = 0;
    if (state.idx >= total) state.idx = total - 1;
    if (!state.single && state.idx % 2 === 1) state.idx = Math.max(0, state.idx - 1);

    const isScroll = isScrollBook(state.key);
    bookEl.classList.toggle("single", state.single);
    bookEl.classList.toggle("pb-is-scroll", isScroll);
    bookEl.style.setProperty("--pb-scale", String(state.scale));

    const tIdx = state.tocIdx;
    const rightIdx = state.single ? state.idx : state.idx + 1;
    const showBm = (tIdx >= 0) ? (rightIdx > tIdx && rightIdx < total) : (state.idx > 0);
    const bmNum = (tIdx >= 0) ? (rightIdx - tIdx) : (state.idx + 1);
    const bmHtml = showBm ? buildBookmarkHtml(bmNum) : "";
    const scrollHtml = isScroll ? buildScrollRollersHtml() : "";
    const leftNum = (tIdx >= 0 && state.idx > tIdx) ? (state.idx - tIdx) : "";
    const rightNum = (tIdx >= 0 && state.idx + 1 > tIdx) ? (state.idx + 1 - tIdx) : "";
    if (state.single) {
      bookEl.innerHTML = renderPageHtml(state.pages[state.idx], leftNum, "left") + scrollHtml + bmHtml;
    } else {
      const left = renderPageHtml(state.pages[state.idx], leftNum, "left");
      const right = state.pages[state.idx + 1]
        ? renderPageHtml(state.pages[state.idx + 1], rightNum, "right")
        : renderPageHtml(null, "", "right");
      const isCoverSpread = !!(state.pages[state.idx] && state.pages[state.idx].type === "cover");
      bookEl.innerHTML = left + right + (isCoverSpread ? "" : buildNavaratnaSpineSvg()) + scrollHtml + bmHtml;
      const leftEl = bookEl.querySelector(".pb-page.left:not(.cover)");
      if (leftEl) leftEl.insertAdjacentHTML("afterbegin", buildOmLotusWmHtml());
    }
    if (ctrlEl) bookEl.appendChild(ctrlEl);

    bindPageEvents(bookEl);
    updateControls();
    syncModeButtons();
    preloadAround(state.idx + 2);
    autoFitPages(bookEl);
    // Re-fit gently once any newly loaded chapter image settles its dimensions
    bookEl.querySelectorAll(".pb-art").forEach((im) => {
      if (!im.complete) im.addEventListener("load", () => autoFitPages(bookEl), { once: true });
    });
  }

  function flipToSpread(targetIdx) {
    if (!rootEl) return;
    const total = state.pages.length;
    if (total === 0) return;
    if (!state.single && targetIdx % 2 === 1) targetIdx = Math.max(0, targetIdx - 1);
    targetIdx = Math.max(0, Math.min(total - 1, targetIdx));
    if (targetIdx === state.idx) return;
    state.idx = targetIdx;
    renderSpread(false);
  }

  function step(dir) {
    const delta = state.single ? dir : dir * 2;
    const next = Math.max(0, Math.min(state.pages.length - 1, state.idx + delta));
    if (next === state.idx) return;
    flipToSpread(next, dir);
  }

  function goTo(targetIdx) {
    if (targetIdx === state.idx) return;
    flipToSpread(targetIdx, targetIdx > state.idx ? 1 : -1);
  }

  function close() {
    if (window.__GKD_STANDALONE_READER__) {
      if (document.referrer && document.referrer.indexOf(location.origin) === 0 && history.length > 1) {
        history.back();
      } else {
        const dr = (window.VWA_ROOT || ".").replace(/\/+$/, "");
        location.href = `${dr}/`;
      }
      return;
    }
    if (!rootEl) return;
    clearFlip();
    rootEl.classList.remove("open");
    document.body.style.overflow = "";
  }

  function ensureRoot() {
    injectStyles();
    if (rootEl) return rootEl;
    rootEl = document.createElement("div");
    rootEl.id = ROOT_ID;
    rootEl.setAttribute("role", "dialog");
    rootEl.setAttribute("aria-modal", "true");
    rootEl.innerHTML = `
      <div class="pb-scene">
        <div class="pb-book">
          <div class="pb-spine-controls" role="toolbar" aria-label="Book reader controls">
            <span id="pbCourseModes" style="display:none;align-items:center;gap:4px;">
              <button type="button" class="pb-ico-btn is-mode active" id="pbModeBook" title="Book Reader (Default)">Book</button>
              <button type="button" class="pb-ico-btn is-mode" id="pbModeVideo" title="Video Narration">Video</button>
              <button type="button" class="pb-ico-btn is-mode" id="pbModeWeb" title="Web Reading View">Web</button>
              <span class="pb-mode-sep" aria-hidden="true"></span>
            </span>
            <button type="button" class="pb-ico-btn" id="pbPrevCh" title="Previous Chapter" aria-label="Previous Chapter">«</button>
            <button type="button" class="pb-ico-btn" id="pbPrev" title="Previous Page" aria-label="Previous Page">‹</button>
            <span class="pb-spine-lbl" id="pbRangeLbl"></span>
            <input type="range" id="pbRange" min="0" max="1" value="0" aria-label="Page">
            <button type="button" class="pb-ico-btn" id="pbNext" title="Next Page" aria-label="Next Page">›</button>
            <button type="button" class="pb-ico-btn" id="pbNextCh" title="Next Chapter" aria-label="Next Chapter">»</button>
            <button type="button" class="pb-ico-btn" id="pbZoomOut" title="Smaller text">A−</button>
            <button type="button" class="pb-ico-btn" id="pbZoomIn" title="Larger text">A+</button>
            <button type="button" class="pb-ico-btn" id="pbToggleView" title="1-Page / 2-Page">1P</button>
            <span class="pb-qa-wrap">
              <button type="button" class="pb-ico-btn pb-qa-btn" id="pbQaBtn" aria-haspopup="menu" aria-expanded="false" title="Live Q&A with Book Guru">Q&amp;A ▾</button>
              <div class="pb-qa-menu" id="pbQaMenu" role="menu">
                <button type="button" role="menuitem" data-pb-qa="open">💬 Ask Book Guru</button>
                <button type="button" role="menuitem" data-pb-qa="summary">✦ Summarize this page</button>
                <button type="button" role="menuitem" data-pb-qa="quiz">❓ Quiz me on chapter</button>
              </div>
            </span>
            <button type="button" class="pb-ico-btn" id="pbAudioBook" title="Listen to Audio Book">🎧</button>
            <button type="button" class="pb-ico-btn" id="pbDownload" data-gkd-dl-trigger="1" title="Download book">⬇</button>
            <button type="button" class="pb-ico-btn" id="pbClose" title="Close">✕</button>
          </div>
        </div>
      </div>
    `;
    document.body.appendChild(rootEl);

    rootEl.addEventListener("click", (ev) => {
      if (ev.target === rootEl || ev.target.classList.contains("pb-scene")) close();
    });
    const ctrl = rootEl.querySelector(".pb-spine-controls");
    ctrl.addEventListener("click", (ev) => ev.stopPropagation());

    rootEl.querySelector("#pbModeBook").onclick = () => { state.mode = "book"; renderSpread(); };
    rootEl.querySelector("#pbModeVideo").onclick = () => { state.mode = "video"; renderSpread(); };
    rootEl.querySelector("#pbModeWeb").onclick = () => {
      const dr = (window.VWA_ROOT || ".").replace(/\/+$/, "");
      if (state.bookMeta && state.bookMeta.webUrl) {
        location.href = `${state.bookMeta.webUrl}?view=web`;
      } else if (state.key) {
        location.href = `${dr}/reader/?book=${encodeURIComponent(state.key)}&ch=1&view=web`;
      }
    };
    rootEl.querySelector("#pbPrevCh").onclick = () => jumpChapter(-1);
    rootEl.querySelector("#pbPrev").onclick = () => step(-1);
    rootEl.querySelector("#pbNext").onclick = () => step(1);
    rootEl.querySelector("#pbNextCh").onclick = () => jumpChapter(1);
    rootEl.querySelector("#pbRange").oninput = (ev) => {
      state.idx = Number(ev.target.value);
      renderSpread(false);
    };
    rootEl.querySelector("#pbZoomOut").onclick = () => {
      state.scale = Math.max(0.75, +(state.scale - 0.1).toFixed(2));
      renderSpread(false);
    };
    rootEl.querySelector("#pbZoomIn").onclick = () => {
      state.scale = Math.min(1.45, +(state.scale + 0.1).toFixed(2));
      renderSpread(false);
    };
    rootEl.querySelector("#pbToggleView").onclick = (ev) => {
      state.single = !state.single;
      ev.currentTarget.textContent = state.single ? "2P" : "1P";
      renderSpread(false);
    };
    const qaBtn = rootEl.querySelector("#pbQaBtn");
    const qaMenu = rootEl.querySelector("#pbQaMenu");
    const closeQaMenu = () => {
      if (qaMenu) qaMenu.classList.remove("open");
      if (qaBtn) qaBtn.setAttribute("aria-expanded", "false");
    };
    if (qaBtn && qaMenu) {
      qaBtn.onclick = (ev) => {
        ev.stopPropagation();
        const isOpen = qaMenu.classList.toggle("open");
        qaBtn.setAttribute("aria-expanded", isOpen ? "true" : "false");
      };
      qaMenu.querySelectorAll("[data-pb-qa]").forEach((mbtn) => {
        mbtn.onclick = (ev) => {
          ev.stopPropagation();
          const act = mbtn.dataset.pbQa;
          closeQaMenu();
          const bTitle = pickLoc(state.bookMeta, "title", `Book ${state.key}`);
          const curPg = state.pages[state.idx] || {};
          const pgLabel = curPg.title || curPg.headerLeft || "";
          if (window.GKD_TEACHER) {
            if (act === "open") window.GKD_TEACHER.open();
            else if (act === "summary") window.GKD_TEACHER.ask(`Summarize "${pgLabel || bTitle}" from ${bTitle} simply with key takeaways.`);
            else if (act === "quiz") window.GKD_TEACHER.ask(`Give me 3 short comprehension quiz questions on "${pgLabel || bTitle}" from ${bTitle}.`);
          } else if (typeof window.GKD_OPEN_BOOK_QA === "function") {
            window.GKD_OPEN_BOOK_QA();
          } else if (typeof window.GKD_OPEN_GURU === "function") {
            window.GKD_OPEN_GURU();
          }
        };
      });
      rootEl.addEventListener("click", closeQaMenu);
    }
    rootEl.querySelector("#pbAudioBook").onclick = (ev) => {
      ev.stopPropagation();
      if (typeof window.GKD_OPEN_AUDIOBOOK_PLAYER === "function" && state.key) {
        window.GKD_OPEN_AUDIOBOOK_PLAYER(state.key);
      }
    };
    rootEl.querySelector("#pbDownload").onclick = (ev) => {
      ev.stopPropagation();
      if (window.GkdBookDownload && typeof window.GkdBookDownload.openMenu === "function" && state.key) {
        window.GkdBookDownload.openMenu(state.key, ev.currentTarget);
      } else if (state.bookMeta && state.bookMeta.slug) {
        const dataRoot = (window.VWA_ROOT || ".").replace(/\/+$/, "");
        window.open(`${dataRoot}/books/${encodeURIComponent(state.bookMeta.slug)}/`, "_blank");
      }
    };
    rootEl.querySelector("#pbClose").onclick = close;

    document.addEventListener("keydown", (ev) => {
      if (!rootEl.classList.contains("open")) return;
      if (ev.key === "Escape") { if (qaMenu && qaMenu.classList.contains("open")) { closeQaMenu(); } else { close(); } }
      else if (ev.key === "ArrowRight" && ev.shiftKey) { ev.preventDefault(); jumpChapter(1); }
      else if (ev.key === "ArrowLeft" && ev.shiftKey) { ev.preventDefault(); jumpChapter(-1); }
      else if (ev.key === "ArrowRight" || ev.key === " ") { ev.preventDefault(); step(1); }
      else if (ev.key === "ArrowLeft") { ev.preventDefault(); step(-1); }
    });

    let sx = null;
    rootEl.querySelector(".pb-scene").addEventListener("touchstart", (e) => { sx = e.touches[0].clientX; }, { passive: true });
    rootEl.querySelector(".pb-scene").addEventListener("touchend", (e) => {
      if (sx == null) return;
      const dx = e.changedTouches[0].clientX - sx;
      sx = null;
      if (Math.abs(dx) > 45) step(dx < 0 ? 1 : -1);
    }, { passive: true });

    return rootEl;
  }

  function resolveInitialIndex(pages, chapters, opts) {
    if (!Array.isArray(pages) || !pages.length) return 0;
    const o = (opts && typeof opts === "object") ? opts : {};
    const sp = (typeof window !== "undefined" && window.__GKD_STANDALONE_READER__)
      ? new URLSearchParams(window.location.search)
      : null;
    const rawCh = o.ch != null && String(o.ch).trim() !== "" ? String(o.ch).trim() : (sp ? (sp.get("ch") || "").trim() : "");
    const rawLesson = o.lesson != null && String(o.lesson).trim() !== "" ? String(o.lesson).trim() : (sp ? (sp.get("lesson") || "").trim() : "");
    if (!rawCh && !rawLesson) return 0;

    const targetCh = rawCh || "1";
    if (rawLesson) {
      const lessonNum = /^\d+$/.test(rawLesson) ? Number(rawLesson) : NaN;
      const hitLesson = pages.findIndex((p) => {
        if (!p || p.type !== "lesson") return false;
        if (String(p.chNum || "") !== targetCh) return false;
        if (!Number.isNaN(lessonNum) && p.lessonNum === lessonNum) return true;
        return String(p.lessonCode || "") === rawLesson;
      });
      if (hitLesson >= 0) return hitLesson;
    }

    const chEntry = Array.isArray(chapters)
      ? chapters.find((c) => c && String(c.chNum) === targetCh)
      : null;
    if (chEntry && typeof chEntry.targetIdx === "number" && chEntry.targetIdx >= 0) {
      return chEntry.targetIdx;
    }
    const hitCh = pages.findIndex((p) => p && p.type === "lesson" && String(p.chNum || "") === targetCh);
    return hitCh >= 0 ? hitCh : 0;
  }

  async function openBook(bookMeta, opts) {
    if (!bookMeta) return;
    const el = ensureRoot();
    const bookEl = el.querySelector(".pb-book");
    const ctrlEl = el.querySelector(".pb-spine-controls");
    state.bookMeta = bookMeta;
    state.key = String(bookMeta.key || bookMeta.id || "");
    state.idx = 0;
    state.mode = "book";

    const isScroll = isScrollBook(state.key);
    bookEl.classList.toggle("pb-is-scroll", isScroll);
    bookEl.style.maxWidth = "";
    bookEl.innerHTML = `<div class="pb-page left cover"><img class="pb-cov" src="${esc(coverUrl(state.key, bookMeta))}" data-fb="${esc(coverFallbackUrl(state.key, bookMeta))}" onerror="if(this.dataset.fb && !this.dataset.tried){this.dataset.tried='1';this.src=this.dataset.fb;}else{this.style.display='none';this.parentNode.classList.add('is-fallback');}" alt=""><div class="pb-cover-scrim"></div><div class="pb-cover-overlay"><div class="pb-motto">Duty. &nbsp;Dignity. &nbsp;Discipline. &nbsp;Divinity.</div><h2 class="pb-cover-title">${esc(pickLoc(bookMeta, "title", "Book " + state.key))}</h2></div></div><div class="pb-page right" style="justify-content:center;align-items:center;color:#3730A3;">Opening book…</div>${buildNavaratnaSpineSvg()}${isScroll ? buildScrollRollersHtml() : ""}`;
    if (ctrlEl) bookEl.appendChild(ctrlEl);
    syncModeButtons();
    el.classList.add("open");
    document.body.style.overflow = "hidden";

    const dataRoot = (window.VWA_ROOT || ".").replace(/\/+$/, "");
    const fetchUrl = bookMeta.dataUrl
      ? bookMeta.dataUrl
      : `${dataRoot}/data/books/book${encodeURIComponent(state.key)}.json`;
    try {
      const [resp] = await Promise.all([
        fetch(fetchUrl),
        ensureBookProseI18n(state.key, getLang()),
      ]);
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      state.bookData = data;
      state.pages = buildPages(bookMeta, data);
      const tocIdxFound = state.pages.findIndex((p) => p && p.type === "toc");
      state.tocIdx = tocIdxFound;
      const tocPg = tocIdxFound >= 0 ? state.pages[tocIdxFound] : null;
      state.chapters = (tocPg && Array.isArray(tocPg.toc)) ? tocPg.toc : [];
      state.idx = resolveInitialIndex(state.pages, state.chapters, opts);
      renderSpread(false);
    } catch (err) {
      bookEl.innerHTML = `<div class="pb-page left cover is-fallback"><div class="pb-cover-scrim"></div><div class="pb-cover-overlay"><h2 class="pb-cover-title">${esc(pickLoc(bookMeta, "title", "Book " + state.key))}</h2></div></div><div class="pb-page right" style="justify-content:center;align-items:center;color:#3730A3;">Could not load book data right now.</div>`;
      if (ctrlEl) bookEl.appendChild(ctrlEl);
    }
  }

  // Re-render open book immediately if user switches site language (EN / TA / HI / TE)
  new MutationObserver(() => {
    if (!rootEl || !rootEl.classList.contains("open") || !state.bookData || !state.key) return;
    const savedIdx = state.idx;
    ensureBookProseI18n(state.key, getLang()).then(() => {
      if (!state.bookData || !rootEl.classList.contains("open")) return;
      state.pages = buildPages(state.bookMeta, state.bookData);
      state.tocIdx = state.pages.findIndex((p) => p && p.type === "toc");
      const tocPg = state.tocIdx >= 0 ? state.pages[state.tocIdx] : null;
      state.chapters = (tocPg && Array.isArray(tocPg.toc)) ? tocPg.toc : [];
      state.idx = Math.min(savedIdx, Math.max(0, state.pages.length - 1));
      renderSpread(false);
    });
  }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-lang"] });

  window.GKD_OPEN_FLOATING_BOOK = openBook;
})();
