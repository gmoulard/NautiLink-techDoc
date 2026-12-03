#!/usr/bin/env bash
# Assemble les sources du site dans _sources/ :
#   - pages/            pages propres à ce dépôt (accueil, API) ;
#   - nautilink/docs/, nautilink/server/README.md, nautilink/app/README.md :
#     documentation du dépôt NautiLink (sous-module), aux mêmes chemins que dans
#     NautiLink pour que ses liens relatifs restent valables. Les liens vers
#     d'autres fichiers (code, compose.yaml, site) sont renvoyés vers GitHub
#     par outils/liens.py au moment de la construction.
# Usage : outils/assembler.sh   (depuis la racine du dépôt)
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -f nautilink/docs/02-regles-metier.md ]; then
  echo "Sous-module absent : git submodule update --init" >&2
  exit 1
fi

rm -rf _sources
mkdir -p _sources/server _sources/app
cp -r nautilink/docs _sources/docs
cp nautilink/server/README.md _sources/server/README.md
cp nautilink/app/README.md _sources/app/README.md
cp -r pages/. _sources/

# Commit de NautiLink documenté, affiché en page d'accueil.
commit=$(git -C nautilink rev-parse HEAD)
date=$(git -C nautilink log -1 --format=%cs)
sed -i -e "s/@COMMIT@/$commit/g" -e "s/@COMMIT_COURT@/${commit::7}/g" -e "s/@DATE@/$date/g" _sources/index.md
# Page « Versions » : dernières versions, versions en production, historique.
python3 outils/versions.py || python outils/versions.py
echo "Sources assemblées (NautiLink ${commit::7} du $date)"
