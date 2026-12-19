// Counts taps on App Store / Google Play links: no cookies, no storage, no identifier. Source: agent-ops weblinks/.
// On /go/<channel>/ pages (html[data-channel]) it also sends phones straight to their store.
(() => {
  const api = "https://ovuaeqnklyvemfurbjav.supabase.co/functions/v1/link-click";
  const page = document.documentElement.dataset.channel;
  const count = (store) => {
    try { navigator.sendBeacon(api, JSON.stringify({ channel: page || "web", store })); } catch { /* never block the link */ }
  };
  const go = (store) => {
    const link = document.querySelector(`a[data-store="${store}"]`);
    if (link) { count(store); location.replace(link.href); }
  };
  document.addEventListener("click", (e) => {
    const href = e.target.closest?.("a[href]")?.href ?? "";
    if (href.startsWith("https://apps.apple.com/")) count("ios");
    else if (href.startsWith("https://play.google.com/store/")) count("play");
  }, true);
  if (page && /android/i.test(navigator.userAgent)) go("play");
  else if (page && /iPhone|iPad|iPod/.test(navigator.userAgent)) go("ios");
})();
