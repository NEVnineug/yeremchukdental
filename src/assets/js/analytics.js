/* Loads Google Tag Manager only when YD_CONFIG.gtmId is set. */
(function (w, d) {
  var id = (w.YD_CONFIG || {}).gtmId;
  if (!id) return;
  w.dataLayer = w.dataLayer || [];
  w.dataLayer.push({ "gtm.start": new Date().getTime(), event: "gtm.js" });
  var s = d.createElement("script");
  s.async = true;
  s.src = "https://www.googletagmanager.com/gtm.js?id=" + encodeURIComponent(id);
  d.head.appendChild(s);
})(window, document);
