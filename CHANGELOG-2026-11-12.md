# Changelog — édition 2026-11

Comparaison avec l'instantané `2026-11-06.json`.

## Modèles entrants

- `MiniMax-M3.1-Flash` (minimax)
- `claude-fable-5-2` (anthropic)
- `deepseek-v4.1-flash-1017_none` (deepseek)
- `gemini-4-carbon` (google)
- `gemini-4-hydrogen` (google)
- `gpt-6.1-terra_none` (openai)
- `kimi-k3.1-pro` (moonshot)
- `kimi-k3.1-pro-highspeed` (moonshot)
- `kimi-k3.1-pro-together` (moonshot)
- `mistral-large-4-0-oss` (mistral)
- `muse-ember-1.0` (meta)

## Modèles sortants

- `kimi-k2-thinking-turbo`

## Mouvements tarifaires et de statut

- `mistral-large-4` entrée : $1.36 → $0.7 ↓
- `mistral-large-4` sortie : $4.18 → $2.1 ↓
- `mistral-large-4-0` entrée : $1.36 → $0.7 ↓
- `mistral-large-4-0` sortie : $4.18 → $2.1 ↓

## État de l'art par benchmark

- `APEX-Agents` : 82.4% `gemini-4-argon_unknown` → **84.2%** `gemini-4-carbon_unknown`
- `CursorBench` : 57.8% `claude-opus-5-5_max` → **60.4%** `gemini-4-carbon_high` (harnais : Cursor)
- `FrontierSWE` : 65.5% `gpt-6-astra_max` → **69.9%** `claude-fable-5-2_max` (harnais : proximus)
- `GPQA diamond` : 96.4% `gemini-4-argon_high` → **96.5%** `gemini-4-carbon_high`
- `MirrorCode` : 77.4% `claude-opus-5-5_max` → **97.8%** `claude-sonnet-5-5_max`
- `Remote Labor Index` : 21.2% `claude-opus-5-5_unknown` → **41.3%** `claude-fable-5-2_unknown`
- `SciCode` : 66.9% `claude-opus-5-5_max` → **67.7%** `claude-fable-5-2_max`
- `Terminal-Bench 4.1` : nouveau suivi — 65.8% par `claude-opus-5-5_max`

## Volumétrie

| | précédent | courant |
| :-- | --: | --: |
| Modèles | 162 | 172 |
| Harnais | 98 | 98 |
| Mesures | 972 | 1079 |

## Notes de la passe du 12/11/2026

- **Terminal-Bench 4.0 → 4.1.** tbench.ai ne publie plus que la 4.1 (09/11/2026) : mêmes tâches,
  vérificateurs durcis contre la triche ; les soumissions 4.0 ont été recorrigées (toutes dans leur
  IC à 95 %). Le suivi passe à la 4.1.
- **Nouveaux tarifs** : Claude Fable 5.2 8,00 / 0,20 / 40,00 (fiche du modèle) ; Gemini 4 Carbon
  2,00 / 0,10 / 10,00 jusqu'au 30/11 puis 4,00 / 0,20 / 20,00 ; Gemini 4 Hydrogen 1,50 / 0,075 / 7,50
  (disponible le 12/11, pas encore mesuré) ; Muse Ember 1.0 0,10 / 0,004 / 0,50 (≤ 200k) ;
  Kimi K3.1 Pro 2,00 / 0,20 / 10,00 et Highspeed 4,00 / 0,20 / 20,00 ; MiniMax-M3.1-Flash
  0,15 / 0,015 / 0,60.
- **Mistral Large 4** en disponibilité générale le 05/11 : tarif divisé par deux.
- **GPT-6.1 Terra** : fenêtre de 1 050 000 tokens relevée.
- **Re-vérifiés inchangés** : 72 tarifs sur 88, sur les onze laboratoires.
- **Absents de la grille au 12/11** (absence consignée, pas un retrait) : `qwen3-max`,
  `qwen3.6-max-preview`, `MiniMax-M2.7`.
- `mistral-large-4-0-oss` : identifiant mesuré absent de la grille et des fiches Mistral (404) ;
  classé sans tarif éditeur, à re-contrôler. `kimi-k3.1-pro-together` : mesure via Together AI.
- La grille Google a déménagé : ai.google.dev → aistudio.google.com/docs/pricing (301).

---

Données de benchmark : Epoch AI — *Capabilities & Benchmarking* (CC-BY 4.0).
