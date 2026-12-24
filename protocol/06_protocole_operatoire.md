# Mettre à jour le référentiel

**C'est la seule procédure de mise à jour.** Elle se suit dans l'ordre, par une personne ou par
un agent. Ce qui a le droit d'entrer au catalogue est dit dans
[04_sources_et_collecte.md](04_sources_et_collecte.md).

## Règles

1. Aucun chiffre sans source lue, date de relevé et niveau de provenance. Dans le doute, laisser
   vide : un trou déclaré est exploitable, un chiffre plausible contamine tout.
2. `verified_on` est le jour où **ce chiffre a été lu à la source**. Jamais le jour du build ni
   celui de la publication, et jamais posé sur un bloc entier sans avoir lu chaque ligne.
3. Un score appartient au triplet (modèle × harnais × protocole).
4. On corrige dans `catalog/`. Le Guide, `data/`, `site/`, `scores.yaml`, `benchmarks.yaml`,
   `dm_scores.yaml`, `slm_scores.yaml`, `archi.yaml` et `models.yaml` sont générés.

## Quand

| Déclencheur | Quoi |
|---|---|
| Le 1er du mois : travail « veille » du contrôle GitHub en rouge | Une passe. Le détail est dans le résumé du run |
| Sortie d'un grand modèle ou annonce de prix | Étapes 1, 4, 5 puis 9 |

GitHub suspend les tâches planifiées d'un dépôt resté 60 jours sans commit : lancer alors le
contrôle à la main (onglet Actions, « Run workflow »), ou `pipeline/veille.py` sur son poste.

La veille signale et ne modifie rien. Elle ne voit pas un prix qui change à adresse égale :
c'est pourquoi un prix se relit au bout de 35 jours.

## Étape 0 : constater

```bash
uv venv && uv pip install -r requirements.txt
uv run python -m unittest discover -s tests     # doit être vert avant de toucher à quoi que ce soit
uv run python pipeline/veille.py                # ce qui a bougé ou vieilli (réseau)
uv run python pipeline/worklist.py              # ce qui manque ou est à relire, par priorité
```

**Bon quand** : les deux listes sont lues. Elles disent quoi traiter aux étapes suivantes.

## Étape 1 : benchmarks

À chaque passe.

| Source | Adresse |
|---|---|
| Epoch AI (export) | <https://epoch.ai/data/benchmark_data.zip> |
| Terminal-Bench | <https://www.tbench.ai/?version=4.1> (lu par la même commande) |

```bash
uv run python pipeline/epoch_ingest.py --force-download
uv run python pipeline/seed_catalog.py          # ajoute les modèles nouvellement mesurés
uv run python pipeline/apply_pricing.py         # obligatoire : seed réécrit models.yaml sans tarifs
```

**Bon quand** : aucune ligne `✗` ; le nombre de mesures n'a pas chuté ; aucune ligne « benchmark non
classé » (sinon le mettre dans `CURATION` ou dans `REJECTED` avec son motif, dans
`epoch_ingest.py`). Les lignes Terminal-Bench écartées sont nommées : n'ajouter un alias dans
`tbench_ingest.py` que si l'identité du modèle est certaine.

- Une nouvelle version de Terminal-Bench est signalée par la veille : changer `URL`, `CACHE` et
  `NAME` dans `tbench_ingest.py`, et la fiche dans `benchmark_guide.yaml`.
- Benchmark saturé (au-delà de 92 % du plafond) ou en sommeil (90 jours de retard) : chercher
  une version plus récente à la source d'origine avant de le retirer.
- Un modèle sorti de la fenêtre (`scope.model_window_months`) : retirer aussi son entrée de
  `pricing_verified.yaml`, sinon il revient comme « commercialisé non mesuré ».

## Étape 2 : classements ingérés des autres familles

À chaque passe.

| Source | Commande | Bon quand |
|---|---|---|
| [Jev Decision Index](https://huggingface.co/spaces/multimodalart/jev-decision-index) et [JevBench](https://benchmarkheaven.com/jev-models) | `uv run python pipeline/dm_ingest.py --force-download` | Les deux comptes de lignes sont non nuls |
| Epoch, [LMArena](https://lmarena.ai/leaderboard), [Vectara](https://github.com/vectara/hallucination-leaderboard) | `uv run python pipeline/slm_ingest.py --force-download` | Aucun `✗` |
| `config.json` sur Hugging Face | `uv run python pipeline/hf_config_ingest.py --force-download` | Aucun `✗` |

Si la révision de JevBench ou la suite du Jev Index a changé (en-tête de `dm_scores.yaml`),
relire leur explication dans `benchmarks` de `dm.yaml` : elle est écrite à la main.

**En cas de panne** : le script s'arrête sans rien réécrire. Relancer plus tard. Sur une erreur
429 de Hugging Face, attendre cinq minutes et relancer **sans** `--force-download` : les
lectures faites sont gardées.

## Étape 3 : classements relevés à la main

À chaque passe.

### Artificial Analysis Decision Index

- Adresse : <https://artificialanalysis.ai/evaluations/artificial-analysis-decision-index>,
  méthode sur <https://artificialanalysis.ai/methodology/decision-index>.
- Geste : pas d'export. Dans le code source de la page, chaque modèle est un objet portant
  `indexScore`, `scores`, `costPerTaskUsd` et `timePerTaskMs`. Reporter **tous** les modèles
  dans `aa_scores` de `catalog/dm.yaml`.
- Bon quand : la somme pondérée des épreuves (poids de la page méthode) redonne chaque indice.
- **Une nouvelle version ne se compare pas à l'ancienne** (la veille la signale) : remplacer
  toutes les lignes, puis réécrire la fiche `aa-decision-index` et les colonnes `VUES` de
  `build_site.py`.

### OCR

- Adresses : champ `classement` de `catalog/ocr_benchmarks.yaml`.
- Geste : reporter les nouvelles lignes avec leur `provenance` (officiel, editeur, tiers) ;
  mettre `mis_a_jour` et `verified_on`.
- Bon quand : les premiers du classement d'origine sont au catalogue, avec une fiche dans
  `ocr.yaml`, ou écartés avec un motif.

## Étape 4 : tarifs API

Relire ce que la veille et le plan de travail listent : **les prix déjà saisis comme les
cases vides**. Saisie dans `catalog/pricing_verified.yaml` et nulle part ailleurs, en **USD par
million de jetons** (entrée, entrée en cache, écriture en cache, sortie). Jamais d'euros.

Arrêts annoncés, à lire pour chaque éditeur relu :
<https://developers.openai.com/api/docs/deprecations>, <https://docs.mistral.ai/models/overview>
(bas de page), <https://platform.claude.com/docs/en/about-claude/model-deprecations>,
<https://ai.google.dev/gemini-api/docs/deprecations> ; les autres l'écrivent sur leur grille.

| Éditeur | Grille | Geste |
|---|---|---|
| Anthropic | <https://platform.claude.com/docs/en/about-claude/pricing> | Ajouter `.md` pour le texte |
| OpenAI | <https://developers.openai.com/api/docs/pricing> | Navigateur, bouton « All models » ; barème **Standard** ; recouper avec `/api/docs/models/<id>` |
| Google | <https://aistudio.google.com/docs/pricing> | Navigateur ; paliers et dates de promotion |
| DeepSeek | <https://api-docs.deepseek.com/quick_start/pricing/index.html> | Heures pleines et creuses |
| Alibaba | <https://www.alibabacloud.com/help/en/model-studio/model-pricing> | Lignes « International » (Singapour), pas « Global » |
| Mistral | <https://docs.mistral.ai/inference/pricing> | Navigateur |
| Moonshot | <https://platform.kimi.ai/docs/pricing/chat> | Navigateur (tableaux en JavaScript) |
| Z.ai | <https://docs.z.ai/guides/overview/pricing> | |
| xAI | <https://docs.grok.com/developers/models> | Code source : `promptTextTokenPrice`, `cachedPromptTokenPrice`, en 1e-4 $ par million ; ignorer les lignes régionales |
| Meta | <https://dev.meta.ai/docs/pricing-rate-limits> | Navigateur ; une seule page pour tous les modèles, retraits de variantes compris |
| Amazon | <https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html> | Profil Global |
| MiniMax | <https://platform.minimax.io/docs/pricing/overview> | Ajouter `.md` pour le texte et les remises |

« Navigateur » : la page ne donne pas ses prix à un simple téléchargement.

Pour chaque ligne lue :

| Ce qu'on voit | Ce qu'on écrit |
|---|---|
| Même prix | `verified_on` du jour |
| Prix différent | le nouveau prix et `verified_on` ; le changelog le signalera |
| Tarif de lancement ou remise datée | `promo_until` **et** `promo_note` avec le prix d'après |
| Remise sans date | `promo_note` qui dit quel prix est affiché |
| Paliers de contexte, heures creuses | `tier_note`, `offpeak` |
| Modèle absent de la grille | ouvrir sa fiche et la page des arrêts. Déprécié ou arrêté : retirer le bloc `pricing`. Modèle mesuré : le mettre dans `no_public_price` avec le motif et la date. Modèle jamais mesuré : supprimer son entrée, il quitte le catalogue et le changelog le dit (`apply_pricing.py` avertit si on l'a mis dans `no_public_price`). Sinon le noter et attendre la passe suivante avant de le classer |
| Arrêt annoncé, prix encore affiché | garder le prix, ajouter `retrait_le` ; la veille le signale le jour venu |
| Marqué « retiré » mais encore chiffré (plateforme tierce) | garder le prix, `tier_note` qui dit où il reste vendu |
| Modèle remplacé mais toujours vendu | `superseded` avec la date ; son prix reste affiché, donc relu |

- Plusieurs identifiants pour **le même** modèle facturé : `applies_to`. Jamais un modèle
  « proche » (Opus 4.1 et Opus 4.6 diffèrent du simple au triple). Les suffixes de réglage
  (`_high`, `_32K`) sont propagés seuls.
- Modèle sans tarif éditeur (poids ouverts, alias de revendeur) : `no_public_price`, motif
  obligatoire.
- Modèle annoncé, pas encore sur la grille : `source_override` vers l'annonce.
- La fenêtre de contexte ne se lit pas sur la grille ni ne se déduit d'un palier, mais sur la
  fiche du modèle, saisie avec `context_source` : Anthropic
  `platform.claude.com/docs/en/models/<nom>/overview`, OpenAI
  `developers.openai.com/api/docs/models/<id>`, Google `deepmind.google/models/gemini/<famille>/`,
  Alibaba `…/model-studio/<id-avec-tirets>`, Z.ai `docs.z.ai/guides/llm/<id>`, Mistral
  `docs.mistral.ai/models/<nom-version>`.
- Adresse qui a changé : la mettre dans `labs.yaml`, `SOURCES` (`apply_pricing.py`),
  `seed_catalog.py`, et le piège dans `GOTCHAS` (`worklist.py`).

```bash
uv run python pipeline/apply_pricing.py
```

**Bon quand** : aucune ligne d'avertissement ; la veille ne liste plus les lignes relues.

## Étape 5 : forfaits

Au bout de 35 jours, ou quand le plan de travail le demande. Adresses : `source.url` de
`catalog/plans.yaml`. Plusieurs pages exigent un navigateur.

Relever **tous les paliers de la page**, pas seulement ceux déjà connus : prix HT en USD par
mois, ce qui est inclus, prix annuel s'il diffère, minimum de sièges, présence de l'agent en
ligne de commande. Palier disparu : retirer la ligne et sa référence `plans` dans `tools.yaml`.

**Bon quand** : chaque palier de la page a sa ligne, et les tests passent.

## Étape 6 : harnais et outils

Fichier `catalog/tools.yaml`. Traiter d'abord les signaux de la veille (dépôt archivé, site
redirigé, adresse morte), puis les fiches listées par le plan de travail.

| Signal | Geste |
|---|---|
| Dépôt archivé, ou annonce d'arrêt | `status: retired`, date et constat dans `verification.finding`. Ne pas supprimer la fiche |
| Site ou dépôt redirigé | Vérifier le nom : renommage (nom, `url`, `repo_url`, licence), rachat, ou simple déplacement |
| Domaine qui ne répond plus | Chercher le successeur dans le dépôt, sinon `retired` |
| Site « aucune réponse » dans la partie « pour information » | L'ouvrir dans un navigateur ; s'il est bien mort, même geste |
| Prix ou formule changés | Étape 5 |

Pour chaque fiche relue : projet vivant, adresses, modèle économique, capacités (gratuit, clé
personnelle, MCP, modèles locaux, sourcées dans `caps_sources`). La catégorie se lit sur la page
de l'éditeur et dans son dépôt, jamais dans la presse.

**Nouveaux outils**, à chaque passe, les deux recherches :

1. Éditeur par éditeur (`labs.yaml`) : application de bureau, agent en ligne de commande,
   extension, forfait. Regarder **toutes** ses organisations GitHub. Noter le résultat, même
   vide, dans `tooling` (`checked_on`).
2. Recherche large : `"AI code editor" 2026`, `"autonomous coding agent" CLI 2026`,
   `site:github.com "coding agent" stars:>2000`.

Tout harnais nommé par une mesure est catalogué ou écarté avec un motif (`ecartes`). Un même
outil écrit de deux façons se réunit dans `HARNESS_NAMES` (`epoch_ingest.py`).

## Étape 7 : fiches de modèles (OCR, décision, petits modèles)

Au bout de 45 jours (90 pour l'OCR), selon le plan de travail. Fichiers `ocr.yaml`, `dm.yaml`,
`slm.yaml`.

- Relire la licence sur la fiche Hugging Face **et** le fichier `LICENSE` du dépôt, et chercher
  une nouvelle version (dépôt renommé compris).
- Nouveaux venus en tête d'un classement : ouvrir une fiche ou les écarter avec un motif.
- `motif` rattache les lignes d'un classement à une fiche : après un relevé, vérifier qu'un
  modèle d'un autre éditeur ne tombe pas sur la fiche (un test le contrôle pour AA).

## Étape 8 : taux de change

Au bout de 90 jours. <https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml> donne
1 EUR en USD. Dans `fx` de `_meta.yaml` : `eur_usd`, son inverse `usd_eur`, `verified_on`,
`note`.

## Étape 9 : clore l'édition

Mettre `audit.edition`, `label`, `previous_edition` et `next_review_due` à jour dans
`_meta.yaml`, puis :

```bash
uv run python pipeline/validate.py              # code 0, sinon on s'arrête
uv run python pipeline/changelog.py             # écrit CHANGELOG-<date>.md
uv run python pipeline/build_guide.py
uv run python pipeline/build_site.py
uv run python -m unittest discover -s tests
uv run python pipeline/changelog.py --snapshot  # en dernier
```

Un changelog refait le jour même se comparerait à l'instantané du jour : déplacer d'abord
`snapshots/<date>.json` hors du dépôt. Il écrase aussi le changelog : recopier ensuite les
paragraphes ajoutés à la main.

Commiter catalogue, sorties, changelog et instantané ensemble. La publication part au push sur
`main` si les tests et `validate.py` passent.

**Bon quand** : la page publiée affiche la date du relevé, et le contrôle GitHub est vert.

Les alertes de `validate.py` disent ce que le document n'a pas le droit d'affirmer : ne pas
titrer sur un vainqueur quand les deux premiers ne sont pas départagés.

## Rendre compte

Dire ce qui a été relu, ce qui a changé, ce qui **n'a pas** été relu et pourquoi.

## Pièges déjà rencontrés

| Piège | Comment on le voit | Geste |
|---|---|---|
| Page de tarifs déplacée ou redirigée | Veille, « redirigé vers » | Étape 4, mettre l'adresse à jour |
| La nouvelle page ne porte plus les prix (autre page, vide sans JavaScript) | Aucun montant trouvé | Navigateur ; sinon ne rien re-dater |
| Plusieurs barèmes sur une page | La fiche du modèle contredit la grille | La fiche et le barème Standard font foi |
| Classement passé à une nouvelle version | Veille, « la source publie la version » | Étape 3 ; ne pas mélanger deux versions |
| Modèle arrêté, prix toujours affiché sur sa fiche | Page des arrêts de l'éditeur ; veille si `retrait_le` | La page des arrêts fait foi |
| Variante retirée, encore citée dans une note | Relire la grille en entier, pas la seule ligne | Corriger `tier_note` |
| Tarif de lancement resté affiché | `validate.py` et veille, si `promo_until` est saisi | Toujours saisir la date de fin |
| Date de publication prise pour date du relevé | Un test compare les sorties à la date du jour | Ne pas toucher à `verified_on` sans lecture |
| Panne ou quota pendant une ingestion | `✗` et arrêt | Relancer, sans `--force-download` après un 429 |
| Source qui change de format | `✗ fichier absent`, `colonne introuvable` ou zéro ligne | Corriger `COLUMN_MAP` ou le script |
| Outil abandonné ou renommé | Veille, « archivé » ou « renommé » | Étape 6 |
| Modèle absent d'une grille puis revenu | Changelog qui oscille | Attendre une passe avant de le classer |
| Absent d'une source de benchmark, pris pour inexistant | Il figure chez son éditeur | Vérifier chez l'éditeur |
| Benchmark figé masqué par un benchmark actif | « en sommeil » au plan de travail | Juger la fraîcheur benchmark par benchmark |
| Score attribué au mauvais modèle par un `motif` | Test des fiches de décision ; relecture | Resserrer le `motif` |
