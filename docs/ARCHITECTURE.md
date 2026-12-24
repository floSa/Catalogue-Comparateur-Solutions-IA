# Architecture

Le comment. Le pourquoi des choix est dans [CHOIX_ARCHITECTURE.md](CHOIX_ARCHITECTURE.md).

## 1. Principe

**`catalog/` est la seule source de vérité.** La page, le Guide et `data/` en sont générés :
les corriger à la main est sans effet, et la CI échoue s'ils ne correspondent pas au catalogue.
Les sorties ne dépendent pas du jour où on les construit : elles affichent la date du relevé.

---

## 2. Composants

| Script | Rôle | Écrit |
|---|---|---|
| [epoch_ingest.py](../pipeline/epoch_ingest.py) | Export Epoch AI ; choix des benchmarks suivis et écartés | `benchmarks.yaml`, `scores.yaml` |
| [tbench_ingest.py](../pipeline/tbench_ingest.py) | Terminal-Bench 4.1, lu dans la page de tbench.ai (pas d'API) | appelé par le précédent |
| [seed_catalog.py](../pipeline/seed_catalog.py) | Modèles et fournisseurs issus des mesures | `models.yaml`, `labs.yaml` |
| [apply_pricing.py](../pipeline/apply_pricing.py) | Fusionne les tarifs saisis | `models.yaml` |
| [dm_ingest.py](../pipeline/dm_ingest.py) | Jev Decision Index, JevBench | `dm_scores.yaml` |
| [slm_ingest.py](../pipeline/slm_ingest.py) | Epoch, LMArena, Vectara | `slm_scores.yaml` |
| [hf_config_ingest.py](../pipeline/hf_config_ingest.py) | Structure des modèles (`config.json`) | `archi.yaml` |
| [net.py](../pipeline/net.py) | Téléchargement qui ne détruit pas le cache | `sources/raw/` |
| [worklist.py](../pipeline/worklist.py) | Ce qui est à vérifier | rien |
| [validate.py](../pipeline/validate.py) | Contrôles du catalogue, code 1 si erreur | rien |
| [veille.py](../pipeline/veille.py) | Adresses, dépôts, versions et dates ; signale, mensuel dans GitHub | rien |
| [crosscheck_aa.py](../pipeline/crosscheck_aa.py) | Écarts avec Artificial Analysis | rien |
| [build_guide.py](../pipeline/build_guide.py) | Guide et fiches | Markdown |
| [build_site.py](../pipeline/build_site.py) | Page autonome | `site/index.html` |
| [changelog.py](../pipeline/changelog.py) | Écarts depuis l'édition précédente, instantané | `CHANGELOG-*.md`, `snapshots/` |

---

## 3. Catalogue

| Saisi à la main | Contenu |
|---|---|
| [_meta.yaml](../catalog/_meta.yaml) | Change, TVA, péremption, fenêtre, ordre de confiance des sources |
| [pricing_verified.yaml](../catalog/pricing_verified.yaml) | **Seul endroit où s'écrit un tarif d'API**, ou le motif de son absence |
| [plans.yaml](../catalog/plans.yaml), [tools.yaml](../catalog/tools.yaml) | Forfaits ; harnais et passerelles |
| `ocr.yaml`, `dm.yaml`, `slm.yaml` | Fiches de modèles ; scores OCR dans `ocr_benchmarks.yaml` |
| `benchmark_guide.yaml`, `hf_depots.yaml` | Explications des benchmarks ; dépôts Hugging Face |

`scores.yaml`, `benchmarks.yaml`, `dm_scores.yaml`, `slm_scores.yaml` et `archi.yaml` sont
générés. `models.yaml` est **réécrit** par `seed_catalog.py` puis `apply_pricing.py` : une
correction à la main y serait perdue.

### Un tarif se saisit une fois

| Mécanisme | Usage |
|---|---|
| `applies_to` | Autres identifiants du même modèle facturé (instantané daté, alias) |
| Variante | `_high`, `_32K` : réglage d'exécution, même tarif unitaire, propagé seul |
| `no_public_price` | Pas de tarif éditeur (poids ouverts, retiré, passerelle), avec son motif |

### Une mesure

Modèle, effort, harnais, protocole, score, erreur type, coût réel du run quand il est publié,
provenance et adresse de la source.

---

## 4. Contrôles

| Famille de `validate.py` | Vérifie |
|---|---|
| Référentiel | Références croisées entre fichiers |
| Provenance | Tout chiffre porte source, date et niveau de confiance |
| Fraîcheur | Alerte à 90 jours ; un tarif de plus de 180 jours bloque |
| Cohérence | Arithmétique des tarifs |
| Comparabilité | Harnais et protocoles différents ; premiers non séparés (IC 95 %) |
| Couverture | Trous de mesure, benchmarks saturés ou en sommeil |

---

## 5. Quand une source est en panne

| Cas | Comportement |
|---|---|
| Panne, délai de 90 s dépassé, page d'erreur | Le cache n'est pas remplacé, le script s'arrête |
| Format changé (fichier, colonne ou classement disparu) | Arrêt sans réécrire le catalogue |
| Quota Hugging Face (429) | `archi.yaml` et `dm_scores.yaml` non réécrits ; les lectures faites restent en cache |
| Dépôt Hugging Face fermé ou supprimé | La fiche le note, sans structure |

La page publiée continue d'afficher le dernier relevé, avec sa date.

---

## 6. Sécurité

| Point | État |
|---|---|
| Secrets | Aucun requis ; `.env` ignoré par Git |
| Données personnelles | Aucune |
| Contenus tiers dans la page | Noms et liens échappés ; seuls `http` et `https` deviennent cliquables |
| Appels sortants à la consultation | Google Fonts seulement |
| Données brutes | `sources/raw/`, non versionnées |

---

## 7. Une édition

```mermaid
sequenceDiagram
    participant O as Opérateur
    participant S as Sources
    participant C as catalog
    participant G as Publication
    O->>C: veille.py, worklist.py
    O->>S: ingestion et relevés
    O->>C: saisie, apply_pricing.py
    O->>C: validate.py, tests
    O->>G: build, changelog, push
    Note over G: la CI recontrôle puis publie
```
