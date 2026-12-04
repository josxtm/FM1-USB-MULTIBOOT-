# Android shell — private import variant

The private embedded-assets project is preserved. The public branch builds only a separate Android shell, with no Agenda HTML, CSS, JS, SVG or coordination data. On first launch the owner selects the exact supplied v24 ZIP using Android's file picker. The app verifies the full archive SHA-256 and both member digests, then stores the unmodified ZIP in app-private no-backup storage. No extraction paths, no arbitrary HTML, no credentials, no broad storage permission, no upload. Every start re-verifies the archive. The same bytes are served at a local HTTPS origin to WebView.

This changes packaging only: one-time private import rather than embedding private files in a public CI artifact. The original 300-second refresh is unchanged. Normal rendering, animation and storage belong to Agenda. For the original CSS fullscreen fallback the shell reads the existing body class twice per second while foreground; no visual rewrite. Actual Android WebView behavior, including links, persistence, fullscreen, networking, SVG and touch gestures, is not certified by the shell CI. Runtime import rejection tests use synthetic ZIPs only.

The artifact is an unsigned shell candidate, not an accepted APK. Before owner installation confirm the CI identity and digest, verify signature with a persistent owner certificate, and import Agenda-General-FM1-v24-original.zip. No need to install or uninstall VisorPR. No modification to existing Site, producer data or tasks. Keep the original ZIP private.

## 0.1.1-alpha — Revision import
The shell keeps the same package and local HTTPS origin. It now accepts only the new verified revision ZIP (provided privately to the owner), stored under `agendapr-v011.zip`; it leaves `agenda-v24.zip` untouched. First launch after updating prompts for the new ZIP once. Browser localStorage is not cleared, so the existing preference keys and saved positions are retained by design; migration must be tested on Android. No original HTML or revised HTML is in this repository. Do not select the old v24 ZIP for this version. Same permanent AgendaPR signing certificate required for an in-place update.

## 0.1.2-alpha
Same applicationId, origin and persistent certificate. Import the verified private revision 0.1.2 once; prior v24 and v011 ZIPs and localStorage remain untouched. No HTML source published here. The revised SVG interaction and data-label fixes require owner device acceptance.
