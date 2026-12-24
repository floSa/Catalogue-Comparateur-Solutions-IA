# Cadrage — Tandem

Le pourquoi. Les choix techniques sont dans [CHOIX_ARCHITECTURE.md](CHOIX_ARCHITECTURE.md), leur
mise en œuvre dans [ARCHITECTURE.md](ARCHITECTURE.md).

---

## 1. Pitch

**Tandem** — un référentiel ouvert de l'offre de développement assisté par IA, modèles
de fondation et harnais d'exécution, construit pour résister à la vérification. Le nom
porte la thèse : les deux n'avancent qu'attelés, et c'est le couple qui se mesure.

1. **Mesurer** la performance des modèles sur des benchmarks réputés, en conservant le
   harnais, le protocole, l'incertitude et le coût réel de chaque mesure.
2. **Tarifer** l'accès à ces modèles : prix API au million de tokens et forfaits
   d'abonnement, relevés sur les pages officielles et convertis en euros HT et TTC.
3. **Rejouer** l'audit à intervalle régulier sans réinventer la méthode, avec un plan
   de travail qui dit ce qui est à re-vérifier et un validateur qui refuse de publier
   ce qui n'est pas défendable.

---

## 2. Objectifs et périmètre

**Dans le périmètre**

- Modèles de fondation des principaux laboratoires, tarifs API et forfaits SaaS.
- Harnais de développement : IDE dérivés, extensions, applications desktop, agents CLI,
  passerelles.
- Benchmarks de code, agentiques et de raisonnement, avec leur coût mesuré.
- Facturation vue depuis la France : autoliquidation professionnelle contre TVA
  particulier.

**Hors périmètre, volontairement**

- **Tout classement de « meilleur modèle ».** La question est mal posée : un score
  appartient au triplet *(modèle × harnais × effort)*.
- **Tout score composite maison.** Agréger des benchmarks aux protocoles différents
  produit un nombre sans signification.
- Latence perçue, ergonomie du harnais, qualité durable du code produit — trois facteurs
  qui pèsent souvent plus que quelques points de benchmark, et qu'aucune mesure
  disponible ne capture.
- Coût d'une journée de développement réelle. Le coût par tâche de benchmark n'en est
  qu'un proxy comparatif.

---

## 3. Contraintes

| Contrainte | Détail |
|---|---|
| Dépendances | Python 3.12 ou plus et PyYAML |
| Fonctionnement | Aucune clé d'API requise |
| Publication | Dépôt public. Code sous MIT, contenu sous CC BY 4.0 par compatibilité avec les sources |
| Portabilité | La méthode doit être applicable par un autre agent que Claude Code, ou par un humain |
| Sorties | Lisibles sans outil : Markdown et une page HTML autonome |

---

## 4. Hypothèses

- **Une mesure sans son protocole n'est pas comparable.** Le harnais, le budget de
  raisonnement et le nombre de tentatives déplacent les scores autant que le modèle.
  Elle est tenue par méthode, pas démontrée par les données actuelles : aucun benchmark suivi
  ne mesure un même modèle sous deux harnais.
  *Ce qui la remettrait en cause* : une normalisation du marché sur un harnais de
  référence unique.

- **Un chiffre sans source est une rumeur.** En cas de doute, le champ reste vide et
  marqué `unverified` plutôt que rempli d'une valeur plausible. Un trou déclaré est
  exploitable ; un chiffre inventé contamine tout le document.
  *Appliqué en septembre 2026* : les tarifs Mistral n'ont pas été saisis, la page
  tarifaire officielle n'ayant pas été localisée.

- **Les jeux de benchmark ont du retard sur les annonces commerciales.** Un modèle peut
  être vendu plusieurs mois avant d'être mesuré par un tiers indépendant. Ce décalage
  s'affiche, il ne se comble pas.
  *Cette hypothèse vient d'une erreur réelle* : l'absence d'un modèle des données Epoch
  avait été prise pour la preuve qu'il n'existait pas, alors qu'il figurait bien au
  catalogue officiel du fournisseur.

- **Le prix au token ne mesure pas le coût.** À effort différent, le tarif au token est
  identique et seule la consommation change. Comparer deux niveaux d'effort exige un
  coût réellement mesuré.

- **Un outil qui disparaît est une information.** Un projet archivé passe en `retired`
  avec sa date, il n'est pas retiré du catalogue.

---

## 5. Références

- [Epoch AI — Capabilities & Benchmarking](https://epoch.ai/benchmarks) — source des
  mesures, sous CC BY 4.0.
- [Artificial Analysis Data API](https://artificialanalysis.ai/data-api/docs) — source
  de recoupement.
- Leaderboards officiels consultés en cas de doute : [Terminal-Bench](https://www.tbench.ai/?version=4.1),
  [Aider Polyglot](https://aider.chat/docs/leaderboards/),
  [ARC Prize](https://arcprize.org/leaderboard).
- Méthodologie interne : [protocol/04_sources_et_collecte.md](../protocol/04_sources_et_collecte.md),
  [protocol/05_methodologie_benchmarks.md](../protocol/05_methodologie_benchmarks.md),
  [protocol/06_protocole_operatoire.md](../protocol/06_protocole_operatoire.md).
