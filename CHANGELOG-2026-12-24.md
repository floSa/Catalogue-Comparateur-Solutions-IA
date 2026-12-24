# Changelog — édition 2026-12

Comparaison avec l'instantané `2026-12-07.json`.

## Modèles entrants

- `Muse-Glimmer-1.5-30B` (meta)
- `Muse-Glimmer-1.5-30B-GGUF` (meta)
- `Qwen4-35B-A3B` (alibaba)
- `claude-opus-5-6` (anthropic)
- `claude-sonnet-5-6` (anthropic)
- `gemini-helium` (google)
- `gemma-4-31B-it-qat-w4a16-ct` (google)
- `gemma-4-31B-it-self-hosted` (google)
- `gpt-6.3-astra` (openai)
- `gpt-ada` (openai)
- `kimi-k3-together` (moonshot)
- `mistral-5-flash` (mistral)
- `mistral-5-nano` (mistral)
- `muse-ember-1.1` (meta)

## Modèles sortants

- `claude-opus-4-6_120K`
- `codestral-2508`
- `devstral-small-2512`
- `gemini-3-flash-preview`
- `gpt-5-pro`
- `gpt-5.2-2025-12-11`
- `gpt-5.2-2025-12-11_none`
- `gpt-5.2-pro-2025-12-11`
- `qwen3-max`

## Mouvements tarifaires et de statut

- `MiniMax-M2.7` entrée : $0.3 → — •
- `MiniMax-M2.7` sortie : $1.2 → — •
- `gemini-4-argon` entrée : $2 → — •
- `gemini-4-argon` sortie : $10 → — •
- `gemini-4-carbon` entrée : $2 → $4 ↑
- `gemini-4-carbon` sortie : $10 → $20 ↑
- `gpt-5.6-sol` entrée : $4 → $5 ↑
- `gpt-5.6-sol` sortie : $20 → $30 ↑
- `gpt-5.6-sol_none` entrée : $4 → $5 ↑
- `gpt-5.6-sol_none` sortie : $20 → $30 ↑
- `gpt-5.6-sol_promax` entrée : $4 → $5 ↑
- `gpt-5.6-sol_promax` sortie : $20 → $30 ↑
- `grok-build-0.1` entrée : $1 → — •
- `grok-build-0.1` sortie : $2 → — •
- `qwen3.6-max-preview` entrée : $1.3 → — •
- `qwen3.6-max-preview` sortie : $7.8 → — •

## Harnais

- entrant : `magpie`
- `deepseek-reasonix` : active → retired
- `tabby` : maintenance → retired

## Forfaits

Relevés le 24/12/2026 sur les pages des éditeurs.

- TRAE : nouvelle grille. Lite supprimé ; Pro 10 $ → 20 $, Pro+ 30 $ → 60 $, Ultra 100 $ → 200 $.
- Claude : nouveau palier Ultra à 200 $ ; Max (100 $) couvre désormais 5× Pro, plus 20×.
- Mistral : nouveau palier Max à 74,99 $ ; les crédits API mensuels ne sont plus annoncés.

## État de l'art par benchmark

- `CursorBench` : 65.4% `gemini-4-neon_xhigh` → **67.7%** `gpt-6.3-astra_max` (harnais : Cursor)
- `MirrorCode` : 97.8% `claude-sonnet-5-5_max` → **98.9%** `claude-fable-5-2_max`
- `Terminal-Bench 4.1` : 65.8% `claude-opus-5-5_max` → **70.3%** `claude-opus-5-6_max` (harnais : Claude Code)

## Volumétrie

| | précédent | courant |
| :-- | --: | --: |
| Modèles | 171 | 176 |
| Harnais | 99 | 100 |
| Mesures | 1058 | 1014 |

---

Données de benchmark : Epoch AI — *Capabilities & Benchmarking* (CC-BY 4.0).
