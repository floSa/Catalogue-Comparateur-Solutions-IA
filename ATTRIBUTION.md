# Attribution des sources

Ce référentiel agrège des données produites par des tiers. Toute republication,
totale ou partielle, doit conserver les attributions ci-dessous.

## Epoch AI — Capabilities & Benchmarking

Les scores de benchmark de `catalog/scores.yaml` et le registre
`catalog/benchmarks.yaml` proviennent de cette source, à l'exception de
Terminal-Bench 4.1 (section suivante).

> Epoch AI, *Capabilities & Benchmarking*. Publié en ligne sur epoch.ai.
> Consulté sur https://epoch.ai/benchmarks

Licence : [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/).
Libre d'usage, de distribution et de reproduction **sous réserve de crédit**.

Epoch agrège elle-même des résultats externes qui conservent leur licence
d'origine ; le champ `source_url` de chaque score renvoie à la source amont.

```bibtex
@misc{EpochLLMBenchmarkingHub2024,
  title  = {{Capabilities & Benchmarking}},
  author = {{Epoch AI}},
  year   = {2026},
  url    = {https://epoch.ai/benchmarks}
}
```

## Terminal-Bench 4.1 — tbench.ai

Epoch AI ne relaie que Terminal-Bench 2.0. Les scores de Terminal-Bench 4.1 sont lus
sur le leaderboard officiel par `pipeline/tbench_ingest.py`.

> Terminal-Bench, *Terminal-Bench 4.1 leaderboard*. Consulté sur
> https://www.tbench.ai/leaderboard/terminal-bench/4.1

Le leaderboard ne publie pas de licence explicite pour ses données : elles sont
citées avec leur source, score par score (`source_url`), et ne sont pas
redistribuées sous forme brute (`sources/raw/` n'est pas versionné).

## Artificial Analysis

`pipeline/crosscheck_aa.py` interroge cette API pour **recouper** les tarifs du
catalogue. Il n'écrit rien : il signale les écarts, qui s'arbitrent selon la
hiérarchie de provenance.

Si des données issues de cette API venaient à être **affichées**, leurs conditions
imposent une **attribution visible** sur la page concernée. En l'état, le
référentiel ne les publie pas — il s'en sert uniquement comme contre-témoignage.

Source : [Artificial Analysis](https://artificialanalysis.ai) —
https://artificialanalysis.ai/data-api/docs

## Fournisseurs de modèles

Les tarifs proviennent des pages officielles de chaque fournisseur. L'URL exacte
et la date de relevé sont portées par chaque entrée du catalogue
(`pricing.source`). Les marques citées appartiennent à leurs détenteurs
respectifs.

## Contenu propre à ce dépôt

Deux régimes coexistent, dans deux fichiers distincts :

| Périmètre | Licence | Fichier |
| :-- | :-- | :-- |
| Code du pipeline et tests | MIT | [`LICENSE`](LICENSE) |
| Méthodologie, documentation, curation, Guide | CC BY 4.0 | [`LICENSE-CONTENT`](LICENSE-CONTENT) |

Le contenu est sous CC BY 4.0 par compatibilité avec les données d'Epoch AI dont il
dérive : retenir la même licence préserve la chaîne d'attribution en aval.

## Benchmarks OCR

Les scores de `catalog/ocr_benchmarks.yaml` sont relevés à la main sur les classements
officiels, chacun avec son `source_url` :

| Benchmark | Auteur | Classement | Licence des données |
|---|---|---|---|
| OmniDocBench | OpenDataLab (Shanghai AI Laboratory) | https://github.com/opendatalab/OmniDocBench | usage de recherche |
| Real5-OmniDocBench | PaddlePaddle (Baidu) | https://huggingface.co/datasets/PaddlePaddle/Real5-OmniDocBench | Apache-2.0 (pages héritées d'OmniDocBench) |
| olmOCR-Bench | Allen Institute for AI | https://github.com/allenai/olmocr/blob/main/olmocr/bench/README.md | ODC-BY-1.0 (attribution requise) |
| MDPBench | HUST | https://huggingface.co/spaces/Delores-Lin/MDPBench-leaderboard | Apache-2.0 (partie publique) |
| fr-bench-pdf2md | Probayes et OpenValue | https://github.com/ld-lab-pulsia/benchpdf2md | MIT |

Seuls des scores sont repris, jamais les documents des jeux de test. Les chiffres
publiés par un éditeur de modèle ou par un tiers (OpenBMB, LightOn…) sont marqués
comme tels (`provenance`) et renvoient à leur page d'origine.

## Modèles de décision

| Classement | Tenu par | Accès | Licence des données |
|---|---|---|---|
| Jev Decision Index | multimodalart (Space Hugging Face, communautaire) | `data/index.json`, ingéré par `pipeline/dm_ingest.py` | non précisée : scores cités avec leur source |
| JevBench | Benchmark Heaven | API publique `/api/jevbench/latest`, ingérée par `pipeline/dm_ingest.py` | MIT |
| Artificial Analysis Decision Index | Artificial Analysis | relevé à la main dans `catalog/dm.yaml` (pas d'export) | non précisée : scores cités avec leur source |

Les données brutes téléchargées restent dans `sources/raw/` (non versionné).

## Petits modèles ouverts (SLM)

| Classement | Tenu par | Accès | Licence des données |
|---|---|---|---|
| Epoch Capabilities Index, GPQA Diamond, OTIS Mock AIME | Epoch AI | archive `benchmark_data.zip`, lue par `pipeline/slm_ingest.py` | CC-BY 4.0 |
| Text Arena (catégorie « overall ») | LMArena | jeu de données Hugging Face `lmarena-ai/leaderboard-dataset`, lu par `pipeline/slm_ingest.py` | CC-BY 4.0 |
| Hallucination Leaderboard | Vectara | tableau du README du dépôt `vectara/hallucination-leaderboard`, lu par `pipeline/slm_ingest.py` | Apache-2.0 |

Les fiches des modèles (taille, architecture, licence) viennent de la fiche Hugging Face
de l'éditeur, dans `catalog/slm.yaml`.

## HF Viewer — hfviewer.com (service tiers, lien seul)

Les fiches de modèles dont l'URL pointe vers un dépôt Hugging Face portent un lien
« architecture » vers [hfviewer.com](https://hfviewer.com), service d'Embedl AB qui trace le
graphe d'architecture d'un modèle. Le référentiel n'en copie aucune donnée, n'en charge aucune
ressource et ne l'appelle jamais : le lien ne s'ouvre qu'au clic, en ligne. Le site pose des
cookies de son côté ; ses conditions d'usage ne sont pas publiées (seule une politique de
confidentialité l'est).
