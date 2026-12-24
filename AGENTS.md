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

## Mettre à jour

**Une seule procédure : [`protocol/06_protocole_operatoire.md`](./protocol/06_protocole_operatoire.md).**
La suivre dans l'ordre. Elle commence par `uv run python pipeline/veille.py` (ce qui a bougé ou
vieilli) et `uv run python pipeline/worklist.py` (ce qui manque).

Environnement : `uv venv && uv pip install -r requirements.txt` (Python 3.12 ou plus, PyYAML).

Deux portes avant publication : les tests (`uv run python -m unittest discover -s tests`) puis
`uv run python pipeline/validate.py`. **Tant que l'une échoue, on ne publie pas.**

La page n'a aucune dépendance externe hors les polices Google Fonts.

## Licences

Les données de benchmark viennent d'Epoch AI sous CC-BY 4.0 : l'attribution est
obligatoire dans toute republication. Terminal-Bench 4.1 est lu sur tbench.ai et
cité comme tel. Voir `ATTRIBUTION.md`.
