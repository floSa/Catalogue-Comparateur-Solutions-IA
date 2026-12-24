<!-- FICHIER GÉNÉRÉ par pipeline/build_guide.py — ne pas éditer.
     Corriger dans catalog/, puis régénérer. -->

# Agrégateurs cloud

11 outils au catalogue. Relevé du 2026-12-24, généré depuis `catalog/tools.yaml`.

## Bifrost

- **Éditeur :** Maxim AI
- **Site :** [https://www.getmaxim.ai/bifrost](https://www.getmaxim.ai/bifrost)
- **Dépôt :** [https://github.com/maximhq/bifrost](https://github.com/maximhq/bifrost)
- **Statut :** active
- **Capacités :** BYOK, modèles locaux, MCP, gratuit

Passerelle open-source (Apache-2.0) à héberger soi-même, alternative à LiteLLM orientée performance : plus de 23 fournisseurs, fait aussi passerelle MCP. Offre Enterprise sur devis.

## Claude Code Router

- **Éditeur :** musistudio (open-source)
- **Dépôt :** [https://github.com/musistudio/claude-code-router](https://github.com/musistudio/claude-code-router)
- **Statut :** active
- **Capacités :** BYOK, modèles locaux, MCP, gratuit

Passerelle locale et plan de contrôle pour agents de code, open-source (MIT) : branche Claude Code, Codex, Kimi CLI, OpenCode, Pi ou ZCode sur le fournisseur de modèles choisi.

## Cloudflare AI Gateway

- **Éditeur :** Cloudflare
- **Site :** [https://developers.cloudflare.com/ai-gateway/](https://developers.cloudflare.com/ai-gateway/)
- **Tarifs :** [https://developers.cloudflare.com/ai-gateway/reference/pricing/](https://developers.cloudflare.com/ai-gateway/reference/pricing/)
- **Statut :** active
- **Capacités :** BYOK, gratuit

Passerelle hébergée : tableau de bord, cache, limitation de débit, gratuits. Journalisation soumise à la tarification Workers Logs pour les comptes créés depuis le 24/09/2026. En facturation unifiée, 5 % de frais sur l'achat de crédits, inférence sans marge.

## Eden AI

- **Éditeur :** Eden AI
- **Site :** [https://www.edenai.co](https://www.edenai.co)
- **Tarifs :** [https://www.edenai.co/pricing](https://www.edenai.co/pricing)
- **Statut :** active
- **Capacités :** BYOK

Passerelle hébergée vers environ 1 000 modèles de 50 fournisseurs : aucune marge sur les modèles, 5,5 % de frais sur l'achat de crédits.

## Hugging Face Inference Providers

- **Éditeur :** Hugging Face
- **Site :** [https://huggingface.co/docs/inference-providers](https://huggingface.co/docs/inference-providers)
- **Tarifs :** [https://huggingface.co/docs/inference-providers/pricing](https://huggingface.co/docs/inference-providers/pricing)
- **Statut :** active
- **Capacités :** BYOK, MCP
- **Forfait PRO :** $9 — 8,41 € HT · 10,09 € TTC
- **Forfait Team :** $20/u — 18,68 € HT · 22,42 € TTC
- **Forfait Enterprise :** $500/u — 467,10 € HT · 560,52 € TTC

Accès unifié à plusieurs fournisseurs d'inférence via un compte Hugging Face : tarif du fournisseur répercuté sans marge ; avec sa propre clé fournisseur, Hugging Face ne facture pas l'appel. Crédits inclus : aucun en Free, 2 $/mois en PRO.

## Kilo Gateway

- **Éditeur :** Kilo-Org
- **Site :** [https://kilo.ai/gateway](https://kilo.ai/gateway)
- **Statut :** active
- **Capacités :** BYOK, gratuit

Passerelle de Kilo, utilisable hors de Kilo Code : plus de 500 modèles au tarif du fournisseur, sans marge, y compris en BYOK ; 5 % de frais sur l'achat de crédits.

## LiteLLM (proxy)

- **Éditeur :** BerriAI
- **Site :** [https://docs.litellm.ai/docs/](https://docs.litellm.ai/docs/)
- **Documentation :** [https://docs.litellm.ai/docs/](https://docs.litellm.ai/docs/)
- **Dépôt :** [https://github.com/BerriAI/litellm](https://github.com/BerriAI/litellm)
- **Statut :** active
- **Capacités :** BYOK, modèles locaux, MCP, gratuit

Passerelle à héberger soi-même : une API au format OpenAI devant plus de 100 fournisseurs, avec ses propres clés. Open-source sous MIT (hors module entreprise, sous licence propre). Offre Enterprise sur devis.

## Magpie

- **Éditeur :** yetone (open-source)
- **Site :** [https://usemagpie.ai](https://usemagpie.ai)
- **Documentation :** [https://usemagpie.ai/docs/start](https://usemagpie.ai/docs/start)
- **Dépôt :** [https://github.com/yetone/magpie](https://github.com/yetone/magpie)
- **Statut :** active
- **Capacités :** BYOK, modèles locaux, gratuit

Passerelle locale qui réunit en un seul pool tous les forfaits et clés que l'on paie (Claude, ChatGPT, Copilot, GLM Coding Plan, Kimi Code…) : n'importe quel agent (Claude Code, Codex, Claude Desktop…) peut utiliser n'importe lequel. Quand un quota est épuisé, le compte ou le fournisseur suivant prend le relais. Masquage optionnel des clés et courriels avant l'envoi. Licence MIT, écrit en Go, créé le 23/09/2026, 47 596 étoiles GitHub au 10/12/2026.

## OpenCode Zen

- **Éditeur :** Anomaly
- **Site :** [https://opencode.ai/zen](https://opencode.ai/zen)
- **Statut :** active
- **Capacités :** —

Sélection de modèles testés par l'équipe d'OpenCode pour les agents de code, utilisable avec n'importe quel agent : facturée au tarif du fournisseur, plus les frais de carte sur les recharges.

## OpenRouter

- **Éditeur :** OpenRouter, Inc.
- **Site :** [https://openrouter.ai](https://openrouter.ai)
- **Documentation :** [https://openrouter.ai/docs](https://openrouter.ai/docs)
- **Tarifs :** [https://openrouter.ai/docs/faq](https://openrouter.ai/docs/faq)
- **Statut :** active
- **Capacités :** BYOK, MCP, gratuit

Passerelle universelle au format OpenAI : une clé pour tous les laboratoires. Aucune marge sur l'inférence — le tarif du fournisseur est répercuté tel quel. La facturation porte sur l'achat de crédits : 5,5 % par carte (0,80 $ minimum) en Standard, 8 % en Business, 5 % en USDC. En BYOK, 5 % sur l'usage au-delà de 25 000 $/mois (franchise sur mesure en entreprise). Pas d'abonnement.

## Vercel AI Gateway

- **Éditeur :** Vercel
- **Site :** [https://vercel.com/docs/ai-gateway](https://vercel.com/docs/ai-gateway)
- **Tarifs :** [https://vercel.com/docs/ai-gateway/pricing](https://vercel.com/docs/ai-gateway/pricing)
- **Statut :** active
- **Capacités :** BYOK, gratuit

Passerelle hébergée : aucune marge ni frais de plateforme sur les jetons, frais de paiement à la charge du client. Clés personnelles acceptées sans marge, mais l'achat de crédits reste obligatoire. Offre gratuite limitée à une partie des modèles. Options payantes (dont la rétention nulle à l'échelle de l'équipe, 0,10 $ pour 1 000 requêtes).

