#!/usr/bin/env python3
"""Remplit la page « Versions » (_sources/versions.md) au moment de la construction.

Deux tableaux, rien n'est recopié dans ce dépôt :
  - « Dernières versions et production », une ligne par composant :
      dernière version écrite dans NautiLink (sous-module) au commit documenté
      (server/VERSION, docs/api/openapi.yaml, app/pubspec.yaml, site/VERSION ;
      build = nombre de commits, D-217, D-223), et version servie, lue en ligne
      à la construction : serveur (…/api/sante), applications (dernière release
      GitHub, D-228), site (pied de page de https://nautilink.org), App Store
      (site/app-store.txt). Le bouton « Mettre à jour les versions en
      production » relit ces versions en direct (pages/js/versions.js) ;
  - « Historique » : matrice de compatibilité de docs/09-versions.md (§ 3), reprise
    telle quelle, liens relatifs ramenés sous docs/.

Une valeur qu'on ne peut pas lire s'affiche « inconnue » : la construction ne
s'arrête jamais à cause de ce script.

Usage : python3 outils/versions.py   (depuis la racine, après outils/assembler.sh)
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import subprocess
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
NL = RACINE / "nautilink"
PAGE = RACINE / "_sources" / "versions.md"
DEPOT = "https://github.com/gmoulard/NautiLink"
SANTE = "https://vdl.moulard.org/nautilink/api/sante"
VITRINE = "https://nautilink.org/"
RELEASE = "https://api.github.com/repos/gmoulard/nautilink/releases/latest"
RELEASES = "https://github.com/gmoulard/nautilink/releases/latest"
INCONNU = "inconnue"


def lire(chemin: Path) -> str:
    try:
        return chemin.read_text(encoding="utf-8")
    except OSError:
        return ""


def git(*args: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(NL), *args], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def telecharger(url: str) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "nautilink-techdoc"})
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.read().decode("utf-8", "replace")
    except Exception:  # réseau, TLS, HTTP : la page dit « inconnue »
        return ""


def lien_commit(sha: str) -> str:
    return f"[`{sha[:7]}`]({DEPOT}/commit/{sha})" if re.fullmatch(r"[0-9a-f]{7,40}", sha or "") else INCONNU


def lire_versions_fichiers() -> dict:
    v = {}
    v["serveur"] = lire(NL / "server" / "VERSION").strip() or INCONNU
    v["site"] = lire(NL / "site" / "VERSION").strip() or INCONNU
    m = re.search(r"^info:\s*\n(?:[ \t]+.*\n)*?[ \t]+version:\s*([^\s#]+)", lire(NL / "docs" / "api" / "openapi.yaml"), re.M)
    v["api"] = m.group(1) if m else INCONNU
    m = re.search(r"^version:\s*([0-9][^\s+#]*)", lire(NL / "app" / "pubspec.yaml"), re.M)
    v["appli"] = m.group(1) if m else INCONNU
    return v


def lire_production() -> dict:
    """Versions servies, lues en ligne ; mêmes lectures que pages/js/versions.js."""
    p = {}
    try:
        s = json.loads(telecharger(SANTE) or "{}")
    except ValueError:
        s = {}
    p["serveur"] = (s.get("version") or INCONNU, s.get("build") or INCONNU, s.get("commit", ""))
    texte = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", telecharger(VITRINE))))
    # Applications mobiles : dernière release GitHub (D-228), étiquette app-v<version>-<build>.
    try:
        r = json.loads(telecharger(RELEASE) or "{}")
    except ValueError:
        r = {}
    m = re.fullmatch(r"app-v([0-9][\w.]*)-(\d+)", r.get("tag_name", ""))
    fichiers = {f.get("name") for f in r.get("assets", [])}
    for cle, nom in (("android", "nautilink.apk"), ("iphone", "nautilink-ios-non-signe.ipa")):
        p[cle] = (m.group(1), m.group(2), r.get("target_commitish", "")) if m and nom in fichiers else (INCONNU, INCONNU, "")
    m = re.search(r"· V([0-9][\w.\-]*) · build (\d+) · commit ([0-9a-f]{7,40})", texte)
    p["site"] = m.groups() if m else (INCONNU, INCONNU, "")
    return p


def cellule(cle: str, valeur: str) -> str:
    return f'<span id="prod-{cle}">{valeur}</span>'


def etat(derniere: str, prod: str) -> str:
    if INCONNU in (derniere, prod):
        return "?"
    return "à jour" if derniere == prod else "à déployer"


def tableau() -> list[str]:
    d = lire_versions_fichiers()
    p = lire_production()
    sha = git("rev-parse", "HEAD")
    build = git("rev-list", "--count", "HEAD")
    if git("rev-parse", "--is-shallow-repository") == "true":
        build = ""  # historique incomplet : le compte serait faux
    build = build or INCONNU
    date = git("log", "-1", "--format=%cs") or INCONNU

    store = [l.strip() for l in lire(NL / "site" / "app-store.txt").splitlines()
             if l.strip() and not l.lstrip().startswith("#")]
    iphone = f"[sur l'App Store]({store[0]})" if store else "pas encore sur l'App Store"

    def ligne(nom: str, cle: str, derniere: str, source: str) -> str:
        v, b, c = p[cle]
        return (f'| {nom} | <span id="derniere-{cle}">{derniere}</span> | {cellule(cle + "-version", v)} | '
                f'{cellule(cle + "-build", b)} | {cellule(cle + "-commit", lien_commit(c))} | '
                f'{cellule(cle + "-etat", etat(derniere, v))} | <{source}> |')

    heure = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return [
        "| Composant | Dernière version | En production | Build | Commit | État | Lu sur |",
        "|-----------|------------------|---------------|-------|--------|------|--------|",
        ligne("Serveur et Application web (pi-appliance)", "serveur", d["serveur"], SANTE),
        ligne("Application Android (APK, Releases GitHub)", "android", d["appli"], RELEASES),
        ligne("Application iPhone (IPA non signée, Releases GitHub)", "iphone", d["appli"], RELEASES),
        f"| Application iPhone (App Store) | {d['appli']} | {iphone} | | | | `site/app-store.txt` |",
        ligne("Site de présentation", "site", d["site"], VITRINE),
        f"| API (contrat) | {d['api']} | celle du serveur | | | | `docs/api/openapi.yaml` |",
        "",
        f"« Dernière version » : fichiers de version de NautiLink au commit documenté, {lien_commit(sha)} du {date} "
        f"(build {build}, nombre de commits de `main`). « En production » : lu en ligne "
        f'<span id="prod-heure">à la construction du site, le {heure}</span>.',
        "",
        '<button id="maj-versions" class="md-button md-button--primary" type="button">'
        "Mettre à jour les versions en production</button> "
        '<span id="maj-message"></span>',
    ]


def historique() -> list[str]:
    doc = lire(NL / "docs" / "09-versions.md")
    m = re.search(r"^## 3\..*?$(.*?)(?=^## )", doc, re.M | re.S)
    if not m:
        return ["Matrice introuvable dans `docs/09-versions.md`."]
    tableau = [l for l in m.group(1).splitlines() if l.startswith("|")]
    # Liens relatifs de docs/09-versions.md, ramenés à la racine du site.
    def relatif(x: re.Match) -> str:
        cible = x.group(2)
        if re.match(r"[a-z]+:|#|/", cible):
            return x.group(0)
        cible = cible[3:] if cible.startswith("../") else "docs/" + cible
        return f"{x.group(1)}({cible})"
    return [re.sub(r"(\]\s*)\(([^)\s]+)\)", relatif, l) for l in tableau]


def main() -> None:
    contenu = lire(PAGE)
    for cle, f in (("@VERSIONS@", tableau), ("@HISTORIQUE@", historique)):
        contenu = contenu.replace(cle, "\n".join(f()))
    PAGE.write_text(contenu, encoding="utf-8")
    print("Page des versions remplie")


if __name__ == "__main__":
    main()
