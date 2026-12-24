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
- Serveurs locaux (`tools.yaml`) : vLLM et llama.cpp manquent.
- `protocol/06_protocole_operatoire.md` et `.claude/skills/audit-referentiel/SKILL.md` disent
  presque la même chose : n'en garder qu'un.
