# NautiLink — documentation technique

Site de documentation technique de [NautiLink](https://github.com/gmoulard/NautiLink), publié sur GitHub Pages avec [MkDocs](https://www.mkdocs.org/) et le thème Material.

La documentation n'est pas recopiée : le dépôt NautiLink est relié par le **sous-module** `nautilink/` (branche `main`), et le site est construit à partir de ses fichiers `docs/`, `server/README.md` et `app/README.md`. La spécification reste écrite et corrigée dans NautiLink.

## Contenu

| Fichier | Rôle |
|---------|------|
| `nautilink/` | Sous-module : dépôt NautiLink. |
| `pages/` | Pages propres à ce site : accueil (`index.md`), API OpenAPI affichée avec Redoc (`api.md`). |
| `mkdocs.yml` | Configuration du site : menu, thème, Mermaid, ancres à la manière de GitHub. |
| `outils/assembler.sh` | Rassemble `pages/` et les documents de NautiLink dans `_sources/`. |
| `outils/liens.py` | Renvoie les liens vers des fichiers non publiés (code, `compose.yaml`, site de présentation) vers GitHub ou le site. |
| `.github/workflows/pages.yml` | Construction et publication sur GitHub Pages. |

## Activer GitHub Pages

1. Fusionner sur `main`.
2. Settings → Pages → Build and deployment → Source : **GitHub Actions**.
3. Actions → « Documentation technique (GitHub Pages) » → Run workflow (ou pousser sur `main`).

Le site est republié à chaque push sur `main`, chaque nuit et à la demande, avec la dernière version de `main` de NautiLink (sauf push : version pointée par le sous-module).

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
