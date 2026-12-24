# Note de reprise

État au 24/12/2026. La liste à jour sort de `uv run python pipeline/worklist.py` ; ne sont
notés ici que les points qu'il ne voit pas.

## À trancher

- **Comparer les harnais** : aucun benchmark suivi ne mesure un même modèle sous deux outils.
  Il faut une source qui le fasse, ou retirer la vue « Effet du harnais ».
- **GPQA diamond, MirrorCode, ARC-AGI-2** sont saturés : les remplacer ou les garder.
- **Conformité** : presque vide. La relever pour quelques harnais ou retirer les champs.

## À faire

- Lignes Terminal-Bench écartées faute d'identifiant Epoch : compléter `ALIASES` dans
  `tbench_ingest.py` seulement quand l'identité est certaine.
- Dépôts archivés et sites redirigés : rien ne les signale. Trouvés à la main le 24/12 (Tabby,
  Reasonix, Superset devenu Paradev) ; à ajouter à `worklist.py`.
- Fiches des modèles de décision et des petits modèles, classements OCR : non relus le 24/12 (seules les
  licences déclarées sur Hugging Face ont été comparées : aucune divergence). Quatre dépôts ont
  changé de nom et redirigent : `fastino/GLiDE`, `autotrust/JEV-9B`, `SeerRay-Lab/Xiaomi-OCR-0`,
  `llamaindex/OCRia-nano-1`.
- Tarifs encore datés d'avant le 24/12 : la colonne de date du Guide les montre.
- Artificial Analysis Decision Index v2.1 : Drex, Koa Decisions, SubQ Snap, Bison, Solon,
  Nemotron 3.5 Decision, Mercury Decide et Celeris y figurent sans fiche dans `catalog/dm.yaml`.
  JevBench est passé à une révision 1.8 : relire le texte qui l'explique.
- OmniDocBench : Uzhi-OCR Luma 3.1 (97,52) et Lingee-OCR (97,49) sont en tête depuis le 17/12 ;
  Ki-OCR et Sangfor-OCR suivent PaddleOCR-VL-1.8. Aucun des quatre n'est au catalogue OCR, donc
  le classement affiché n'est plus complet : ouvrir leurs fiches ou les écarter avec un motif.
- Serveurs locaux (`tools.yaml`) : vLLM et llama.cpp manquent.
- `protocol/06_protocole_operatoire.md` et `.claude/skills/audit-referentiel/SKILL.md` disent
  presque la même chose : n'en garder qu'un.
