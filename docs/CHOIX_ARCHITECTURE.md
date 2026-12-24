# Choix d'architecture

Le besoin, les solutions possibles, celle retenue, et ce qui la ferait changer.

## Le besoin

Publier quelques milliers de chiffres venus de sources différentes, les uns ingérés, les autres
recopiés à la main, pour un lecteur qui doit pouvoir **remonter à la source**. Une seule
personne les tient à jour, par passes espacées. La consultation se fait souvent sur téléphone.

## Où vivent les données

| Solution | Pour | Contre |
|---|---|---|
| Tableur | Rien à installer | Ni historique lisible, ni contrôle automatique |
| SQLite ou PostgreSQL | Requêtes, contraintes | Changements illisibles en revue ; serveur ou binaire à gérer |
| **Fichiers YAML dans Git** | Chaque chiffre modifié se relit dans un diff ; annotations à côté de la valeur | Pas de requêtes ; fichiers générés volumineux ; chargement lent |

**Retenu : YAML**, parce que la valeur du projet est la traçabilité, et que `git log` la donne
sans rien construire. **Ferait changer** : plusieurs contributeurs en même temps, un besoin de
requêtes croisées, ou des tests devenus trop lents à charger le catalogue (30 s aujourd'hui).

## Comment le lecteur consulte

| Solution | Pour | Contre |
|---|---|---|
| Documents Markdown | Aucun code | Ni filtre ni graphique |
| Streamlit ou API et frontal | Interactif, écrit vite | Un serveur à héberger et à surveiller |
| **Une page HTML statique générée** | Gratuite (GitHub Pages), hors ligne, aucun serveur à attaquer | JavaScript et SVG écrits à la main ; environ 1,2 Mo chargés d'un bloc |

**Retenu : page statique**, sans bibliothèque (seules les polices viennent de Google Fonts).
**Ferait changer** : des graphiques nouveaux à répétition (passer à une bibliothèque), une
page trop lourde sur mobile (charger les données onglet par onglet), ou des annotations de
lecteurs (il faudrait un serveur). `build_site.py` mêle données, style et script dans un seul
fichier de 2 700 lignes : le découper est le premier remaniement utile.

## Comment les données entrent

| Solution | Pour | Contre |
|---|---|---|
| Tout à la main | Contrôle total | Intenable pour les benchmarks |
| Tout en lecture automatique, tarifs compris | Toujours frais | Les pages de tarifs changent de forme ; une erreur de lecture passe inaperçue |
| **Automatique pour les classements exportés, à la main pour les tarifs et forfaits** | Chaque prix est lu par quelqu'un, avec ses conditions | Les prix vieillissent entre deux passes |

**Retenu : mixte.** Le plan de travail, le seuil de relecture et un contrôle mensuel qui signale
sans rien modifier compensent le vieillissement.
**Limite constatée** : le 24/12/2026, un éditeur avait doublé ses forfaits alors que le seuil
de 90 jours venait à peine de les signaler ; un tarif de lancement expiré et un tarif d'API faux
étaient affichés avec moins de 45 jours d'âge. **Ferait changer** : une source de tarifs exportée et fiable,
ou la clé Artificial Analysis pour signaler les écarts sans relecture complète.

## Quand publier

**Retenu** : GitHub Actions, à chaque push sur `main`, après les tests et `validate.py`. Les
dates affichées sont celles du relevé, jamais celles de la publication. **Ferait changer** :
vouloir des benchmarks frais sans intervention (une tâche planifiée qui ouvre une demande de
fusion, jamais une publication directe).
