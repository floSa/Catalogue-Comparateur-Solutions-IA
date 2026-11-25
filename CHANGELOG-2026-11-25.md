# Changelog — édition 2026-11

Comparaison avec l'instantané `2026-11-18.json`.

## Modèles entrants

- `qwen4-max` (alibaba)

## Modèles sortants

- `claude-opus-4-5-20251101`
- `claude-opus-4-5-20251101_16K`
- `claude-opus-4-5-20251101_32K`
- `claude-opus-4-5-20251101_64K`
- `claude-opus-4-5-20251101_8K`
- `gemini-3-pro-preview`

## État de l'art par benchmark

- `ARC-AGI-2` : 95.0% `gpt-6-astra_max` → **95.8%** `gpt-6.2-astra_xhigh`
- `CursorBench` : 60.4% `gemini-4-carbon_high` → **65.4%** `gemini-4-neon_xhigh` (harnais : Cursor)

## Volumétrie

| | précédent | courant |
| :-- | --: | --: |
| Modèles | 176 | 171 |
| Harnais | 98 | 98 |
| Mesures | 1072 | 1051 |

## Notes de la passe du 25/11/2026

- **Gemini 4 Neon** désormais mesuré par des tiers (Epoch, Terminal-Bench 4.1) : il prend la tête de
  CursorBench (65,4 % avec Cursor).
- **Qwen4-Max** (Alibaba, sorti le 25/11) : 1,50 / 4,50 $ sur un palier unique jusqu'à 1M tokens,
  contexte 1 000 000 ; mesuré sur GPQA diamond (94 %).
- **GLM-5.4** (Z.ai) : annoncé, disponible seulement dans le GLM Coding Plan ; l'API attend une
  évaluation de sécurité, donc pas de tarif ni de mesure.
- Terminal-Bench 4.1 : Gemini 3.1 Pro rattaché à `gemini-3.1-pro-preview` (seule version chez Epoch,
  même date de sortie). Restent sans identifiant Epoch : Copilot Fusion (1er, 71,2 %), Hy4, Hy4 Flash,
  Ember-1 (Fireworks), Nemotron 3.5 Super VL.
- Fenêtre glissante de 12 mois : Claude Opus 4.5 et Gemini 3 Pro (preview) sortent du catalogue.
- **OCR** : ajout d'OCRia-1 et OCRia-nano-1 (LlamaIndex), MiniCPM-OCR Jev (vérificateur, OpenBMB),
  Surya OCR 2.5 et Indra OCR 1.2.0 (Datalab). MiniCPM-OCR 1.0 et OvisOCR3 entrent dans les classements
  officiels OmniDocBench, Real5 et MDPBench, qui remplacent leurs chiffres éditeur.
- **SLM** : ajout d'Aion 1.0 Instruct 2.3B (Microsoft) et d'Inkling 2 Mini (Thinking Machines Lab) ;
  WePocketModel 1.0 (Tencent) écarté, dérivé de Qwen3.5.
- **Décision** : Jev Decision Index du 21/11 et JevBench v1.8.21.

---

Données de benchmark : Epoch AI — *Capabilities & Benchmarking* (CC-BY 4.0).
