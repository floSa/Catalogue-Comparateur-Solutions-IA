# Protocole Méthodologique d'Audit des Solutions de Dev IA (Août 2026)

## 1. Contexte & Objectif
Ce protocole établit une méthode de veille, de classification et d'évaluation comparative des outils d'assistance au développement par Intelligence Artificielle (IDE, extensions, applications desktop, agents CLI, passerelles et modèles de fondation).

L'objectif est d'éliminer toute ambiguïté conceptuelle en séparant distinctement le client d'interface, la passerelle de transport, le modèle sous-jacent et le modèle économique.

---

## 2. Les 4 Couches Structurelles Fondamentales

```
┌────────────────────────────────────────────────────────────────────────┐
│ COUCHE 1 : LE HARNAIS D'EXÉCUTION (Interface Développeur)              │
│ - IDE Dérivés IA (Forks VS Code / Éditeurs natifs)                    │
│ - Extensions Agentes VS Code / JetBrains                              │
│ - Applications Desktop Autonomes (GUI & Espaces de travail)            │
│ - Agents CLI & Frameworks Terminal Autonomes                          │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ (Protocole : REST, OpenAI API, MCP)
┌───────────────────────────────────▼────────────────────────────────────┐
│ COUCHE 2 : LA PASSERELLE / ROUTEUR D'ACCÈS                            │
│ - Agrégateurs Cloud Multi-Fournisseurs (OpenRouter, Together AI)       │
│ - Serveurs Locaux OpenAI-Compatibles (Ollama, LM Studio Server, vLLM)  │
│ - Connexion Directe Provider (Clé API officielle du Lab)               │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ COUCHE 3 : LE FOURNISSEUR DE MODÈLE (Le Laboratoire IA)               │
│ - Laboratoires Propriétaires (Anthropic, OpenAI, Moonshot AI)          │
│ - Laboratoires Mixtes / Open-Weights (DeepSeek, Qwen/Alibaba, Mistral) │
│ - Spécialistes Open-Source / Recherche (Nous Research, Zhipu AI)       │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ COUCHE 4 : LE MODÈLE ÉCONOMIQUE                                        │
│ - Abonnement Forfaitaire SaaS (Quotas de requêtes rapides / crédits)   │
│ - Facturation à l'Usage / BYOK (Prix au 1M tokens : Input/Output/Cache)│
│ - Gratuité / Auto-hébergement (Modèles Open-Weights sur GPU local)     │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Collecte des données

La collecte suit la procédure unique : [06_protocole_operatoire.md](06_protocole_operatoire.md).

