#!/usr/bin/env python3
"""Remplit la page « Versions » (_sources/versions.md) au moment de la construction.

Trois tableaux, rien n'est recopié dans ce dépôt :
  - « Dernières versions » : versions écrites dans NautiLink (sous-module), au
    commit documenté : server/VERSION, docs/api/openapi.yaml (info.version),
    app/pubspec.yaml, site/VERSION ; build = nombre de commits (D-217, D-223) ;
  - « En production » : versions lues sur les services publiés au moment de la
    construction : serveur (…/api/sante), site de présentation et applications
    (pied de page et bloc « Installer » de https://nautilink.org), App Store
    (site/app-store.txt) ;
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


def dernieres() -> list[str]:
    serveur = lire(NL / "server" / "VERSION").strip() or INCONNU
    site = lire(NL / "site" / "VERSION").strip() or INCONNU
    m = re.search(r"^info:\s*\n(?:[ \t]+.*\n)*?[ \t]+version:\s*([^\s#]+)", lire(NL / "docs" / "api" / "openapi.yaml"), re.M)
    api = m.group(1) if m else INCONNU
    m = re.search(r"^version:\s*([0-9][^\s+#]*)", lire(NL / "app" / "pubspec.yaml"), re.M)
    appli = m.group(1) if m else INCONNU
    sha = git("rev-parse", "HEAD")
    build = git("rev-list", "--count", "HEAD")
    if git("rev-parse", "--is-shallow-repository") == "true":
        build = ""  # historique incomplet : le compte serait faux
    build = build or INCONNU
    date = git("log", "-1", "--format=%cs") or INCONNU
    lignes = [
        "| Composant | Version | Fichier |",
        "|-----------|---------|---------|",
        f"| Serveur (et Application web) | {serveur} | `server/VERSION` |",
        f"| API (contrat) | {api} | `docs/api/openapi.yaml` |",
        f"| Application mobile (Android, iPhone) | {appli} | `app/pubspec.yaml` |",
        f"| Site de présentation | {site} | `site/VERSION` |",
        "",
        f"Commit de NautiLink : {lien_commit(sha)} du {date} ; build à ce commit : {build} "
        "(nombre de commits de `main`, le même pour tous les composants construits à ce commit).",
    ]
    return lignes


def production() -> list[str]:
    lignes = ["| Composant | Version | Build | Commit | Lu sur |", "|-----------|---------|-------|--------|-------|"]
    try:
        s = json.loads(telecharger(SANTE) or "{}")
    except ValueError:
        s = {}
    lignes.append(f"| Serveur et Application web (pi-appliance) | {s.get('version') or INCONNU} | "
                  f"{s.get('build') or INCONNU} | {lien_commit(s.get('commit', ''))} | <{SANTE}> |")

    texte = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", telecharger(VITRINE))))
    m = re.search(r"Version V([0-9][\w.\-]*), build (\d+), construite à partir du commit ([0-9a-f]{7,40})", texte)
    appli = (m.group(1), m.group(2), lien_commit(m.group(3))) if m else (INCONNU, INCONNU, INCONNU)
    lignes.append(f"| Application Android (APK du site) | {appli[0]} | {appli[1]} | {appli[2]} | <{VITRINE}#installer> |")

    store = [l.strip() for l in lire(NL / "site" / "app-store.txt").splitlines()
             if l.strip() and not l.lstrip().startswith("#")]
    if store:
        lignes.append(f"| Application iPhone (App Store) | voir la fiche | | | <{store[0]}> |")
    else:
        lignes.append(f"| Application iPhone (App Store) | pas encore publiée | | | `site/app-store.txt` |")

    m = re.search(r"· V([0-9][\w.\-]*) · build (\d+) · commit ([0-9a-f]{7,40})", texte)
    site = (m.group(1), m.group(2), lien_commit(m.group(3))) if m else (INCONNU, INCONNU, INCONNU)
    lignes.append(f"| Site de présentation | {site[0]} | {site[1]} | {site[2]} | <{VITRINE}> |")

    m = re.search(r"Serveur de production V([0-9][\w.\-]*), build (\d+)", texte)
    annonce = f"V{m.group(1)}, build {m.group(2)}" if m else None
    if annonce and s.get("version") and annonce != f"V{s['version']}, build {s.get('build')}":
        lignes += ["", f"!!! warning \"Serveur à redéployer\"\n    Le site annonce le serveur {annonce} "
                   f"(dernière image publiée), mais pi-appliance sert encore la V{s['version']}, build {s.get('build')} : "
                   "redémarrer le service sur le Pi pour qu'il télécharge l'image `latest` "
                   "([Images du serveur](docs/09-versions.md#4-images-du-serveur))."]
    heure = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lignes += ["", f"Lu au moment de la construction de ce site, le {heure} ; le site est reconstruit "
               "à chaque modification de la documentation de NautiLink et chaque nuit."]
    return lignes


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
    for cle, f in (("@DERNIERES@", dernieres), ("@PRODUCTION@", production), ("@HISTORIQUE@", historique)):
        contenu = contenu.replace(cle, "\n".join(f()))
    PAGE.write_text(contenu, encoding="utf-8")
    print("Page des versions remplie")


if __name__ == "__main__":
    main()
