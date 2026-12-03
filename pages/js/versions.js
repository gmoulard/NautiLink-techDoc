// Onglet « Versions » : bouton « Mettre à jour les versions en production ».
// Relit en direct les versions servies, comme outils/versions.py à la construction :
//   - serveur : <https://vdl.moulard.org/nautilink/api/sante> (JSON, en-tête
//     Access-Control-Allow-Origin depuis le serveur 0.2.49) ;
//   - applications Android et iPhone : dernière release GitHub (D-228) ;
//   - site : pied de page de <https://nautilink.org/>.
(function () {
  const SANTE = "https://vdl.moulard.org/nautilink/api/sante";
  const VITRINE = "https://nautilink.org/";
  const RELEASE = "https://api.github.com/repos/gmoulard/nautilink/releases/latest";
  const DEPOT = "https://github.com/gmoulard/NautiLink";
  const INCONNU = "inconnue";

  function poser(id, valeur, html) {
    const el = document.getElementById(id);
    if (!el) return;
    if (html) el.innerHTML = valeur; else el.textContent = valeur;
  }

  function commit(sha) {
    return /^[0-9a-f]{7,40}$/.test(sha || "")
      ? '<a href="' + DEPOT + "/commit/" + sha + '"><code>' + sha.slice(0, 7) + "</code></a>"
      : INCONNU;
  }

  function ligne(cle, version, build, sha) {
    poser("prod-" + cle + "-version", version || INCONNU);
    poser("prod-" + cle + "-build", build || INCONNU);
    poser("prod-" + cle + "-commit", commit(sha), true);
    const derniere = (document.getElementById("derniere-" + cle) || {}).textContent;
    const etat = !version || !derniere || derniere === INCONNU ? "?" : (derniere === version ? "à jour" : "à déployer");
    poser("prod-" + cle + "-etat", etat);
  }

  async function lireServeur() {
    const r = await fetch(SANTE, { cache: "no-store" });
    if (!r.ok) throw new Error("HTTP " + r.status);
    const s = await r.json();
    ligne("serveur", s.version, s.build, s.commit);
  }

  async function lireVitrine() {
    const r = await fetch(VITRINE, { cache: "no-store" });
    if (!r.ok) throw new Error("HTTP " + r.status);
    const doc = new DOMParser().parseFromString(await r.text(), "text/html");
    const texte = (doc.body ? doc.body.textContent : "").replace(/\s+/g, " ");
    const m = texte.match(/· V([0-9][\w.\-]*) · build (\d+) · commit ([0-9a-f]{7,40})/);
    if (m) ligne("site", m[1], m[2], m[3]); else ligne("site", "", "", "");
  }

  async function lireRelease() {
    const r = await fetch(RELEASE, { cache: "no-store" });
    if (!r.ok) throw new Error("HTTP " + r.status);
    const d = await r.json();
    const m = /^app-v([0-9][\w.]*)-(\d+)$/.exec(d.tag_name || "");
    const fichiers = new Set((d.assets || []).map((f) => f.name));
    [["android", "nautilink.apk"], ["iphone", "nautilink-ios-non-signe.ipa"]].forEach(([cle, nom]) => {
      if (m && fichiers.has(nom)) ligne(cle, m[1], m[2], d.target_commitish); else ligne(cle, "", "", "");
    });
  }

  async function mettreAJour(bouton) {
    bouton.disabled = true;
    poser("maj-message", "Lecture en cours…");
    const echecs = [];
    const sources = ["serveur", "Releases GitHub", "nautilink.org"];
    const resultats = await Promise.allSettled([lireServeur(), lireRelease(), lireVitrine()]);
    resultats.forEach((r, i) => { if (r.status === "rejected") echecs.push(sources[i] + " (" + r.reason.message + ")"); });
    const heure = new Date().toLocaleString("fr-FR", { dateStyle: "long", timeStyle: "short" });
    poser("prod-heure", "en direct, le " + heure);
    poser("maj-message", echecs.length ? "Lecture impossible : " + echecs.join(", ") + "." : "Versions en production mises à jour.");
    bouton.disabled = false;
  }

  function brancher() {
    const bouton = document.getElementById("maj-versions");
    if (bouton && !bouton.dataset.branche) {
      bouton.dataset.branche = "1";
      bouton.addEventListener("click", () => mettreAJour(bouton));
    }
  }

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(brancher); // thème Material
  } else {
    document.addEventListener("DOMContentLoaded", brancher);
  }
})();
