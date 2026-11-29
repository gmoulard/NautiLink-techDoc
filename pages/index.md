# Documentation technique de NautiLink

Documentation tirée du dépôt [NautiLink](https://github.com/gmoulard/NautiLink), relié à ce dépôt par le sous-module `nautilink/`. Elle n'est pas recopiée : chaque publication reprend les fichiers de `docs/` de NautiLink et les README du serveur et de l'application.

Version documentée : commit [`@COMMIT_COURT@`](https://github.com/gmoulard/NautiLink/commit/@COMMIT@) du @DATE@.

En cas d'écart entre documents, l'ordre de priorité est : [règles métier](docs/02-regles-metier.md), puis [décisions](docs/07-decisions.md) (la plus récente l'emporte), puis [cahier des charges](docs/01-cahier-des-charges.md).

## Par où commencer

| Besoin | Page |
|--------|------|
| Sens d'un mot | [Glossaire](docs/00-glossaire.md) |
| Périmètre, écrans, architecture générale | [Cahier des charges](docs/01-cahier-des-charges.md) |
| Comportement exact, cas limites (`RG-…`) | [Règles métier](docs/02-regles-metier.md) |
| Serveur, base, fichiers, e-mails, push, synchronisation | [Architecture technique](docs/08-architecture.md) |
| API du serveur | [API (OpenAPI)](api.md) |
| Versions, builds, compatibilité | [Versions](docs/09-versions.md) |
| Serveur Go : construction, essais, déploiement | [Serveur](server/README.md) |
| Application Flutter : construction, modes | [Application](app/README.md) |
| Scénarios de tests (`TS-…`) | [Scénarios fonctionnels](docs/tests/scenarios-fonctionnels.md) |
| Pourquoi une règle est ainsi (`D-…`) | [Décisions](docs/07-decisions.md) |
| Ce qui n'est pas décidé (`Q-…`) | [Questions ouvertes](docs/06-questions-ouvertes.md) |
