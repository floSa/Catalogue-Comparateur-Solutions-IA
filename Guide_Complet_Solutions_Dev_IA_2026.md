# Tandem — guide de référence

**Édition Décembre 2026** · benchmarks relevés le 2026-12-24, document généré depuis `catalog/` · prochaine révision prévue le 2027-03-15

> [!NOTE]
> Ce document est **généré**. Toute correction se fait dans `catalog/`, puis `python3 pipeline/build_guide.py`.
> Une modification faite ici sera écrasée à la prochaine génération.

## État de vérification

| Couche | Couverture |
| :-- | :-- |
| Mesures de benchmark | 1 014 sur 13 benchmarks |
| Modèles au catalogue | 179 |
| Tarifs API relevés sur page officielle | 134 / 179 |
| Forfaits d'abonnement relevés | 50 |
| Harnais re-vérifiés | 100 / 100 |
| Taux de change USD→EUR | 0.9342 — vérifié |

---

## 1. Architecture conceptuelle : la taxonomie en quatre couches

Évaluer une solution de développement assisté par IA suppose de découpler quatre
choses que le marketing mélange volontiers : l'interface, le transport, le modèle
et la facturation. Un même modèle donne des résultats différents selon le harnais
qui l'exécute, et un même harnais change de prix du tout au tout selon le régime
de facturation choisi.

```
┌────────────────────────────────────────────────────────────────────────┐
│ COUCHE 1 — LE HARNAIS D'EXÉCUTION                                      │
│ IDE dérivés · extensions VS Code · applications desktop · agents CLI   │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │  REST · API OpenAI · MCP · ACP
┌───────────────────────────────────▼────────────────────────────────────┐
│ COUCHE 2 — LA PASSERELLE                                               │
│ agrégateurs cloud · serveurs locaux compatibles OpenAI · accès direct  │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ COUCHE 3 — LE FOURNISSEUR DE MODÈLE                                    │
│ laboratoires propriétaires · laboratoires à poids ouverts              │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ COUCHE 4 — LE MODÈLE ÉCONOMIQUE                                        │
│ forfait SaaS · facturation au token (BYOK) · auto-hébergement          │
└────────────────────────────────────────────────────────────────────────┘
```

La couche 1 n'est pas neutre. Un même modèle n'obtient pas le même score selon le
harnais qui l'exécute, et l'écart qu'ils produisent dépasse souvent l'écart entre
deux modèles concurrents. C'est la
raison d'être de ce document : un score ne se lit jamais sans son harnais.

---

## 2. Facturation depuis la France

Deux régimes coexistent, et ils ne produisent pas le même débit pour le même
prix affiché.

**Plateformes facturant en dollars via Stripe.** Un particulier français se voit
appliquer la TVA de 20 % au paiement : un forfait affiché à 20 $ donne lieu à un
débit de 24 $. Un professionnel qui renseigne son numéro de TVA
intracommunautaire bascule en autoliquidation : la facture est émise à 0 % de TVA
et le montant débité est strictement le montant hors taxes.

**Plateformes affichant un prix en euros TTC.** Le prix européen intègre déjà la
TVA. Le professionnel ne bénéficie alors d'aucune autoliquidation sur ce canal.

Les colonnes « € HT » et « € TTC » des tableaux qui suivent sont **calculées**,
jamais saisies : elles dérivent d'un taux de change unique et d'un taux de TVA
uniques, déclarés dans `catalog/_meta.yaml`. Quand le taux bouge, tout le
document suit.

Un point de vigilance qui coûte cher en pratique : **ne pas confondre un
abonnement de chat grand public avec une consommation d'API**. Les deux
s'expriment en dollars par mois mais ne financent pas la même chose, et seul le
second passe à l'échelle d'une équipe.

---

## 3. Couche 1 — Les harnais d'exécution

L'interface développeur : le logiciel avec lequel on travaille, et qui exécute le modèle. Son effet sur la performance mesurée est loin d'être négligeable — sur Terminal-Bench, l'écart entre deux harnais dépasse souvent l'écart entre deux modèles.

### 3.1 Applications desktop

| Outil | Éditeur | Capacités | Forfaits |
| :-- | :-- | :-- | :-- |
| [ChatGPT Desktop](https://learn.chatgpt.com/docs/app) | OpenAI | MCP, gratuit | — |
| [Claude Desktop](https://claude.com/download) | Anthropic, PBC | BYOK, MCP, gratuit | Free, Pro, Max, Ultra |
| [Cline](https://cline.bot) | Cline Bot Inc. | BYOK, modèles locaux, MCP, gratuit | — |
| [Conductor](https://www.conductor.build) | Melty Labs | BYOK, MCP, gratuit | — |
| [DeepSeek Harness](https://deepseek.com/harness) | DeepSeek | BYOK, modèles locaux, MCP, gratuit | — |
| [Droid (Factory)](https://factory.com) | Factory | BYOK, modèles locaux, MCP | Pro, Plus, Max, Teams |
| [Dyad](https://dyad.sh) | Dyad | BYOK, modèles locaux, MCP, gratuit | — |
| [Emdash](https://emdash.com) | General Action | gratuit | — |
| [Freebuff](https://freebuff.com) | CodebuffAI | MCP, gratuit | — |
| [GitHub Copilot (application)](https://github.com/features/copilot) | GitHub / Microsoft | BYOK, modèles locaux, MCP, gratuit | — |
| [Google Antigravity](https://antigravity.google/) | Google | BYOK, MCP, gratuit | Individuel |
| [Goose](https://goose-docs.ai/) | Agentic AI Foundation (Linux Foundation) | BYOK, modèles locaux, MCP, gratuit | — |
| [Hermes Desktop](https://hermes-agent.nousresearch.com) | Nous Research | BYOK, modèles locaux, MCP, gratuit | — |
| [Jan](https://jan.ai) | Menlo Research | BYOK, modèles locaux, MCP, gratuit | — |
| [Kimi Code](https://www.kimi.com/code) | Moonshot AI | BYOK, MCP, gratuit | — |
| [Kimi Work](https://www.kimi.com/products/kimi-work) | Moonshot AI | MCP | — |
| [Kiro Crew](https://kiro.dev/crew/) | Amazon Web Services | MCP, gratuit | — |
| [LM Studio Bionic](https://lmstudio.ai) | Element Labs, Inc. | modèles locaux, gratuit | — |
| [OpenHands](https://www.openhands.dev) | OpenHands | BYOK, modèles locaux, MCP, gratuit | — |
| [Qoder](https://qoder.com) | Bright Zenith Pte Ltd | BYOK, MCP, gratuit | — |
| [Qwen Studio](https://chat.qwen.ai) | Alibaba | gratuit | — |
| [Reasonix](https://reasonix.io) | Reasonix (communauté) | BYOK, modèles locaux, MCP, gratuit | — |
| [Superset](https://superset.sh) | Superset | BYOK, gratuit | — |
| [Vibe Desktop](https://docs.mistral.ai/vibe/code/desktop) | Mistral AI | — | Free, Pro, Max, Team, Enterprise |
| [Warp](https://www.warp.dev) | Warp | BYOK, modèles locaux, MCP, gratuit | — |
| [ZCode](https://zcode.z.ai/en) | Z.ai (Zhipu AI) | BYOK, MCP, gratuit | Lite, Pro, Max |
| [Zenflow (Zencoder)](https://zencoder.ai) | Zencoder | BYOK, MCP | Pro, Pro Plus, Pro Max |
| [stagewise](https://stagewise.io) | stagewise | BYOK, modèles locaux, gratuit | — |

### 3.2 Extensions VS Code

| Outil | Éditeur | Capacités | Forfaits |
| :-- | :-- | :-- | :-- |
| [CodeGPT](https://www.codegpt.co) | CodeGPT LLC | BYOK, modèles locaux, MCP, gratuit | — |
| [Codex (extension IDE)](https://learn.chatgpt.com/docs/codex/ide) | OpenAI | BYOK, modèles locaux, MCP, gratuit | — |
| [Continue](https://continue.dev) *(retired)* | Continue Dev, Inc. | BYOK, modèles locaux, gratuit | — |
| [GitHub Copilot (extensions IDE)](https://github.com/features/copilot) | GitHub / Microsoft | BYOK, modèles locaux, MCP, gratuit | Free, Pro, Pro+, Max |
| [JetBrains AI Assistant](https://www.jetbrains.com/help/ai-assistant/) | JetBrains | BYOK, modèles locaux, MCP, gratuit | — |
| [Kilo Code](https://kilo.ai) | Kilo-Org | BYOK, modèles locaux, MCP, gratuit | — |
| Roo Code *(retired)* | RooCodeInc (open-source) | BYOK, modèles locaux, MCP, gratuit | — |
| [Tabby](https://www.tabbyml.com) *(maintenance)* | TabbyML | BYOK, modèles locaux, gratuit | — |
| [Tabnine](https://docs.tabnine.com) | Tricentis | BYOK, MCP | — |
| [Tongyi Lingma](https://lingma.aliyun.com) | Alibaba Cloud | BYOK, MCP, gratuit | — |

### 3.3 IDE dérivés

| Outil | Éditeur | Capacités | Forfaits |
| :-- | :-- | :-- | :-- |
| [CodeBuddy](https://www.codebuddy.ai) | Tencent Cloud | BYOK, modèles locaux, MCP, gratuit | — |
| [Cursor (devenu Grok Build desktop)](https://grok.com/news/cursor-is-now-grok-build) | Anysphere, Inc. | BYOK, MCP, gratuit | Plus, Premium, Super, Ultra, Hobby (hérité), Pro (hérité), Pro+ (hérité), Ultra (hérité), Teams Standard (hérité) |
| [Devin Desktop (ex-Windsurf)](https://devin.ai/desktop) | Cognition AI | BYOK, MCP, gratuit | — |
| [IBM Bob](https://www.ibm.com/products/ai-coding-agent) | IBM | MCP | Pro, Pro+, Ultra |
| [Kiro](https://kiro.dev) | Amazon Web Services | MCP, gratuit | — |
| [TraeCode (Trae)](https://trae.ai) | ByteDance | BYOK, MCP, gratuit | Free, Pro, Pro+, Ultra |
| [Void IDE](https://voideditor.com) *(retired)* | Communauté open-source | BYOK, modèles locaux | — |
| [Zed](https://zed.dev) | Zed Industries, Inc. | BYOK, modèles locaux, MCP, gratuit | Personal, Pro, Business |

### 3.4 Agents CLI

| Outil | Éditeur | Capacités | Forfaits |
| :-- | :-- | :-- | :-- |
| [Aider](https://aider.chat) *(maintenance)* | Aider-AI (open-source) | BYOK, modèles locaux, gratuit | — |
| [Amp](https://ampcode.com) | Amp Frontier Corporation | BYOK, MCP, gratuit | — |
| [Antigravity CLI](https://antigravity.google/) | Google | MCP, gratuit | Individuel |
| [Claude Code](https://code.claude.com/docs) | Anthropic, PBC | BYOK, MCP, gratuit | Pro, Max, Ultra |
| [Claurst](https://claurst.kuber.studio) | Claurst (open-source) | BYOK, modèles locaux, MCP, gratuit | — |
| [Codewhale](https://codewhale.net) | Codewhale | BYOK, modèles locaux, MCP, gratuit | — |
| [Codex CLI](https://learn.chatgpt.com/docs/codex/cli) | OpenAI | BYOK, modèles locaux, MCP, gratuit | — |
| [Command Code](https://commandcode.ai) | Command Code | BYOK, modèles locaux, MCP | — |
| [Crush](https://charm.land/) | Charm | BYOK, modèles locaux, MCP, gratuit | — |
| [Cursor CLI (devenue Grok Build, terminal)](https://grok.com/news/cursor-is-now-grok-build) | Anysphere, Inc. | MCP | Plus, Premium, Super, Ultra |
| DeepCode | HKUDS (Université de Hong Kong) | BYOK, modèles locaux, MCP, gratuit | — |
| [Forge](https://forgecode.dev) | Tailcall | BYOK, modèles locaux, MCP, gratuit | — |
| [Gemini CLI](https://geminicli.com) | Google | MCP | — |
| [GitHub Copilot CLI](https://github.com/features/copilot/cli) | GitHub / Microsoft | BYOK, modèles locaux, MCP, gratuit | — |
| [GitLab Duo CLI](https://about.gitlab.com/blog/gitlab-duo-cli-generally-available/) | GitLab | MCP | — |
| [Grok Build](https://x.ai/build) | SpaceXAI (xAI) | BYOK, modèles locaux, MCP, gratuit | Plus, Premium, Super, Ultra |
| [Hermes Agent](https://hermes-agent.nousresearch.com) | Nous Research | BYOK, modèles locaux, MCP, gratuit | — |
| [Junie CLI](https://junie.jetbrains.com) | JetBrains | BYOK, modèles locaux, MCP, gratuit | — |
| [Kiro CLI](https://kiro.dev/cli/) | Amazon Web Services | MCP, gratuit | — |
| [MiMo Code](https://mimo.xiaomi.com/mimocode) | Xiaomi | BYOK, MCP, gratuit | — |
| MiniMax Code | MiniMax | BYOK, modèles locaux, MCP, gratuit | — |
| [Mistral Vibe Code](https://mistral.ai/products/vibe) | Mistral AI | BYOK, modèles locaux, MCP, gratuit | Free, Pro, Max, Team, Enterprise |
| [Muse Code](https://dev.meta.ai/products/muse-code) | Meta | MCP | Everyday Usage, High Usage, Power Usage, Maximum Usage |
| [Oh My Pi (omp)](https://omp.sh) | Stencil Labs | BYOK, modèles locaux, MCP, gratuit | — |
| [Open Interpreter](https://openinterpreter.com) | Open Interpreter | BYOK, modèles locaux, MCP, gratuit | — |
| [OpenCode](https://opencode.ai) | Anomaly | BYOK, modèles locaux, MCP, gratuit | — |
| [Pi](https://pi.dev) | Earendil Inc. | BYOK, modèles locaux, MCP, gratuit | — |
| [Qwen Code](https://qwenlm.github.io/qwen-code-docs/en/users/overview) | Alibaba | BYOK, modèles locaux, MCP, gratuit | — |
| [gptme](https://gptme.org) | gptme (open-source) | BYOK, modèles locaux, MCP, gratuit | — |
| [jcode](https://jcode.sh) | jcode (open-source) | BYOK, modèles locaux, MCP, gratuit | — |
| [mini-SWE-agent](https://mini-swe-agent.com/latest/) | SWE-agent (Princeton, Stanford) | BYOK, modèles locaux, gratuit | — |

---

## 4. Couche 2 — Les passerelles

Une passerelle n'écrit pas de code : elle donne accès aux modèles. Elle se place entre le harnais et le fournisseur, soit en agrégeant plusieurs laboratoires derrière une clé unique, soit en servant des modèles depuis la machine locale. La confondre avec un harnais rend les deux illisibles.

### 4.1 Agrégateurs cloud

| Outil | Éditeur | Capacités | Forfaits |
| :-- | :-- | :-- | :-- |
| [Bifrost](https://www.getmaxim.ai/bifrost) | Maxim AI | BYOK, modèles locaux, MCP, gratuit | — |
| Claude Code Router | musistudio (open-source) | BYOK, modèles locaux, MCP, gratuit | — |
| [Cloudflare AI Gateway](https://developers.cloudflare.com/ai-gateway/) | Cloudflare | BYOK, gratuit | — |
| [Eden AI](https://www.edenai.co) | Eden AI | BYOK | — |
| [Hugging Face Inference Providers](https://huggingface.co/docs/inference-providers) | Hugging Face | BYOK, MCP | PRO, Team, Enterprise |
| [Kilo Gateway](https://kilo.ai/gateway) | Kilo-Org | BYOK, gratuit | — |
| [LiteLLM (proxy)](https://docs.litellm.ai/docs/) | BerriAI | BYOK, modèles locaux, MCP, gratuit | — |
| [Magpie](https://usemagpie.ai) | yetone (open-source) | BYOK, modèles locaux, gratuit | — |
| [OpenCode Zen](https://opencode.ai/zen) | Anomaly | — | — |
| [OpenRouter](https://openrouter.ai) | OpenRouter, Inc. | BYOK, MCP, gratuit | — |
| [Vercel AI Gateway](https://vercel.com/docs/ai-gateway) | Vercel | BYOK, gratuit | — |

### 4.2 Serveurs locaux

| Outil | Éditeur | Capacités | Forfaits |
| :-- | :-- | :-- | :-- |
| [Docker Model Runner](https://docs.docker.com/ai/model-runner/) | Docker | modèles locaux, gratuit | — |
| [LM Studio (serveur local)](https://lmstudio.ai) | Element Labs, Inc. | modèles locaux, MCP, gratuit | — |
| [Lemonade](https://lemonade-server.ai) | Lemonade (optimisé par AMD) | BYOK, modèles locaux, gratuit | — |
| [LocalAI](https://localai.io) | LocalAI (open-source) | modèles locaux, MCP, gratuit | — |
| MLX-LM (serveur) | ml-explore (Apple) | modèles locaux, gratuit | — |
| [Ollama](https://ollama.com) | Ollama | modèles locaux, gratuit | — |
| [SGLang](https://sglang.io) | SGLang Project | modèles locaux, MCP, gratuit | — |
| [exo](https://exolabs.net) | exo labs | modèles locaux, gratuit | — |
| [llama.cpp (llama-server)](https://github.com/ggml-org/llama.cpp) | ggml-org | modèles locaux, MCP, gratuit | — |
| [llamafile](https://docs.mozilla.ai/llamafile) | Mozilla.ai | modèles locaux, MCP, gratuit | — |
| [oMLX](https://omlx.ai) | oMLX (open-source) | modèles locaux, MCP, gratuit | — |
| [vLLM](https://vllm.ai) | vLLM Project | modèles locaux, MCP, gratuit | — |

---

## 5. Forfaits d'abonnement

Montants calculés au taux de 0.9342 $/€ et à une TVA de 20%. La colonne **€ HT** est ce que débite un professionnel en autoliquidation ; la colonne **€ TTC** ce que débite un particulier.

| Éditeur | Produit | Forfait | Affiché | € HT (pro) | € TTC | Inclus | Source |
| :-- | :-- | :-- | --: | --: | --: | :-- | :-- |
| Anthropic | Claude | **Free** | gratuit | 0,00 € | 0,00 € | Chat web, iOS, Android et desktop. Claude Code non inclus. | [page](https://claude.com/pricing) |
| Anthropic | Claude | **Pro** | $20 | 18,68 € | 22,42 € | Usage étendu, accès Opus, projets étendus, Claude for Microsoft 365. Inclut Claude Code. | [page](https://claude.com/pricing) |
| Anthropic | Claude | **Max** | $100 | 93,42 € | 112,10 € | 5× l'usage de Pro, 100 $/mois de crédits API, accès prioritaire. | [page](https://claude.com/pricing) |
| Anthropic | Claude | **Ultra** | $200 | 186,84 € | 224,21 € | 10× l'usage hebdomadaire de Pro, sans limite sur 5 heures (compte vérifié), 200 $/mois de crédits API. | [page](https://claude.com/pricing) |
| Anysphere | Cursor | **Hobby (hérité)** | gratuit | 0,00 € | 0,00 € | Palier hérité de Cursor, conservé pour les clients existants. Gratuit. | [page](https://docs.grok.com/build/agents-window/account/pricing/legacy-cursor-plans) |
| Anysphere | Cursor | **Pro (hérité)** | $20 | 18,68 € | 22,42 € | Palier hérité de Cursor (ex-Individual), conservé pour les clients existants. Deux pools mensuels (modèles inclus, autres modèles) et usage à la demande. | [page](https://docs.grok.com/build/agents-window/account/pricing/legacy-cursor-plans) |
| Anysphere | Cursor | **Teams Standard (hérité)** | $40/u | 37,37 € | 44,84 € | Palier hérité de Cursor, par utilisateur, conservé pour les clients existants. Le palier Teams Premium coûte 120 $ par utilisateur. | [page](https://docs.grok.com/build/agents-window/account/pricing/legacy-cursor-plans) |
| Anysphere | Cursor | **Pro+ (hérité)** | $60 | 56,05 € | 67,26 € | Palier hérité de Cursor, conservé pour les clients existants. | [page](https://docs.grok.com/build/agents-window/account/pricing/legacy-cursor-plans) |
| Anysphere | Cursor | **Ultra (hérité)** | $200 | 186,84 € | 224,21 € | Palier hérité de Cursor, conservé pour les clients existants. | [page](https://docs.grok.com/build/agents-window/account/pricing/legacy-cursor-plans) |
| ByteDance | Trae | **Free** | gratuit | 0,00 € | 0,00 € | 5 000 autocomplétions/mois, 2 tâches cloud simultanées, mode Auto seul. | [page](https://trae.ai/pricing) |
| ByteDance | Trae | **Pro** | $20 | 18,68 € | 22,42 € | 20 $ d'usage, autocomplétion illimitée, 10 tâches cloud simultanées. | [page](https://trae.ai/pricing) |
| ByteDance | Trae | **Pro+** | $60 | 56,05 € | 67,26 € | 60 $ d'usage (3× Pro), 15 tâches cloud simultanées. | [page](https://trae.ai/pricing) |
| ByteDance | Trae | **Ultra** | $200 | 186,84 € | 224,21 € | 200 $ d'usage (10× Pro), accès anticipé aux modèles, 20 tâches cloud simultanées. | [page](https://trae.ai/pricing) |
| Factory | Droid | **Pro** | $20 | 18,68 € | 22,42 € | Agents Desktop, CLI et SDK, tous les modèles. Facturé par personne ; crédits en dollars non publiés. | [page](https://factory.com/pricing) |
| Factory | Droid | **Teams** | $40/u | 37,37 € | 44,84 € | Tout Pro pour l'équipe, facturation centralisée, jusqu'à 10 sièges. 60 $/mois par équipe en plus des 40 $ par personne. | [page](https://factory.com/pricing) |
| Factory | Droid | **Plus** | $100 | 93,42 € | 112,10 € | Tout Pro, environ 5 fois l'usage de Pro. Facturé par personne. | [page](https://factory.com/pricing) |
| Factory | Droid | **Max** | $200 | 186,84 € | 224,21 € | Tout Pro, environ 10 fois l'usage de Pro. Facturé par personne. | [page](https://factory.com/pricing) |
| GitHub | GitHub Copilot | **Free** | gratuit | 0,00 € | 0,00 € | 2 000 complétions/mois, 24+ modèles dont Haiku 4.5 et GPT-5 mini. | [page](https://github.com/features/copilot/plans) |
| GitHub | GitHub Copilot | **Pro** | $10 | 9,34 € | 11,21 € | Complétion et next-edit illimitées, 15 $ de crédits mensuels. | [page](https://github.com/features/copilot/plans) |
| GitHub | GitHub Copilot | **Pro+** | $39 | 36,43 € | 43,72 € | 70 $ de crédits mensuels, 4x+ l'usage de Pro. | [page](https://github.com/features/copilot/plans) |
| GitHub | GitHub Copilot | **Max** | $100 | 93,42 € | 112,10 € | 200 $ de crédits mensuels, 2,9x+ l'usage de Pro+. | [page](https://github.com/features/copilot/plans) |
| Google | Antigravity | **Individuel** | gratuit | 0,00 € | 0,00 € | Application de bureau et CLI sans abonnement. Offre organisation via Google Cloud, tarif non publié. | [page](https://antigravity.google/pricing) |
| Hugging Face | Hugging Face (Inference Providers) | **PRO** | $9 | 8,41 € | 10,09 € | 2 $ de crédits d'inférence par mois, utilisables aussi pour les Spaces et les Jobs ; usage au-delà facturé au tarif du fournisseur, sans marge de Hugging Face. | [page](https://huggingface.co/pricing) |
| Hugging Face | Hugging Face (Inference Providers) | **Team** | $20/u | 18,68 € | 22,42 € | 2 $ de crédits d'inférence par siège et par mois (doc Inference Providers), SSO, journaux d'audit, facturation à l'organisation. | [page](https://huggingface.co/pricing) |
| Hugging Face | Hugging Face (Inference Providers) | **Enterprise** | $500/u | 467,10 € | 560,52 € | Tout Team, SCIM, support dédié, engagements annuels, suivi d'usage par organisation. | [page](https://huggingface.co/pricing) |
| IBM | IBM Bob | **Pro** | $20 | 18,68 € | 22,42 € | 50 Bobcoins par mois, IDE et CLI (Bob-Shell). « À partir de » 20 $ par instance ; l'abonnement annuel éligible est annoncé à -20 % (offre jusqu'au 31/12/2026), prix non lisible. | [page](https://www.ibm.com/products/ai-coding-agent/pricing) |
| IBM | IBM Bob | **Pro+** | $60 | 56,05 € | 67,26 € | 180 Bobcoins par mois, mêmes fonctions que Pro. « À partir de » 60 $ par instance. | [page](https://www.ibm.com/products/ai-coding-agent/pricing) |
| IBM | IBM Bob | **Ultra** | $200 | 186,84 € | 224,21 € | 1 000 Bobcoins par mois, mêmes fonctions que Pro. « À partir de » 200 $ par instance. | [page](https://www.ibm.com/products/ai-coding-agent/pricing) |
| Meta | Muse Code | **Everyday Usage** | $5 | 4,67 € | 5,61 € | 10 à 50 requêtes par tranche de 5 heures, mode vocal, recherche web. | [page](https://dev.meta.ai/products/muse-code) |
| Meta | Muse Code | **High Usage** | $15 | 14,01 € | 16,82 € | 5x l'usage de l'offre de base. | [page](https://dev.meta.ai/products/muse-code) |
| Meta | Muse Code | **Power Usage** | $50 | 46,71 € | 56,05 € | 20x l'usage de l'offre de base, accès anticipé aux nouveautés, quotas de fichiers supérieurs. | [page](https://dev.meta.ai/products/muse-code) |
| Meta | Muse Code | **Maximum Usage** | $200 | 186,84 € | 224,21 € | 80x l'usage de l'offre de base, accès à Muse Wonder Full. | [page](https://dev.meta.ai/products/muse-code) |
| Mistral AI | Mistral Vibe | **Free** | gratuit | 0,00 € | 0,00 € | Messages, recherches et sessions de code limités. | [page](https://mistral.ai/pricing) |
| Mistral AI | Vibe | **Enterprise** | — | — | — | Tarif sur devis. Modèles et agents personnalisés, journaux d'audit, SSO SAML, marque blanche. | [page](https://mistral.ai/pricing) |
| Mistral AI | Mistral Vibe | **Pro** | $14.99 | 14,00 € | 16,80 € | Usage étendu de Vibe (web, CLI, IDE). Hors taxes. | [page](https://mistral.ai/pricing) |
| Mistral AI | Mistral Vibe | **Team** | $24.99/u | 23,35 € | 28,01 € | 30 Go de stockage par utilisateur, vérification de domaine. Hors taxes. | [page](https://mistral.ai/pricing) |
| Mistral AI | Mistral Vibe | **Max** | $74.99 | 70,06 € | 84,07 € | 5× l'usage de Pro, priorité aux heures de pointe. Hors taxes. | [page](https://mistral.ai/pricing) |
| SpaceXAI (xAI) | Grok Build (ex-Cursor) | **Plus** | $8 | 7,47 € | 8,97 € | Pool d'usage partagé entre Grok Build, Grok Chat et API. 80 $/an. Ni agents cloud, ni automatisations, ni Bugbot. | [page](https://grok.com/pricing) |
| SpaceXAI (xAI) | Grok Build (ex-Cursor) | **Premium** | $30 | 28,03 € | 33,63 € | Usage 4 fois celui de Plus ; agents cloud, automatisations, Bugbot, revue de code IA. 300 $/an. Modèles tiers facturés au tarif API sur crédit prépayé. | [page](https://grok.com/pricing) |
| SpaceXAI (xAI) | Grok Build (ex-Cursor) | **Super** | $100 | 93,42 € | 112,10 € | Usage 15 fois celui de Plus, accès prioritaire aux heures de pointe. 1 000 $/an. | [page](https://grok.com/pricing) |
| SpaceXAI (xAI) | Grok Build (ex-Cursor) | **Ultra** | $200 | 186,84 € | 224,21 € | Usage 50 fois celui de Plus, accès le plus précoce aux nouveautés. 2 000 $/an. | [page](https://grok.com/pricing) |
| Z.ai (Zhipu AI) | ZCode | **Lite** | $12.6 | 11,77 € | 14,13 € | 10 000 crédits hebdomadaires, derniers modèles phares. Prix remisé (18 $ barré). | [page](https://zcode.z.ai/en) |
| Z.ai (Zhipu AI) | ZCode | **Pro** | $56 | 52,32 € | 62,78 € | 6× l'usage de Lite. Prix remisé (80 $ barré). | [page](https://zcode.z.ai/en) |
| Z.ai (Zhipu AI) | ZCode | **Max** | $117.6 | 109,86 € | 131,83 € | 14× l'usage de Lite. Prix remisé (168 $ barré). | [page](https://zcode.z.ai/en) |
| Zed Industries | Zed | **Personal** | gratuit | 0,00 € | 0,00 € | 2 000 prédictions d'édition acceptées. BYOK et agents externes illimités. | [page](https://zed.dev/pricing) |
| Zed Industries | Zed | **Pro** | $10 | 9,34 € | 11,21 € | Prédictions illimitées, 5 $ de tokens inclus, facturation à l'usage au-delà. | [page](https://zed.dev/pricing) |
| Zed Industries | Zed | **Business** | $30/u | 28,03 € | 33,63 € | Politiques de modèles à l'échelle de l'organisation, gouvernance des données, RBAC. | [page](https://zed.dev/pricing) |
| Zencoder | Zenflow | **Pro** | $45/u | 42,04 € | 50,45 € | 30 000 crédits par mois et par siège, BYOK illimité, application de bureau et plugins d'IDE. 40 $/mois avec engagement annuel. Essai de 7 jours. Crédits comptés en unités, non en dollars. | [page](https://zencoder.ai/pricing) |
| Zencoder | Zenflow | **Pro Plus** | $95/u | 88,75 € | 106,50 € | Tout Pro, 80 000 crédits par mois et par siège, pool d'équipe, SSO et journaux d'audit. 85 $/mois avec engagement annuel. | [page](https://zencoder.ai/pricing) |
| Zencoder | Zenflow | **Pro Max** | $195/u | 182,17 € | 218,60 € | Tout Pro Plus, 180 000 crédits par mois et par siège, support prioritaire. 175 $/mois avec engagement annuel. | [page](https://zencoder.ai/pricing) |

---

## 6. Tarifs API au million de tokens

Une ligne par modèle, triée par coût d'entrée croissant. Seuls figurent les modèles dont le tarif a été relevé sur la page officielle du fournisseur : un modèle absent de ce tableau n'est pas un modèle sans tarif, c'est un tarif non encore vérifié.

| Fournisseur | Modèle | Rôle | Contexte | Entrée $ | Cache $ | Sortie $ | Entrée € HT | Sortie € HT | Relevé le |
| :-- | :-- | :-- | --: | --: | --: | --: | --: | --: | :-- |
| Z.ai (Zhipu AI) | **GLM-4.7-Flash** | Gratuit avec limites de débit | 200k | gratuit | gratuit | gratuit | 0,00 € | 0,00 € | 2026-11-12 |
| Alibaba | **Qwen3.7-Flash** | Flash économique | 1000k | $0.03 | — | $0.13 | 0,03 € | 0,12 € | 2026-11-12 |
| Alibaba | **Qwen3.7 Flash** | Flash économique | 1000k | $0.03 | — | $0.13 | 0,03 € | 0,12 € | 2026-11-12 |
| Alibaba | **Qwen4-35B-A3B** | Open source, MoE 3 Md actifs | 1048k | $0.06 | — | $0.36 | 0,06 € | 0,34 € | 2026-12-07 |
| Meta AI | **Muse Ember 1.1** | Petit modèle économique, étapes à fort volume | 1000k | $0.07 | $0.002 | $0.35 | 0,07 € | 0,33 € | 2026-12-19 |
| Alibaba | **Qwen3.5-Flash** | — | 1000k | $0.1 | — | $0.4 | 0,09 € | 0,37 € | 2026-11-12 |
| Anthropic | **Claude Haiku 5.5** | Rapide et économique (classification, extraction, routage) | 1000k | $0.1 | $0.01 | $0.5 | 0,09 € | 0,47 € | 2026-11-12 |
| Meta AI | **Muse Ember 1.0** | Modèle économique | 1000k | $0.1 | $0.004 | $0.5 | 0,09 € | 0,47 € | 2026-11-12 |
| Mistral AI | **Ministral 3 3B** | Embarqué et périphérie | — | $0.1 | — | $0.1 | 0,09 € | 0,09 € | 2026-11-12 |
| OpenAI | **GPT-6 Luna** | Ultra-économique | 1050k | $0.1 | $0.01 | $0.5 | 0,09 € | 0,47 € | 2026-11-12 |
| OpenAI | **GPT-6 Luna (none)** | Ultra-économique | 1050k | $0.1 | $0.01 | $0.5 | 0,09 € | 0,47 € | 2026-11-12 |
| Mistral AI | **Mistral 5 Nano** | Nano, poids ouverts en préversion (95 Md dont 7 Md actifs) | — | $0.105 | $0.0125 | $0.3 | 0,10 € | 0,28 € | 2026-12-19 |
| Alibaba | **Qwen3.8-Flash** | Flash économique | 1000k | $0.15 | — | $0.47 | 0,14 € | 0,44 € | 2026-11-12 |
| MiniMax | **MiniMax-M3.1-Flash** | Modèle rapide | 1000k | $0.15 | $0.015 | $0.6 | 0,14 € | 0,56 € | 2026-11-12 |
| Mistral AI | **Ministral 3 8B** | Embarqué et périphérie | — | $0.15 | — | $0.15 | 0,14 € | 0,14 € | 2026-11-12 |
| Mistral AI | **Mistral Small 4** | Généraliste économique, Apache 2.0 | 256k | $0.15 | — | $0.6 | 0,14 € | 0,56 € | 2026-11-12 |
| Z.ai (Zhipu AI) | **GLM-5.3-Flash** | Flash économique | 1000k | $0.15 | $0.03 | $0.5 | 0,14 € | 0,47 € | 2026-11-12 |
| Mistral AI | **Ministral 3 14B** | Embarqué et périphérie | — | $0.2 | — | $0.2 | 0,19 € | 0,19 € | 2026-11-12 |
| OpenAI | **GPT-5.4 nano** | — | — | $0.2 | $0.02 | $1.25 | 0,19 € | 1,17 € | 2026-11-12 |
| OpenAI | **GPT-5.4 nano (high)** | — | — | $0.2 | $0.02 | $1.25 | 0,19 € | 1,17 € | 2026-11-12 |
| OpenAI | **GPT-5.4 nano (no thinking)** | — | — | $0.2 | $0.02 | $1.25 | 0,19 € | 1,17 € | 2026-11-12 |
| OpenAI | **GPT-5.6 Luna** | Flash / économique | 1050k | $0.2 | $0.02 | $1.2 | 0,19 € | 1,12 € | 2026-11-12 |
| OpenAI | **GPT-5.6 Luna (none)** | Flash / économique | 1050k | $0.2 | $0.02 | $1.2 | 0,19 € | 1,12 € | 2026-11-12 |
| Mistral AI | **Mistral 5 Flash** | Flash, poids ouverts en préversion (422 Md dont 24 Md actifs) | — | $0.21 | $0.025 | $0.6 | 0,20 € | 0,56 € | 2026-12-19 |
| Alibaba | **Qwen3.6-Flash** | — | 1000k | $0.25 | — | $1.5 | 0,23 € | 1,40 € | 2026-11-12 |
| DeepSeek | **DeepSeek Flash** | Flash ultra-économique | 1000k | $0.3 | $0.006 | $1.2 | 0,28 € | 1,12 € | 2026-12-19 |
| DeepSeek | **DeepSeek V4.1 Flash (high)** | Flash ultra-économique | 1000k | $0.3 | $0.006 | $1.2 | 0,28 € | 1,12 € | 2026-12-19 |
| DeepSeek | **DeepSeek V4.1 Flash 1017 (high)** | Flash ultra-économique | 1000k | $0.3 | $0.006 | $1.2 | 0,28 € | 1,12 € | 2026-12-19 |
| DeepSeek | **DeepSeek V4.1 Flash 1017 (none)** | Flash ultra-économique | 1000k | $0.3 | $0.006 | $1.2 | 0,28 € | 1,12 € | 2026-12-19 |
| DeepSeek | **DeepSeek V4.1 Flash (none)** | Flash ultra-économique | 1000k | $0.3 | $0.006 | $1.2 | 0,28 € | 1,12 € | 2026-12-19 |
| Google DeepMind | **Gemini 3.5 Flash-Lite** | Ultra-économique | 1000k | $0.3 | $0.03 | $2.5 | 0,28 € | 2,34 € | 2026-11-12 |
| MiniMax | **MiniMax-M2.7** | — | — | $0.3 | $0.06 | $1.2 | 0,28 € | 1,12 € | 2026-09-15 |
| MiniMax | **MiniMax-M3** | Flagship agentique | 1000k | $0.3 | $0.06 | $1.2 | 0,28 € | 1,12 € | 2026-11-12 |
| MiniMax | **MiniMax-M3_none** | Flagship agentique | 1000k | $0.3 | $0.06 | $1.2 | 0,28 € | 1,12 € | 2026-11-12 |
| Mistral AI | **Codestral** | Dédié développement logiciel | — | $0.3 | — | $0.9 | 0,28 € | 0,84 € | 2026-11-12 |
| Z.ai (Zhipu AI) | **GLM-5.3-FlashX** | — | 1000k | $0.37 | $0.075 | $1.25 | 0,35 € | 1,17 € | 2026-11-12 |
| Alibaba | **Qwen3.5-Plus** | — | 1000k | $0.4 | — | $2.4 | 0,37 € | 2,24 € | 2026-11-12 |
| Alibaba | **Qwen3.7-Plus** | Généraliste équilibré | 1000k | $0.4 | — | $1.6 | 0,37 € | 1,49 € | 2026-11-12 |
| Alibaba | **Qwen3.7 Plus** | Généraliste équilibré | 1000k | $0.4 | — | $1.6 | 0,37 € | 1,49 € | 2026-11-12 |
| Alibaba | **Qwen3.6-Plus** | — | 1000k | $0.5 | — | $3 | 0,47 € | 2,80 € | 2026-11-12 |
| Z.ai (Zhipu AI) | **GLM-4.7** | — | 200k | $0.6 | $0.11 | $2.2 | 0,56 € | 2,06 € | 2026-11-12 |
| Mistral AI | **Mistral Large 4** | Flagship multimodal, poids ouverts | 1000k | $0.7 | $0.07 | $2.1 | 0,65 € | 1,96 € | 2026-11-12 |
| Mistral AI | **Mistral Large 4 Preview (high)** | Flagship multimodal, poids ouverts | 1000k | $0.7 | $0.07 | $2.1 | 0,65 € | 1,96 € | 2026-11-12 |
| Google DeepMind | **Gemini 3.6 Flash** | — | — | $0.75 | $0.075 | $3.75 | 0,70 € | 3,50 € | 2026-11-12 |
| Google DeepMind | **Gemini 3.8 Flash** | Flash génération courante | 1000k | $0.75 | $0.075 | $3.75 | 0,70 € | 3,50 € | 2026-11-12 |
| OpenAI | **GPT-5.4 mini** | — | — | $0.75 | $0.075 | $4.5 | 0,70 € | 4,20 € | 2026-11-12 |
| OpenAI | **GPT-5.4 mini (high)** | — | — | $0.75 | $0.075 | $4.5 | 0,70 € | 4,20 € | 2026-11-12 |
| OpenAI | **GPT-5.4 mini (none)** | — | — | $0.75 | $0.075 | $4.5 | 0,70 € | 4,20 € | 2026-11-12 |
| MiniMax | **MiniMax-M4** | Flagship agentique | 1000k | $0.8 | $0.05 | $3.1 | 0,75 € | 2,90 € | 2026-12-07 |
| Moonshot | **Kimi K2.6** | — | 262k | $0.95 | $0.16 | $4 | 0,89 € | 3,74 € | 2026-11-12 |
| Moonshot | **Kimi K2.7 Code** | Dédié développement logiciel | 262k | $0.95 | $0.19 | $4 | 0,89 € | 3,74 € | 2026-11-12 |
| Amazon | **Amazon Ergo 1.0** | Agentique et code, poids ouverts | 1000k | $1 | $0.03 | $3 | 0,93 € | 2,80 € | 2026-12-07 |
| Anthropic | **Claude Haiku 4.5** | Flash / économique | 200k | $1 | $0.1 | $5 | 0,93 € | 4,67 € | 2026-11-12 |
| OpenAI | **GPT-6.1 Terra** | Intermédiaire génération courante | 1050k | $1 | $0.05 | $5 | 0,93 € | 4,67 € | 2026-11-12 |
| OpenAI | **GPT-6.1 Terra (none)** | Intermédiaire génération courante | 1050k | $1 | $0.05 | $5 | 0,93 € | 4,67 € | 2026-11-12 |
| xAI | **Grok Build 0.1** | Dédié développement logiciel | 256k | $1 | — | $2 | 0,93 € | 1,87 € | 2026-11-12 |
| Z.ai (Zhipu AI) | **GLM-5** | — | 200k | $1 | $0.2 | $3.2 | 0,93 € | 2,99 € | 2026-11-12 |
| Alibaba | **Qwen3-Max** | — | — | $1.2 | — | $6 | 1,12 € | 5,61 € | 2026-09-15 |
| Meta AI | **Muse Spark 1.1** | — | 1000k | $1.25 | $0.15 | $4.25 | 1,17 € | 3,97 € | 2026-10-23 |
| Meta AI | **Muse Spark 1.2** | — | 1000k | $1.25 | $0.15 | $4.25 | 1,17 € | 3,97 € | 2026-10-23 |
| Meta AI | **Muse Spark 1.3** | Flagship | 1000k | $1.25 | $0.15 | $4.25 | 1,17 € | 3,97 € | 2026-11-12 |
| OpenAI | **GPT-5.1** | — | — | $1.25 | $0.125 | $10 | 1,17 € | 9,34 € | 2026-11-12 |
| xAI | **Grok 4.20 (raisonnement)** | — | 1000k | $1.25 | — | $2.5 | 1,17 € | 2,34 € | 2026-11-12 |
| xAI | **Grok 4.3** | — | 1000k | $1.25 | — | $2.5 | 1,17 € | 2,34 € | 2026-11-12 |
| Alibaba | **Qwen3.6-Max (preview)** | — | — | $1.3 | — | $7.8 | 1,21 € | 7,29 € | 2026-09-15 |
| DeepSeek | **DeepSeek V4-Pro** | Flagship raisonnement | 1000k | $1.32 | $0.044 | $3.96 | 1,23 € | 3,70 € | 2026-11-12 |
| DeepSeek | **DeepSeek V4 Pro 0813 (high)** | Flagship raisonnement | 1000k | $1.32 | $0.044 | $3.96 | 1,23 € | 3,70 € | 2026-11-12 |
| DeepSeek | **DeepSeek V4 Pro 0813 (none)** | Flagship raisonnement | 1000k | $1.32 | $0.044 | $3.96 | 1,23 € | 3,70 € | 2026-11-12 |
| DeepSeek | **DeepSeek v4 Pro (unknown thinking)** | Flagship raisonnement | 1000k | $1.32 | $0.044 | $3.96 | 1,23 € | 3,70 € | 2026-11-12 |
| Z.ai (Zhipu AI) | **GLM-5.1** | — | 200k | $1.4 | $0.26 | $4.4 | 1,31 € | 4,11 € | 2026-11-12 |
| Z.ai (Zhipu AI) | **GLM-5.2** | — | 1000k | $1.4 | $0.26 | $4.4 | 1,31 € | 4,11 € | 2026-11-12 |
| Z.ai (Zhipu AI) | **GLM-5.2** | — | 1000k | $1.4 | $0.26 | $4.4 | 1,31 € | 4,11 € | 2026-11-12 |
| Z.ai (Zhipu AI) | **GLM-5.3** | Flagship raisonnement et code | 1000k | $1.4 | $0.26 | $4.4 | 1,31 € | 4,11 € | 2026-11-12 |
| Z.ai (Zhipu AI) | **GLM-5.4** | Flagship raisonnement et code | 1000k | $1.4 | $0.26 | $4.4 | 1,31 € | 4,11 € | 2026-12-07 |
| Alibaba | **Qwen4-Max** | Flagship | 1000k | $1.5 | — | $4.5 | 1,40 € | 4,20 € | 2026-11-25 |
| Google DeepMind | **Gemini 4 Hydrogen** | Modèle rapide et économique | 1048k | $1.5 | $0.075 | $7.5 | 1,40 € | 7,01 € | 2026-11-12 |
| Google DeepMind | **Gemini Helium** | Modèle rapide, successeur de Gemini 4 Hydrogen | 1048k | $1.5 | — | $7.5 | 1,40 € | 7,01 € | 2026-12-19 |
| OpenAI | **GPT-5.2** | — | — | $1.75 | $0.175 | $14 | 1,63 € | 13,08 € | 2026-11-12 |
| Moonshot | **Kimi K2.7 Code Highspeed** | Kimi K2.7 Code servi à haut débit (~180 jetons/s) | 262k | $1.9 | $0.38 | $8 | 1,77 € | 7,47 € | 2026-11-12 |
| Alibaba | **Qwen3.8-Max** | Flagship | 1000k | $2 | — | $6 | 1,87 € | 5,61 € | 2026-11-12 |
| Alibaba | **Qwen3.8 Max (0902) (unknown)** | Flagship | 1000k | $2 | — | $6 | 1,87 € | 5,61 € | 2026-11-12 |
| Anthropic | **Claude Sonnet 5** | Référence ingénierie logicielle | 1000k | $2 | $0.2 | $10 | 1,87 € | 9,34 € | 2026-11-12 |
| Anthropic | **Claude Sonnet 5.5** | Référence ingénierie logicielle | 1000k | $2 | $0.1 | $10 | 1,87 € | 9,34 € | 2026-11-12 |
| Anthropic | **Claude Sonnet 5.6** | Compromis vitesse et intelligence | — | $2 | $0.1 | $10 | 1,87 € | 9,34 € | 2026-12-24 |
| Google DeepMind | **Gemini 3.1 Pro** | Flagship raisonnement | 1000k | $2 | $0.2 | $12 | 1,87 € | 11,21 € | 2026-11-12 |
| Google DeepMind | **Gemini 4 Argon** | Flagship raisonnement long-horizon | 1048k | $2 | $0.1 | $10 | 1,87 € | 9,34 € | 2026-11-12 |
| Google DeepMind | **Gemini 4 Carbon** | Flagship | 1048k | $2 | $0.1 | $10 | 1,87 € | 9,34 € | 2026-11-12 |
| Moonshot | **Kimi K3.1 Pro** | Flagship | 1048k | $2 | $0.2 | $10 | 1,87 € | 9,34 € | 2026-11-12 |
| OpenAI | **GPT-5.6 Terra** | Équilibré développeur | 1050k | $2 | $0.2 | $12 | 1,87 € | 11,21 € | 2026-11-12 |
| OpenAI | **GPT-5.6 Terra (none)** | Équilibré développeur | 1050k | $2 | $0.2 | $12 | 1,87 € | 11,21 € | 2026-11-12 |
| OpenAI | **GPT-6 Sol** | — | 1050k | $2 | $0.2 | $10 | 1,87 € | 9,34 € | 2026-11-12 |
| OpenAI | **GPT-6 Sol (none)** | — | 1050k | $2 | $0.2 | $10 | 1,87 € | 9,34 € | 2026-11-12 |
| OpenAI | **GPT-6.1 Sol** | Flagship génération courante | 1050k | $2 | $0.1 | $10 | 1,87 € | 9,34 € | 2026-11-12 |
| OpenAI | **GPT-6.2 Sol** | Intermédiaire raisonnement | 1050k | $2 | $0.1 | $10 | 1,87 € | 9,34 € | 2026-11-18 |
| xAI | **Grok 4.5** | — | 500k | $2 | — | $6 | 1,87 € | 5,61 € | 2026-11-12 |
| xAI | **Grok 4.6** | Flagship | 500k | $2 | — | $6 | 1,87 € | 5,61 € | 2026-11-12 |
| xAI | **Grok 4.7** | Flagship | 500k | $2 | — | $6 | 1,87 € | 5,61 € | 2026-11-12 |
| Alibaba | **Qwen3.7-Max** | — | 1000k | $2.5 | — | $7.5 | 2,34 € | 7,01 € | 2026-11-12 |
| OpenAI | **GPT-5.4** | — | — | $2.5 | $0.25 | $15 | 2,34 € | 14,01 € | 2026-11-12 |
| OpenAI | **GPT-5.4 (high)** | — | — | $2.5 | $0.25 | $15 | 2,34 € | 14,01 € | 2026-11-12 |
| OpenAI | **GPT-5.4 (none)** | — | — | $2.5 | $0.25 | $15 | 2,34 € | 14,01 € | 2026-11-12 |
| Anthropic | **Claude Sonnet 4.5** | — | — | $3 | $0.3 | $15 | 2,80 € | 14,01 € | 2026-11-12 |
| Anthropic | **Claude Sonnet 4.6** | — | — | $3 | $0.3 | $15 | 2,80 € | 14,01 € | 2026-11-12 |
| Anthropic | **Claude Sonnet 4.6 (32k thinking)** | — | — | $3 | $0.3 | $15 | 2,80 € | 14,01 € | 2026-11-12 |
| Google DeepMind | **Gemini 4 Neon** | Flagship | 1048k | $3 | $0.15 | $15 | 2,80 € | 14,01 € | 2026-11-18 |
| Moonshot | **Kimi K3** | Flagship multimodal | 1048k | $3 | $0.3 | $15 | 2,80 € | 14,01 € | 2026-11-12 |
| Anthropic | **Claude Opus 5.5** | Agentique et travail d'entreprise au quotidien | 1000k | $4 | $0.2 | $20 | 3,74 € | 18,68 € | 2026-11-12 |
| Anthropic | **Claude Opus 5.6** | Agentique de longue durée et travail de fond | — | $4 | $0.2 | $20 | 3,74 € | 18,68 € | 2026-12-24 |
| Meta AI | **Muse Wonder 1.0** | Flagship (sorti le 12/10/2026) | 1048k | $4 | $0.2 | $20 | 3,74 € | 18,68 € | 2026-11-12 |
| Moonshot | **Kimi K3.1 Pro Highspeed** | Variante rapide | 1048k | $4 | $0.2 | $20 | 3,74 € | 18,68 € | 2026-11-12 |
| OpenAI | **GPT-5.6 Sol** | Haute capacité multimodal | 1050k | $4 | $0.4 | $20 | 3,74 € | 18,68 € | 2026-11-12 |
| OpenAI | **GPT-5.6 Sol (none)** | Haute capacité multimodal | 1050k | $4 | $0.4 | $20 | 3,74 € | 18,68 € | 2026-11-12 |
| OpenAI | **GPT-5.6 Sol (pro, max)** | Haute capacité multimodal | 1050k | $4 | $0.4 | $20 | 3,74 € | 18,68 € | 2026-11-12 |
| Anthropic | **Claude Opus 4.6** | — | — | $5 | $0.5 | $25 | 4,67 € | 23,36 € | 2026-11-12 |
| Anthropic | **Claude Opus 4.6 (32k thinking)** | — | — | $5 | $0.5 | $25 | 4,67 € | 23,36 € | 2026-11-12 |
| Anthropic | **Claude Opus 4.6 (64k thinking)** | — | — | $5 | $0.5 | $25 | 4,67 € | 23,36 € | 2026-11-12 |
| Anthropic | **Claude Opus 4.7** | — | — | $5 | $0.5 | $25 | 4,67 € | 23,36 € | 2026-11-12 |
| Anthropic | **Claude Opus 4.8** | — | — | $5 | $0.5 | $25 | 4,67 € | 23,36 € | 2026-11-12 |
| Anthropic | **Claude Opus 4.8** | — | — | $5 | $0.5 | $25 | 4,67 € | 23,36 € | 2026-11-12 |
| Anthropic | **Claude Opus 5** | Flagship architecture et cas complexes | 1000k | $5 | $0.5 | $25 | 4,67 € | 23,36 € | 2026-11-12 |
| OpenAI | **GPT-5.5** | — | — | $5 | $0.5 | $30 | 4,67 € | 28,03 € | 2026-11-12 |
| OpenAI | **GPT-5.5 (no thinking)** | — | — | $5 | $0.5 | $30 | 4,67 € | 28,03 € | 2026-11-12 |
| Anthropic | **Claude Fable 5.2** | Flagship raisonnement étendu | 1000k | $8 | $0.2 | $40 | 7,47 € | 37,37 € | 2026-11-12 |
| OpenAI | **GPT-6.2 Astra** | Flagship | 1050k | $8 | $0.4 | $40 | 7,47 € | 37,37 € | 2026-11-18 |
| OpenAI | **GPT-6.3 Astra** | Flagship | — | $8 | $0.4 | $40 | 7,47 € | 37,37 € | 2026-12-19 |
| Anthropic | **Claude Fable 5** | — | 1000k | $10 | $1 | $50 | 9,34 € | 46,71 € | 2026-11-12 |
| Anthropic | **Claude Fable 5.1** | Flagship raisonnement étendu | 1000k | $10 | $0.25 | $50 | 9,34 € | 46,71 € | 2026-11-12 |
| OpenAI | **GPT-6 Astra** | Flagship nouvelle génération | 1050k | $10 | $1 | $50 | 9,34 € | 46,71 € | 2026-11-12 |
| OpenAI | **GPT-6 Astra (none)** | Flagship nouvelle génération | 1050k | $10 | $1 | $50 | 9,34 € | 46,71 € | 2026-11-12 |
| OpenAI | **GPT-5 Pro** | — | — | $15 | — | $120 | 14,01 € | 112,10 € | 2026-11-12 |
| OpenAI | **GPT-5.2 Pro** | — | — | $21 | — | $168 | 19,62 € | 156,95 € | 2026-11-12 |
| OpenAI | **GPT-5.4 Pro** | — | — | $30 | — | $180 | 28,03 € | 168,16 € | 2026-11-12 |
| OpenAI | **GPT-5.4 Pro** | — | — | $30 | — | $180 | 28,03 € | 168,16 € | 2026-11-12 |
| OpenAI | **GPT-5.5 Pro** | — | — | $30 | — | $180 | 28,03 € | 168,16 € | 2026-11-12 |

**Particularités tarifaires**

- **Qwen3-Max** — Tarif 0-32k tokens. 32k-128k : 2,40 / 12,00. 128k-256k : 3,00 / 15,00.
- **Qwen3.5-Plus** — Tarif 0-256k tokens. 256k-1M : 0,50 / 3,00.
- **Qwen3.6-Flash** — Tarif 0-256k tokens. 256k-1M : 1,00 / 4,00.
- **Qwen3.6-Max (preview)** — Tarif 0-128k tokens. 128k-256k : 2,00 / 12,00.
- **Qwen3.6-Plus** — Tarif 0-256k tokens. 256k-1M : 2,00 / 6,00.
- **Qwen3.7-Flash** — Tarif 0-32k tokens. 32k-256k : 0,10 / 0,40. 256k-1M : 0,20 / 0,80.
- **Qwen3.7 Flash** — Tarif 0-32k tokens. 32k-256k : 0,10 / 0,40. 256k-1M : 0,20 / 0,80.
- **Qwen3.7-Plus** — Remise temporaire de 20 % affichée par Alibaba au 24/09/2026. (jusqu'au ?).
- **Qwen3.7-Plus** — Tarif 0-256k tokens. 256k-1M : 1,20 / 4,80.
- **Qwen3.7 Plus** — Remise temporaire de 20 % affichée par Alibaba au 24/09/2026. (jusqu'au ?).
- **Qwen3.7 Plus** — Tarif 0-256k tokens. 256k-1M : 1,20 / 4,80.
- **Qwen4-35B-A3B** — Un seul palier (0 à 1M tokens), mêmes tarifs en modes thinking et non-thinking. Autres régions (Pékin, Hong Kong, Francfort, Virginie, Tokyo) : 0,057 / 0,339. Entrée max 991K, sortie max 128K côté API.
- **Qwen4-Max** — Un seul palier (0 à 1M tokens). Batch (Chine, Pékin) : 0,707 / 2,12. qwen4-max-preview est retiré et routé vers qwen4-max au tarif standard.
- **Amazon Ergo 1.0** — Profil d'inférence Global. Profil US : 1,10 / 0,033 / 3,30. Standard, Flex et Batch au même tarif ; écriture de cache 1,25 $ (30 min). Inférence inter-régions uniquement, identifiant de base non appelable (us.amazon.ergo-1.0 ou global.amazon.ergo-1.0).
- **Claude Fable 5.2** — Écriture en cache 10,00 $ (TTL 5 min) ou 16,00 $ (TTL 1 h). Mode rapide 16,00 / 80,00. Sortie max 128K. Sorti le 09/11/2026.
- **Claude Haiku 5.5** — Tarif pour les requêtes ≤100k jetons. Au-delà : 0,50 / 0,05 / 2,50 (écriture en cache 0,625).
- **DeepSeek Flash** — heures creuses : $0.15 en entrée, $0.6 en sortie (01:00-04:00 et 06:00-10:00, lundi-vendredi).
- **DeepSeek Flash** — L'alias `deepseek-flash` sert DeepSeek-V4.1-Flash-1214 depuis le 14/12/2026 (1017 avant). Tarif inchangé. Les anciens noms deepseek-v4-flash et deepseek-v4-flash-vision-exp sont servis par le même modèle.
- **DeepSeek V4-Pro** — heures creuses : $0.66 en entrée, $1.98 en sortie (01:00-04:00 et 06:00-10:00, lundi-vendredi).
- **DeepSeek V4 Pro 0813 (high)** — heures creuses : $0.66 en entrée, $1.98 en sortie (01:00-04:00 et 06:00-10:00, lundi-vendredi).
- **DeepSeek V4 Pro 0813 (none)** — heures creuses : $0.66 en entrée, $1.98 en sortie (01:00-04:00 et 06:00-10:00, lundi-vendredi).
- **DeepSeek v4 Pro (unknown thinking)** — heures creuses : $0.66 en entrée, $1.98 en sortie (01:00-04:00 et 06:00-10:00, lundi-vendredi).
- **DeepSeek V4.1 Flash (high)** — heures creuses : $0.15 en entrée, $0.6 en sortie (01:00-04:00 et 06:00-10:00, lundi-vendredi).
- **DeepSeek V4.1 Flash (high)** — L'alias `deepseek-flash` sert DeepSeek-V4.1-Flash-1214 depuis le 14/12/2026 (1017 avant). Tarif inchangé. Les anciens noms deepseek-v4-flash et deepseek-v4-flash-vision-exp sont servis par le même modèle.
- **DeepSeek V4.1 Flash 1017 (high)** — heures creuses : $0.15 en entrée, $0.6 en sortie (01:00-04:00 et 06:00-10:00, lundi-vendredi).
- **DeepSeek V4.1 Flash 1017 (high)** — L'alias `deepseek-flash` sert DeepSeek-V4.1-Flash-1214 depuis le 14/12/2026 (1017 avant). Tarif inchangé. Les anciens noms deepseek-v4-flash et deepseek-v4-flash-vision-exp sont servis par le même modèle.
- **DeepSeek V4.1 Flash 1017 (none)** — heures creuses : $0.15 en entrée, $0.6 en sortie (01:00-04:00 et 06:00-10:00, lundi-vendredi).
- **DeepSeek V4.1 Flash 1017 (none)** — L'alias `deepseek-flash` sert DeepSeek-V4.1-Flash-1214 depuis le 14/12/2026 (1017 avant). Tarif inchangé. Les anciens noms deepseek-v4-flash et deepseek-v4-flash-vision-exp sont servis par le même modèle.
- **DeepSeek V4.1 Flash (none)** — heures creuses : $0.15 en entrée, $0.6 en sortie (01:00-04:00 et 06:00-10:00, lundi-vendredi).
- **DeepSeek V4.1 Flash (none)** — L'alias `deepseek-flash` sert DeepSeek-V4.1-Flash-1214 depuis le 14/12/2026 (1017 avant). Tarif inchangé. Les anciens noms deepseek-v4-flash et deepseek-v4-flash-vision-exp sont servis par le même modèle.
- **Gemini 3.1 Pro** — Tarif ≤200k tokens. Au-delà : 4,00 / 0,40 / 18,00.
- **Gemini 3.6 Flash** — Tarif promotionnel. Au-delà : 1,50 / 0,15 / 7,50. (jusqu'au 2026-12-31).
- **Gemini 3.8 Flash** — Tarif promotionnel. Au-delà : 1,50 / 0,15 / 7,50. (jusqu'au 2026-12-31).
- **Gemini 4 Argon** — Tarif promotionnel jusqu'au 30/11/2026. À partir du 01/12/2026 : 4,00 / 0,20 / 20,00. Disponible pour tous depuis le 13/10/2026 ; pas d'offre gratuite. (jusqu'au 2026-11-30).
- **Gemini 4 Carbon** — Tarif introductif jusqu'au 30/11/2026. À partir du 01/12/2026 : 4,00 / 0,20 / 20,00. API ouverte aux comptes payants le 10/11/2026 ; pas d'offre gratuite ; pas de palier de contexte. (jusqu'au 2026-11-30).
- **Gemini 4 Hydrogen** — Tarif unique sur tout le contexte (pas de palier). Disponible le 12/11/2026.
- **Gemini 4 Neon** — Tarif unique sur tout le contexte. Cache implicite seulement. Batch : 1,50 / 0,075 / 7,50. Sortie jusqu'à 65 536 tokens (jusqu'à 1 048 576 en « long decode »). Pas d'offre gratuite. Sorti le 18/11/2026.
- **Gemini Helium** — Sorti le 18/12/2026, poids fermés (API seule). Même tarif standard que Hydrogen. Batch 0,75 / 3,75 ; Priority 2,70 / 13,50. Prix du cache non relevé.
- **Muse Ember 1.0** — Au-delà de 200k tokens de contexte : 0,30 / 0,012 / 1,50.
- **Muse Ember 1.1** — Sorti le 08/12/2026 (API). Tarif lu sur la page du modèle.
- **Muse Spark 1.2** — Variante `muse-spark-1.2-contributor` à 0,10 / 0,002 / 0,20.
- **Muse Spark 1.3** — Variante `muse-spark-1.3-contributor` à 0,10 / 0,002 / 0,20 : les échanges y servent à améliorer le produit.
- **Muse Wonder 1.0** — Pas de variante Contributor sur l'API. La version « Wonder Full » n'est servie que dans les forfaits Muse Code Power et Maximum.
- **MiniMax-M3** — MiniMax affiche « permanent 50% off » : ce tarif est promotionnel. (jusqu'au ?).
- **MiniMax-M3** — Tarif ≤512k tokens d'entrée. Au-delà : 0,60 / 0,12 / 2,40.
- **MiniMax-M3_none** — MiniMax affiche « permanent 50% off » : ce tarif est promotionnel. (jusqu'au ?).
- **MiniMax-M3_none** — Tarif ≤512k tokens d'entrée. Au-delà : 0,60 / 0,12 / 2,40.
- **MiniMax-M4** — Un seul tarif, sans palier de contexte. Réflexion toujours active (effort low à max, défaut max). Poids annoncés « bientôt » (dépôt GitHub MiniMax-AI/MiniMax-M4, 03/12/2026) : ni poids ni licence publiés à cette date.
- **Mistral 5 Flash** — Sorti le 17/12/2026, licence « Mistral Ecosystem Open-Weight 5 » (MIT modifiée). Fenêtre de contexte non lue.
- **Mistral 5 Nano** — Sorti le 17/12/2026, licence « Mistral Ecosystem Open-Weight 5 » (MIT modifiée). Fenêtre de contexte non lue.
- **Mistral Large 4** — Disponibilité générale le 05/11/2026 (licence Mistral Ecosystem Open Weight License). Tarif ramené de 1,36 / 0,14 / 4,18 (préversion, relevé le 23/10) à 0,70 / 0,07 / 2,10 ; aucune promotion affichée. (jusqu'au ?).
- **Mistral Large 4 Preview (high)** — Disponibilité générale le 05/11/2026 (licence Mistral Ecosystem Open Weight License). Tarif ramené de 1,36 / 0,14 / 4,18 (préversion, relevé le 23/10) à 0,70 / 0,07 / 2,10 ; aucune promotion affichée. (jusqu'au ?).
- **Kimi K3** — Écriture en cache facturée 3,00 $ (TTL 5 min, par défaut) ou 6,00 $ (TTL 1 h).
- **Kimi K3.1 Pro** — Écriture en cache 2,00 $ (TTL 5 min) ou 4,00 $ (TTL 1 h) ; batch à 60 % du prix standard.
- **Kimi K3.1 Pro Highspeed** — Écriture en cache 4,00 $ (TTL 5 min) ou 8,00 $ (TTL 1 h).
- **GPT-6.1 Terra** — Entrée max 922 000, sortie max 128 000. Au-delà de 272K en entrée : entrée et cache ×2, sortie ×1,5.
- **GPT-6.1 Terra (none)** — Entrée max 922 000, sortie max 128 000. Au-delà de 272K en entrée : entrée et cache ×2, sortie ×1,5.
- **GPT-6.2 Astra** — Entrée max 922 000, sortie max 128 000. Au-delà de 272K en entrée : entrée et cache ×2, sortie ×1,5. Batch à 50 %, mode rapide ×2. Sorti le 17/11/2026.
- **GPT-6.2 Sol** — Entrée max 922 000, sortie max 128 000. Au-delà de 272K en entrée : entrée et cache ×2, sortie ×1,5. Batch à 50 %, mode rapide ×2. Sorti le 17/11/2026.
- **GPT-6.3 Astra** — Même tarif que GPT-6.2 Astra. Date de sortie non confirmée (vers le 11/12/2026 d'après la presse ; l'annonce OpenAI ne la donne pas). Fenêtre de contexte non lue.
- **Grok 4.20 (raisonnement)** — Tarif <200k tokens. Au-delà : 2,50 / 5,00.
- **Grok 4.3** — Tarif <200k tokens. Au-delà : 2,50 / 5,00.
- **Grok 4.5** — Tarif <200k tokens. Au-delà : 4,00 / 12,00.
- **Grok 4.6** — Tarif <200k tokens. Au-delà : 4,00 / 12,00.
- **Grok 4.7** — Tarif <200k tokens. Au-delà : 4,00 / 12,00.
- **Grok Build 0.1** — Tarif <200k tokens. Au-delà : 2,00 / 4,00.

---

## 7. Performance mesurée

13 benchmarks suivis, 79 écartés (saturés, obsolètes ou mesurant de la mémorisation). Chaque rejet est documenté avec son motif dans `catalog/benchmarks.yaml`.

### 7.1 État de l'art par benchmark

| Benchmark | Ce qu'il mesure | Meilleur score | Modèle | Harnais |
| :-- | :-- | --: | :-- | :-- |
| **CursorBench** | Demandes réelles de développeurs tirées des sessions Cursor, notées par de | 67.7% | `gpt-6.3-astra_max` | Cursor |
| **GPQA diamond** | Questions scientifiques de niveau doctorat, hors de portée d'une recherche | 96.8% | `gpt-6.2-astra_max` | — |
| **HLE** | Humanity's Last Exam : questions expertes volontairement très difficiles. | 54.8% | `gpt-6-astra_unknown` | — |
| **Terminal-Bench 4.1** | Tâches multi-étapes en ligne de commande : navigation, exécution, vérifica | 70.3% | `claude-opus-5-6_max` | Claude Code |
| **APEX-Agents** | Tâches de banque d'affaires, de conseil et de droit dans un environnement  | 84.2% | `gemini-4-carbon_unknown` | — |
| **ARC-AGI-2** | Raisonnement abstrait sur grilles, résistant à la mémorisation. | 95.8% | `gpt-6.2-astra_xhigh` | — |
| **FrontierCode** | Modifications de code sur de vrais dépôts, notées sur leur acceptabilité p | 54.6% | `claude-opus-5-5_medium` | claude-code |
| **FrontierSWE** | Projets d'ingénierie de plusieurs heures (implémentation, performance, rec | 69.9% | `claude-fable-5-2_max` | proximus |
| **GDP.pdf** | Questions précises sur des PDF professionnels (baux, plans, fiches techniq | 56.4% | `gemini-4-carbon_high` | — |
| **MirrorCode** | Réécrire de zéro un programme entier à partir de son seul comportement. | 98.9% | `claude-fable-5-2_max` | — |
| **Remote Labor Index** | Capacité à accomplir des missions freelance réellement rémunérées. | 41.2% | `claude-fable-5-2_unknown` | — |
| **SciCode** | Implémentation de code scientifique à partir d'énoncés de recherche. | 67.7% | `claude-fable-5-2_max` | — |
| **WeirdML v3** | Un agent explore des données inconnues et construit seul des chaînes d'app | 43.1% | `claude-fable-5-2_xhigh` | Claude Code |

> [!IMPORTANT]
> **Égalités statistiques.** Sur les benchmarks suivants, les deux premiers ne sont pas séparés au seuil de 95 % : les classer l'un devant l'autre est une erreur de lecture.
>
> - **GPQA diamond** — `gpt-6.2-astra_max` et `gemini-4-hydrogen_xhigh` (écart 0.001, intervalle 0.033)
> - **MirrorCode** — `claude-fable-5-2_max` et `claude-sonnet-5-5_max` (écart 0.011, intervalle 0.037)
> - **WeirdML v3** — `claude-fable-5-2_xhigh` et `gpt-6-astra_xhigh` (écart 0.009, intervalle 0.024)
> - **Terminal-Bench 4.1** — `claude-opus-5-6_max` et `claude-sonnet-5-6_max` (écart 0.009, intervalle 0.035)

### 7.2 Coût mesuré et effort de raisonnement

Les suffixes `low` à `max` ne désignent pas des modèles différents mais le **budget de raisonnement** accordé au même modèle. Son effet dépasse souvent l'écart entre deux modèles concurrents, et il se paie. Le coût ci-dessous est celui **réellement mesuré pendant le run**, pas un prix au token.

Benchmark de référence sur cet axe : **CursorBench**, mesuré sous un harnais unique (`Cursor`) — l'écart observé s'impute donc au modèle et à son effort, pas au harnais.

| Modèle | Effort le plus bas | Effort le plus haut | Gain | Surcoût |
| :-- | :-- | :-- | --: | --: |
| `gpt-6.3-astra` | low — 44.5% à $0.71 | max — 67.7% à $11.36 | +23.2 pts | ×16.0 |
| `gemini-4-neon` | low — 45.5% à $1.26 | xhigh — 65.4% à $10.67 | +19.9 pts | ×8.5 |
| `claude-opus-5-6` | low — 58.9% à $2.27 | max — 63.9% à $15.62 | +5.0 pts | ×6.9 |
| `gemini-4-carbon` | low — 55.0% à $8.64 | high — 61.5% à $8.52 | +6.5 pts | ×1.0 |
| `gemini-4-hydrogen` | low — 23.9% à $0.28 | xhigh — 61.4% à $8.09 | +37.5 pts | ×28.9 |
| `claude-fable-5-2` | low — 53.4% à $4.26 | max — 61.3% à $48.11 | +7.9 pts | ×11.3 |
| `claude-sonnet-5-6` | low — 48.5% à $0.72 | max — 58.9% à $6.24 | +10.4 pts | ×8.7 |
| `claude-opus-5-5` | low — 42.7% à $1.43 | max — 58.1% à $11.88 | +15.4 pts | ×8.3 |
| `gemini-4-argon` | low — 47.9% à $7.96 | high — 56.5% à $9.14 | +8.6 pts | ×1.1 |
| `claude-sonnet-5-5` | low — 31.8% à $0.44 | max — 54.4% à $8.63 | +22.6 pts | ×19.6 |
| `grok-4.7` | low — 31.5% à $2.73 | xhigh — 48.6% à $10.19 | +17.1 pts | ×3.7 |
| `claude-haiku-5-5` | low — 27.8% à $0.08 | max — 48.4% à $1.14 | +20.6 pts | ×14.2 |
| `grok-4.6` | low — 33.1% à $1.76 | xhigh — 44.3% à $5.26 | +11.2 pts | ×3.0 |
| `muse-spark-1.3` | minimal — 21.3% à $0.69 | max — 41.9% à $2.89 | +20.6 pts | ×4.2 |
| `gpt-5.6-sol` | low — 23.0% à $0.98 | max — 40.9% à $7.60 | +17.9 pts | ×7.8 |

Un gain faible pour un surcoût élevé signale que l'effort supplémentaire ne s'achète plus. Certains modèles **régressent** au palier maximal.

---

## Ce que ce document n'affirme pas

Un référentiel honnête énonce ses limites avant ses conclusions.

- **Aucun classement de « meilleur modèle ».** La question est mal posée : un
  score appartient au triplet *(modèle × harnais × effort de raisonnement)*.
- **Aucun score composite maison.** Agréger des benchmarks aux protocoles
  différents produit un nombre sans signification.
- **Aucune interpolation.** Un modèle non mesuré sur un benchmark reste vide.
- **Le coût par tâche de benchmark n'est pas le coût d'une journée de
  développement.** Il en donne un ordre de grandeur comparatif, rien de plus.
- **Rien sur la latence perçue, l'ergonomie du harnais ni la qualité durable du
  code produit** — trois facteurs qui pèsent souvent plus que quelques points de
  benchmark.

---

## Sources et licences

Données de benchmark : [Epoch AI — *Capabilities & Benchmarking*](https://epoch.ai/benchmarks), sous licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Tarifs relevés sur les pages officielles des fournisseurs, dont l'URL et la date de consultation figurent dans `catalog/`. Attributions complètes : [`ATTRIBUTION.md`](./ATTRIBUTION.md).

