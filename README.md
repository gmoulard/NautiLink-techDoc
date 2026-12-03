# NautiLink — documentation technique


https://gmoulard.github.io/NautiLink-techDoc/


Site de documentation technique de [NautiLink](https://github.com/gmoulard/NautiLink), publié sur GitHub Pages avec [MkDocs](https://www.mkdocs.org/) et le thème Material.

La documentation n'est pas recopiée : le dépôt NautiLink est relié par le **sous-module** `nautilink/` (branche `main`), et le site est construit à partir de ses fichiers `docs/`, `server/README.md` et `app/README.md`. La spécification reste écrite et corrigée dans NautiLink.

## Contenu

| Fichier | Rôle |
|---------|------|
| `nautilink/` | Sous-module : dépôt NautiLink. |
| `pages/` | Pages propres à ce site : accueil (`index.md`), API OpenAPI affichée avec Redoc (`api.md`), onglet « Versions » (`versions.md`, bouton de mise à jour en direct `js/versions.js`). |
| `mkdocs.yml` | Configuration du site : menu, thème, Mermaid, ancres à la manière de GitHub. |
| `outils/assembler.sh` | Rassemble `pages/` et les documents de NautiLink dans `_sources/`. |
| `outils/versions.py` | Remplit l'onglet « Versions » à la construction : un tableau qui met côte à côte la dernière version de chaque composant (fichiers de version de NautiLink) et la version en production (serveur, application, site, lues en ligne), puis l'historique (matrice de `docs/09-versions.md`). |
| `outils/liens.py` | Renvoie les liens vers des fichiers non publiés (code, `compose.yaml`, site de présentation) vers GitHub ou le site. |
| `.github/workflows/pages.yml` | Construction et publication sur GitHub Pages. |

## Activer GitHub Pages

1. Fusionner sur `main`.
2. Settings → Pages → Build and deployment → Source : **GitHub Actions**.
3. Actions → « Documentation technique (GitHub Pages) » → Run workflow (ou pousser sur `main`).

Le site est republié :

- **à chaque modification de la documentation sur `main` de NautiLink** : le workflow `.github/workflows/techdoc.yml` de NautiLink envoie un `repository_dispatch` (`nautilink-docs`) ; il lui faut le secret `TECHDOC_TOKEN` (voir ci-dessous) ;
- chaque nuit, en filet de sécurité, et à la demande : dernière version de `main` de NautiLink ;
- à chaque push sur `main` de ce dépôt : version pointée par le sous-module.

### Secret `TECHDOC_TOKEN` (dans NautiLink)

1. GitHub → Settings (du compte) → Developer settings → Personal access tokens → **Fine-grained tokens** → Generate new token.
2. Repository access : **Only select repositories** → `gmoulard/NautiLink-techDoc`.
3. Permissions → Repository permissions → **Contents : Read and write** (exigé par GitHub pour `repository_dispatch`).
4. Copier le jeton, puis dans le dépôt **NautiLink** : Settings → Secrets and variables → Actions → New repository secret, nom `TECHDOC_TOKEN`.

Le jeton expire (durée choisie à sa création) : le renouveler et remplacer le secret. Sans secret, l'étape est sautée sans échec et seule la republication de la nuit a lieu.

## Construire en local

```bash
git clone --recurse-submodules https://github.com/gmoulard/NautiLink-techDoc
cd NautiLink-techDoc
pip install -r requirements.txt
./outils/assembler.sh && mkdocs serve      # http://127.0.0.1:8000
```

## Mettre à jour la version de NautiLink pointée

```bash
git submodule update --remote nautilink
git commit -am "NautiLink : documentation à jour" && git push
```
