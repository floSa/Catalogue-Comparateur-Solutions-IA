# Tandem

**Un catalogue sourcé des modèles et des outils de développement assisté par IA, où aucun score n'est publié sans dire qui l'a mesuré.**

![Python](https://img.shields.io/badge/Python-%E2%89%A53.12-3776AB?logo=python&logoColor=white)
![uv](https://img.shields.io/badge/uv-package_manager-DE5FE9?logo=uv&logoColor=white)
![PyYAML](https://img.shields.io/badge/PyYAML-6.0.1-CB171E?logo=yaml&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/CI-GitHub_Actions-2088FF?logo=githubactions&logoColor=white)

**[Consulter la page →](https://flosa.github.io/Catalogue-Comparateur-Solutions-IA/)** :
classements, tarifs d'API, forfaits, harnais, passerelles, OCR, modèles de décision et petits
modèles ouverts. Lisible sur téléphone.

## À quoi ça sert

Pour un développeur qui veut choisir un modèle et l'outil qui le pilote sans se fier à une annonce commerciale. Le principe :
un score appartient à un **modèle, un harnais et un effort de raisonnement**, pas à un modèle
seul. Chaque score renvoie à sa source, chaque tarif porte la date de son relevé.

## Architecture

`catalog/` (YAML) est la **seule source de vérité** ; la page et le Guide en sont générés.

```mermaid
flowchart LR
  src[(Classements<br/>publics)] -->|ingestion| cat[(catalog/<br/>YAML)]
  web[Pages de<br/>tarifs] -->|à la main| cat
  cat --> ctl[Tests +<br/>validate.py]
  ctl --> page[site/<br/>index.html]
  ctl --> guide[Guide et<br/>data/]
  page --> gh[GitHub<br/>Pages]
```

## Documentation

| Document | Contenu |
|---|---|
| [docs/CHOIX_ARCHITECTURE.md](docs/CHOIX_ARCHITECTURE.md) | Les choix, leurs alternatives et ce qui les ferait changer |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Composants, fichiers du catalogue, contrôles, pannes |
| [docs/CADRAGE.md](docs/CADRAGE.md) | Objectifs, périmètre, hypothèses |
| [docs/NOTE_DE_REPRISE.md](docs/NOTE_DE_REPRISE.md) | Ce qui reste à faire |
| [protocol/06_protocole_operatoire.md](protocol/06_protocole_operatoire.md) | Mettre à jour, pas à pas |
| [AGENTS.md](AGENTS.md) | Consignes pour un agent de code |
| [Guide complet](Guide_Complet_Solutions_Dev_IA_2026.md) | Tableaux comparatifs (généré) |

## Démarrage

Il faut [uv](https://docs.astral.sh/uv/) et Python 3.12 ou plus.

```bash
uv venv
uv pip install -r requirements.txt
uv run python pipeline/build_site.py     # puis ouvrir site/index.html
uv run python pipeline/worklist.py       # ce qui est à re-vérifier aujourd'hui
```

Aucun serveur, aucun port, aucune clé n'est nécessaire.

## Mettre à jour les données

Dans cet ordre (le détail est dans le [protocole](protocol/06_protocole_operatoire.md)) :

```bash
uv run python pipeline/epoch_ingest.py --force-download   # benchmarks, dont Terminal-Bench
uv run python pipeline/seed_catalog.py                    # nouveaux modèles mesurés
uv run python pipeline/apply_pricing.py                   # tarifs saisis à la main
uv run python pipeline/dm_ingest.py --force-download      # modèles de décision
uv run python pipeline/slm_ingest.py --force-download     # petits modèles
uv run python pipeline/hf_config_ingest.py --force-download  # structure des modèles
uv run python pipeline/validate.py
uv run python pipeline/build_guide.py
uv run python pipeline/build_site.py
uv run python pipeline/changelog.py                       # puis --snapshot
```

Une source en panne arrête le script sans rien abîmer. Hugging Face limite les requêtes
anonymes (erreur 429) : attendre cinq minutes, relancer **sans** `--force-download`.

## Configuration

Dans [catalog/_meta.yaml](catalog/_meta.yaml) : taux de change (`fx`), TVA (`vat`), seuils de
péremption (`freshness` : alerte à 90 jours, blocage à 180 pour un tarif), fenêtre des modèles
suivis (`scope`, 12 mois).

| Variable | Défaut | Effet |
|---|---|---|
| `AA_API_KEY` | vide | Active le recoupement des tarifs avec Artificial Analysis (`crosscheck_aa.py`) |

## Où changer quoi

| Pour changer | Ouvrir |
|---|---|
| Un tarif d'API, un forfait, un harnais | `catalog/pricing_verified.yaml`, `plans.yaml`, `tools.yaml` |
| Les benchmarks suivis ou écartés | `CURATION` et `REJECTED` dans `pipeline/epoch_ingest.py` |
| L'affichage de la page | `pipeline/build_site.py` |
| Ce qui bloque une publication | `pipeline/validate.py` et `tests/` |

## Tests

```bash
uv run python -m unittest discover -s tests
```

La CI les lance avec `validate.py` à chaque push et une fois par mois, et vérifie que les
sorties correspondent au catalogue. La page n'est publiée que si les deux passent. Les tests
prouvent la cohérence du pipeline, **pas l'exactitude d'un tarif recopié à la main**.

## Limites connues

- **L'écart propre au harnais n'est pas chiffré** : aucun benchmark suivi ne mesure un même
  modèle sous deux harnais.
- **Benchmarks d'une source principale** (Epoch AI) ; le recoupement est inactif sans clé.
- Des lignes de Terminal-Bench sont **écartées** quand leur modèle est inconnu d'Epoch ;
  l'ingestion les nomme.
- Les onglets OCR et petits modèles mêlent mesures tierces et **chiffres publiés par les
  éditeurs**, ces derniers hachurés.
- Les tarifs affichent le premier palier et l'heure de pointe ; les autres sont en note.
- Les données de conformité (rétention, résidence, SSO) sont presque toutes vides.
- Les fiches des petits modèles et des modèles de décision se revérifient à la main ; le plan
  de travail dit lesquelles sont en retard.
- Aucun classement de « meilleur modèle », aucun score composite maison.

## Structure du projet

```text
catalog/     source de vérité (YAML) ; certains fichiers sont générés
pipeline/    ingestion, contrôle, génération
tests/       invariants du pipeline et de la page
protocol/    méthode
content/     textes du Guide écrits à la main
docs/        documentation
snapshots/   instantanés datés, base des CHANGELOG-*.md
data/        fiches par catégorie (généré)
site/        page publiée (générée)
```

## Licences & composants

| Composant | Rôle | Licence |
|---|---|---|
| Python | Langage | PSF |
| PyYAML | Lecture du catalogue | MIT |
| Epoch AI | Benchmarks | CC BY 4.0 |
| LMArena, Vectara | Classements des petits modèles | CC BY 4.0, Apache-2.0 |
| **Ce projet**, code | [LICENSE](LICENSE) | MIT, Copyright (c) 2026 floSa |
| **Ce projet**, contenu | [LICENSE-CONTENT](LICENSE-CONTENT) | CC BY 4.0 |

Les autres sources et leurs conditions sont dans [ATTRIBUTION.md](ATTRIBUTION.md).
L'attribution d'Epoch AI est obligatoire dans toute republication.
