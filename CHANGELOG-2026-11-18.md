# Changelog — édition 2026-11

Comparaison avec l'instantané `2026-11-12.json`.

## Modèles entrants

- `claude-fable-5-2-fallback` (anthropic)
- `claude-fable-5-fallback` (anthropic)
- `claude-opus-5-5-fallback` (anthropic)
- `gemini-4-neon` (google)
- `gpt-6.2-astra` (openai)
- `gpt-6.2-sol` (openai)

## Modèles sortants

- `gpt-5.1-2025-11-13`
- `gpt-5.1-2025-11-13_none`

## État de l'art par benchmark

- `GDP.pdf` : 35.0% `gpt-6.1-sol_max` → **56.4%** `gemini-4-carbon_high`
- `GPQA diamond` : 96.5% `gemini-4-carbon_high` → **96.8%** `gpt-6.2-astra_max`
- `WeirdML v3` : 42.2% `gpt-6-astra_xhigh` → **43.1%** `claude-fable-5-2_xhigh` (harnais : Claude Code)

## Volumétrie

| | précédent | courant |
| :-- | --: | --: |
| Modèles | 172 | 176 |
| Harnais | 98 | 98 |
| Mesures | 1079 | 1072 |

## Notes de la passe du 18/11/2026

- **Gemini 4 Neon** (sorti le 18/11) : 3,00 / 0,15 / 15,00 $, contexte 1 048 576 tokens, pas encore
  mesuré par un tiers. Scores annoncés par Google sur deepmind.google/models/gemini (non repris sur le site).
- **GPT-6.2 Astra** (8,00 / 0,40 / 40,00 $) et **GPT-6.2 Sol** (2,00 / 0,10 / 10,00 $), sortis le 17/11 :
  déjà mesurés par Epoch et Terminal-Bench 4.1 ; contexte 1 050 000 tokens.
- Variantes Claude « with fallback » d'Epoch : configurations de mesure, classées sans tarif propre.
- Terminal-Bench 4.1 : Inkling Small 2, MiniMax M3 et Hy4 Preview rattachés à leur identifiant Epoch ;
  restent sans correspondance sûre : Copilot Fusion, Hy4, Ember-1, Gemini 3.1 Pro, Nemotron 3.5 Super VL.

---

Données de benchmark : Epoch AI — *Capabilities & Benchmarking* (CC-BY 4.0).
