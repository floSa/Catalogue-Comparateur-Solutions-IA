# Tandem — instructions pour les agents

Ce dépôt est un **référentiel de données**, pas une application. Sa valeur tient
entièrement à la traçabilité de ses chiffres : un chiffre sans source est un
défaut, au même titre qu'un test qui échoue.

Ce fichier est le point d'entrée pour tout agent (Claude Code, Antigravity,
Codex, Cursor, Copilot…). La méthodologie de référence est dans `protocol/`.

## Architecture

```
catalog/     ← SOURCE DE VÉRITÉ. C'est le seul endroit qu'on édite à la main.
pipeline/    ← scripts d'ingestion, validation et génération
site/        ← GÉNÉRÉ. Page HTML interactive.
data/        ← fiches Markdown par catégorie
protocol/    ← la méthodologie (fait autorité)
snapshots/   ← instantanés datés, base des changelogs
sources/raw/ ← données brutes téléchargées (non versionné)
```

Le Guide Markdown et `site/index.html` sont **générés**. Les corriger à la main
est inutile : le build suivant les écrase. On corrige dans `catalog/`.

Dans `catalog/`, deux fichiers sont eux-mêmes générés et ne s'éditent pas :
`benchmarks.yaml` et `scores.yaml` (voir `pipeline/epoch_ingest.py`), ainsi que `archi.yaml`
(voir `pipeline/hf_config_ingest.py`).

## Les deux règles

1. **Aucun chiffre sans `source.url` + `verified_on` + `status`.** En cas de
   doute, laisser vide et marqué `unverified`. Ne jamais combler un trou avec une
   valeur plausible : c'est la faute la plus grave possible ici.
2. **Un score de benchmark appartient au triplet (modèle × harnais × protocole)**,
   jamais au modèle seul. Publier un classement sans nommer le harnais est une
   erreur méthodologique.

## Par où commencer

```bash
uv run python pipeline/worklist.py
```

**C'est le point d'entrée de toute mise à jour.** Il répond à « qu'est-ce qui est
à vérifier maintenant ? » : ce qui n'a jamais été relevé, ce qui a dépassé sa date
de péremption, avec l'URL à ouvrir et les pièges d'accès déjà rencontrés
(redirections, 403, 404). Le suivre dans l'ordre BLOQUANT → IMPORTANT → À FAIRE.

Le protocole opératoire complet est dans
[`protocol/06_protocole_operatoire.md`](./protocol/06_protocole_operatoire.md).

Point souvent oublié : une mise à jour ne consiste pas seulement à **remplir les
cases vides**, mais à **re-contrôler ce qui est déjà là**. Un tarif relevé il y a
quatre mois a pu bouger. Tout écart constaté se consigne — il alimente le
changelog — plutôt que d'être corrigé silencieusement.

## Commandes

Environnement : `uv venv && uv pip install -r requirements.txt` (Python 3.12 ou plus, PyYAML).
La suite complète d'une mise à jour, dans l'ordre, est dans le [README](README.md#mettre-à-jour-les-données).

Deux portes avant publication : **les tests du pipeline** (`uv run python -m unittest discover
-s tests`) puis **`uv run python pipeline/validate.py`** (la donnée elle-même). **Tant que l'une
échoue, on ne publie pas.** Ses alertes disent ce que le document n'a pas le droit d'affirmer,
notamment les classements dont les deux premiers ne sont pas séparés statistiquement.

Après toute modification du catalogue, lancer `build_guide.py` **et** `build_site.py` : la CI
refuse des sorties qui ne correspondent pas.

La page n'a aucune dépendance externe hors les polices Google Fonts.

## Licences

Les données de benchmark viennent d'Epoch AI sous CC-BY 4.0 : l'attribution est
obligatoire dans toute republication. Terminal-Bench 4.1 est lu sur tbench.ai et
cité comme tel. Voir `ATTRIBUTION.md`.
