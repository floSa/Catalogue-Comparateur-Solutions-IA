#!/usr/bin/env python3
"""
Structure interne des modèles, lue dans le `config.json` de leur dépôt Hugging Face.

Source primaire : le fichier de l'éditeur lui-même. Rien n'est calculé ni déduit :
une valeur absente du fichier reste vide. Le résultat (catalog/archi.yaml, GÉNÉRÉ)
est affiché dans la page, donc lisible hors ligne ; le lien hfviewer.com n'est que
la version graphique, en ligne.

  python3 pipeline/hf_config_ingest.py                  # utilise le cache local
  python3 pipeline/hf_config_ingest.py --force-download # relit chaque config.json
"""
from __future__ import annotations

import argparse
import collections
import itertools
import json
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
RAW = ROOT / "sources" / "raw" / "hf_config"

# Sections du catalogue qui portent une URL de dépôt Hugging Face.
SECTIONS = {"slm": "slm.yaml", "ocr": "ocr.yaml", "dm": "dm.yaml"}

# Un même concept porte des noms différents selon les familles : on liste les
# noms rencontrés, dans l'ordre de préférence. Aucun autre calcul.
ALIAS = {
    "couches": ("num_hidden_layers", "n_layer", "num_layers", "n_layers"),
    "taille_cachee": ("hidden_size", "n_embd", "d_model", "dim"),
    "tetes": ("num_attention_heads", "n_head", "num_heads", "n_heads"),
    "tetes_kv": ("num_key_value_heads", "n_head_kv"),
    "vocabulaire": ("vocab_size",),
    "contexte_max": ("max_position_embeddings", "n_positions", "max_seq_len", "seq_length"),
    "experts": ("num_experts", "n_routed_experts", "moe_num_experts", "num_local_experts"),
    "experts_actifs": ("num_experts_per_tok", "top_k_experts", "moe_k", "moe_top_k"),
    "experts_partages": ("n_shared_experts", "moe_num_shared_experts", "num_shared_experts"),
    "fenetre_glissante": ("sliding_window",),
    "taille_ffn": ("intermediate_size", "ffn_hidden_size", "ffn_dim", "n_inner"),
    "taille_ffn_expert": ("moe_intermediate_size", "expert_intermediate_size"),
}
# Dans une config multimodale, le langage est dans une sous-section.
SOUS_SECTIONS = ("text_config", "llm_config", "language_config")


def depot(url: str | None) -> tuple[str, str] | None:
    """`https://huggingface.co/org/depot` → (org, depot) ; sinon None."""
    p = (url or "").split("/")
    if len(p) == 5 and p[0] == "https:" and p[2] == "huggingface.co" and p[3] and p[4] \
            and "?" not in p[4] and "#" not in p[4]:
        return p[3], p[4]
    return None


def fetch(org: str, repo: str, force: bool) -> tuple[int, dict | None]:
    RAW.mkdir(parents=True, exist_ok=True)
    cache = RAW / f"{org}__{repo}.json"
    if cache.exists() and not force:
        txt = cache.read_text(encoding="utf-8")
        try:
            return 200, json.loads(txt)
        except json.JSONDecodeError:
            return 200, None
    req = urllib.request.Request(f"https://huggingface.co/{org}/{repo}/raw/main/config.json",
                                 headers={"User-Agent": "Mozilla/5.0 (tandem-ai)"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
    except urllib.error.HTTPError as e:
        return e.code, None
    except urllib.error.URLError:
        return 0, None
    cache.write_bytes(body)
    try:
        return 200, json.loads(body)
    except json.JSONDecodeError:
        return 200, None


def first(d: dict, names: tuple[str, ...]):
    for n in names:
        if isinstance(d.get(n), (int, float)) and not isinstance(d.get(n), bool):
            return d[n]
    return None


def parse(cfg: dict) -> dict:
    """Extrait les champs connus. Une clé absente donne None, jamais une valeur par défaut."""
    texte = next((cfg[s] for s in SOUS_SECTIONS if isinstance(cfg.get(s), dict)), cfg)
    out = {"type": cfg.get("model_type") or texte.get("model_type")}
    for champ, noms in ALIAS.items():
        out[champ] = first(texte, noms)
    lt = texte.get("layer_types")
    out["types_de_couches"] = (dict(collections.Counter(lt))
                               if isinstance(lt, list) and all(isinstance(x, str) for x in lt) else None)
    # Ordre réel des couches, en séquences : [[type, nombre], …] (lu tel quel, jamais déduit).
    out["ordre_couches"] = ([[k, len(list(g))] for k, g in itertools.groupby(lt)]
                            if out["types_de_couches"] else None)
    out["sous_modeles"] = sorted(k[:-7] for k in cfg if k.endswith("_config") and isinstance(cfg[k], dict)
                                 and k not in SOUS_SECTIONS) or None
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force-download", action="store_true")
    args = ap.parse_args()

    cibles: list[tuple[str, str, str, str]] = []
    # Modèles généralistes à poids ouverts : dépôt relevé à la main dans catalog/hf_depots.yaml.
    man = yaml.safe_load((CATALOG / "hf_depots.yaml").read_text(encoding="utf-8")) or {}
    for mid, v in (man.get("depots") or {}).items():
        d = depot(v.get("url"))
        if d:
            cibles.append(("llm", mid, *d))
    for sec, fichier in SECTIONS.items():
        doc = yaml.safe_load((CATALOG / fichier).read_text(encoding="utf-8"))
        for e in doc.get("entries", []):
            d = depot(e.get("url"))
            if d:
                cibles.append((sec, e["id"], *d))

    with ThreadPoolExecutor(max_workers=8) as ex:
        res = list(ex.map(lambda c: fetch(c[2], c[3], args.force_download), cibles))

    # Panne ou quota (0, 429, 5xx) : ce n'est pas une réponse de l'éditeur. Réécrire
    # archi.yaml effacerait des structures déjà relevées.
    pannes = [f"{c[2]}/{c[3]} ({code or 'réseau'})" for c, (code, _) in zip(cibles, res)
              if code == 0 or code == 429 or code >= 500]
    if pannes:
        print(f"✗ {len(pannes)} config.json injoignables, catalog/archi.yaml non réécrit : "
              + ", ".join(pannes[:3]))
        return 1

    sortie: dict[str, dict] = {s: {} for s in ("llm", *SECTIONS)}
    ok = 0
    for (sec, eid, org, repo), (code, cfg) in zip(cibles, res):
        src = f"https://huggingface.co/{org}/{repo}/blob/main/config.json"
        if cfg is None:
            sortie[sec][eid] = {"statut": "indisponible", "http": code, "depot": f"{org}/{repo}",
                                "source": src}
            continue
        sortie[sec][eid] = {"statut": "lu", "depot": f"{org}/{repo}", "source": src, **parse(cfg)}
        ok += 1

    doc = {"_generated": {
        "by": "pipeline/hf_config_ingest.py", "on": date.today().isoformat(),
        "basis": "config.json du dépôt Hugging Face de l'éditeur ; valeurs recopiées, jamais calculées.",
        "warning": "GÉNÉRÉ — ne pas éditer à la main."}, **sortie}
    (CATALOG / "archi.yaml").write_text(
        yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=100), encoding="utf-8")
    print(f"✓ catalog/archi.yaml — {ok}/{len(cibles)} config.json lus")
    for sec, d in sortie.items():
        lus = sum(1 for v in d.values() if v["statut"] == "lu")
        print(f"    {sec:4s} {lus}/{len(d)} lus")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
