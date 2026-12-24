# Ce qui peut entrer au catalogue

Les règles d'admission. Les adresses, les commandes et l'ordre des gestes sont dans la
procédure unique : [06_protocole_operatoire.md](06_protocole_operatoire.md).

---

## 1. Règle fondamentale

> **Aucun chiffre n'entre au catalogue sans une source vérifiable, une date de
> vérification, et un niveau de provenance.**

Un chiffre sans source n'est pas une donnée : c'est une rumeur. Le validateur
(`pipeline/validate.py`) refuse la publication si cette règle est violée.

En cas de doute, la bonne action est **de laisser le champ vide et marqué
`unverified`**, jamais de recopier une valeur plausible. Un trou déclaré est
exploitable ; un chiffre inventé contamine tout le document.

---

## 2. Hiérarchie de provenance

Définie dans `catalog/_meta.yaml`, du plus fiable au moins fiable. Quand deux
sources se contredisent, **la plus haute dans cette liste gagne**, et la
contradiction est consignée dans le champ `note`.

| Niveau | Signification | Exemple |
| :-- | :-- | :-- |
| `independent_run` | Un tiers a **exécuté** le benchmark lui-même | Epoch AI, Vals AI |
| `official_pricing_page` | Page `/pricing` du fournisseur, consultée directement | anthropic.com/pricing |
| `independent_leaderboard` | Leaderboard officiel du benchmark | tbench.ai, swebench.com |
| `official_docs` | Documentation technique du fournisseur | docs.claude.com/models |
| `self_reported` | Chiffre publié par le lab **sur son propre modèle** | blog d'annonce, model card |
| `community` | Agrégateur tiers, article, comparatif | billets de blog, forums |
| `inferred` | Déduit ou estimé | jamais publiable sans mention |

**Le cas `self_reported` est le piège principal des benchmarks.** Un lab qui
publie le score de son propre modèle choisit son harnais, son budget de calcul
au test, et le moment de la mesure. Ces scores ne sont pas faux, mais ils ne sont
pas comparables à un run indépendant. Ils doivent être **étiquetés comme tels
dans toute publication**.

---

## 3. Sources admises et licences

| Donnée | Source admise |
| :-- | :-- |
| Benchmarks | Epoch AI (CC BY 4.0, attribution obligatoire), leaderboard officiel du benchmark |
| Recoupement facultatif | [Artificial Analysis Data API](https://artificialanalysis.ai/data-api/docs) : clé dans `.env`, attribution visible, redistribution à négocier |
| Tarifs d'API et forfaits | **La page officielle de l'éditeur, et elle seule.** Ni comparatif, ni article, ni mémoire d'un modèle de langage |
| Outils | Site et dépôt de l'éditeur |

Conditions détaillées : [ATTRIBUTION.md](../ATTRIBUTION.md).

**Un modèle entre au catalogue** s'il apparaît dans une source de benchmark vérifiable, pas sur
la foi d'une annonce (`pipeline/seed_catalog.py` applique la règle).

Certains benchmarks publient en pourcentage, d'autres en fraction : normaliser avant de
comparer. Un Intelligence Index ou un Decision Index est versionné : deux versions ne se
comparent pas.

---

## 4. Traces

Les données brutes téléchargées vont dans `sources/raw/` (non versionné). À chaque édition,
`pipeline/changelog.py` fige un instantané du catalogue dans `snapshots/`, base de comparaison
de l'édition suivante.
