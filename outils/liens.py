"""Hook MkDocs : liens vers des fichiers de NautiLink absents du site.

Les documents de NautiLink citent aussi des fichiers qui ne sont pas publiés
ici (code du serveur, compose.yaml, pubspec.yaml, pages du site de
présentation). Ces liens relatifs sont remplacés par :
  - l'adresse du site de présentation pour site/… ;
  - le fichier sur GitHub, au commit documenté, pour le reste.
"""
import os
import posixpath
import re
import subprocess

DEPOT = "https://github.com/gmoulard/NautiLink"
SITE = "https://nautilink.moulard.org"
RACINE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "nautilink")

LIEN = re.compile(r"(\]\()([^)\s#]+)(#[^)\s]*)?(\))")

_commit = None


def _version():
    global _commit
    if _commit is None:
        try:
            _commit = subprocess.check_output(["git", "-C", RACINE, "rev-parse", "HEAD"], text=True).strip()
        except (OSError, subprocess.CalledProcessError):
            _commit = "main"
    return _commit


def on_page_markdown(markdown, page, config, files):
    dossier = posixpath.dirname(page.file.src_uri)

    def remplacer(m):
        cible = m.group(2)
        if re.match(r"^[a-z][a-z0-9+.-]*:", cible) or cible.startswith("/"):
            return m.group(0)
        chemin = posixpath.normpath(posixpath.join(dossier, cible))
        if chemin.startswith("..") or files.get_file_from_path(chemin) is not None:
            return m.group(0)
        if not os.path.exists(os.path.join(RACINE, chemin)):
            return m.group(0)
        ancre = m.group(3) or ""
        if chemin.startswith("site/"):
            adresse = f"{SITE}/{chemin[len('site/'):]}"
        else:
            genre = "tree" if os.path.isdir(os.path.join(RACINE, chemin)) else "blob"
            adresse = f"{DEPOT}/{genre}/{_version()}/{chemin}"
        return f"{m.group(1)}{adresse}{ancre}{m.group(4)}"

    return LIEN.sub(remplacer, markdown)
