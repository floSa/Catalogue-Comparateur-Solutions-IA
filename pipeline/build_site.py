#!/usr/bin/env python3
"""
Génère site/index.html : la vue interactive du référentiel.

Page autonome (aucune dépendance externe, données embarquées) — donc publiable
telle quelle sur GitHub Pages ou en artifact.
"""
from __future__ import annotations
import collections, json, sys
from datetime import date, timedelta
from pathlib import Path
import yaml

import scope

ROOT = Path(__file__).resolve().parent.parent
CATALOG, SITE = ROOT / "catalog", ROOT / "site"


def load(n):
    return yaml.safe_load((CATALOG / n).read_text(encoding="utf-8")) or {}


FRAICHEUR_JOURS = 120


def web(u):
    """Les liens des classements viennent de tiers : seuls http et https deviennent cliquables
    (un « javascript: » s'exécuterait au clic)."""
    return u if str(u).startswith(("https://", "http://")) else None


def embarquer(payload: dict) -> str:
    """JSON placé dans une balise <script> : un nom contenant « </script> » la fermerait."""
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def build_payload() -> dict:
    meta, bench = load("_meta.yaml"), load("benchmarks.yaml")
    labs = {l["id"]: l for l in load("labs.yaml").get("labs", [])}
    models = load("models.yaml").get("models", [])
    scores = load("scores.yaml").get("scores", [])

    org2lab = {"Google": "google", "Anthropic": "anthropic", "OpenAI": "openai", "Google DeepMind": "google",
               "DeepSeek": "deepseek", "Alibaba": "alibaba", "Mistral AI": "mistral",
               "Moonshot": "moonshot", "Z.ai (Zhipu AI)": "zhipu", "xAI": "xai",
               "Meta AI": "meta", "MiniMax": "minimax"}
    # Seule la génération en cours est publiée : un modèle sorti plus de FRAICHEUR_JOURS
    # avant le dernier de son fournisseur (Opus 4.6 face à Opus 5.5) n'a plus de sens
    # pour un lecteur d'aujourd'hui. Il reste dans catalog/ (traçabilité, historique git)
    # mais n'entre pas dans la page. Date inconnue : on garde.
    def _cle(org):
        return org2lab.get(org, org)
    dernier = {}
    for k, d in [(m.get("lab"), m.get("released_on")) for m in models] + \
                [(_cle(s.get("organization")), s.get("model_released_on")) for s in scores]:
        if k and d and d > dernier.get(k, ""):
            dernier[k] = str(d)

    def a_jour(k, d):
        if not (k and d and k in dernier):
            return True
        return (date.fromisoformat(dernier[k]) - date.fromisoformat(str(d))).days <= FRAICHEUR_JOURS

    models = [m for m in models
              if not m.get("superseded") and a_jour(m.get("lab"), m.get("released_on"))]
    scores = [s for s in scores
              if a_jour(_cle(s.get("organization")), s.get("model_released_on"))]
    # Les scores sont indexés par version Epoch, les tarifs par identifiant de
    # modèle : on projette les tarifs sur toutes les versions connues du modèle
    # pour que le croisement prix × performance puisse se faire.
    price, priced_models = {}, []
    for m in models:
        p = m.get("pricing") or {}
        if p.get("input_per_1m") is None:
            continue
        rec = {"in": p["input_per_1m"], "out": p.get("output_per_1m"),
               "cached": p.get("input_cached_per_1m"),
               "src": (p.get("source") or {}).get("url"),
               "on": (p.get("source") or {}).get("verified_on")}
        price[m["id"]] = rec
        for v in m.get("epoch_model_versions", []):
            price[v] = rec
        # Un tarif dérivé — variante d'effort, ou instantané daté rattaché par
        # `applies_to` — désigne la même référence facturée que sa base. Le
        # reprendre ici produit deux lignes au tarif identique.
        src = p.get("source") or {}
        if src.get("variant_of") or src.get("priced_as"):
            continue
        priced_models.append({
            "id": m["id"], "name": m.get("display_name") or m["id"],
            "lab": m.get("lab"), "role": m.get("role"),
            "ctx": m.get("context_window"),
            "ctx_src": m.get("context_source"),
            "api_id": m.get("api_model_id"),
            **rec,
            "offpeak": p.get("offpeak"), "promo": p.get("promo_note"),
            "tier": p.get("tier_note"),
        })
    priced_models.sort(key=lambda x: x["in"])

    # Accessibilité des poids selon Epoch (model_metadata), projetée sur chaque version.
    acc = {}
    for m in models:
        a = m.get("accessibility") or ""
        k = "ouvert" if a.startswith("Open weights") else "ferme" if a else None
        for v in [m["id"], *m.get("epoch_model_versions", [])]:
            acc[v] = k
    rows = []
    for s in scores:
        if s.get("score") is None or not s.get("model_version"):
            continue
        rows.append({
            "b": s["benchmark"],
            "m": s["model_version"],
            "d": s.get("model_display") or s["model_version"],
            "o": s.get("organization") or "—",
            "l": org2lab.get(s.get("organization") or "", "autre"),
            "h": s.get("harness"),
            "mb": s.get("model_base"),
            "a": acc.get(s["model_version"]) or acc.get(s.get("model_base")),
            "ef": s.get("effort"),
            "c": s.get("cost_usd"),
            "s": s["score"],
            "e": s.get("stderr"),
            "r": s.get("model_released_on"),
            "p": s.get("provenance"),
            "u": web(s.get("source_url")),
            "v": web(s.get("evidence_url")),
        })

    guide = {g["name"]: g for g in load("benchmark_guide.yaml").get("benchmarks", [])}
    benches = [{"name": b["name"], "domain": b["domain"], "tier": b["tier"],
                "x": {k: guide.get(b["name"], {}).get(k)
                      for k in ("famille", "court", "auteur", "evalue", "comment", "pourquoi", "source")},
                "measures": b["measures"], "caveat": b.get("caveat"),
                "ceiling": b.get("score_ceiling"), "provenance": b["provenance"],
                "released": b.get("released_on")}
               for b in bench.get("tracked", []) if b.get("track")]

    plans = load("plans.yaml").get("plans", [])
    tools = load("tools.yaml").get("tools", [])
    fx = (meta.get("fx") or {}).get("usd_eur", 0.92)
    vat = (meta.get("vat") or {}).get("rate", 0.20)
    for pl in plans:
        u = pl.get("price_usd_month")
        if u is not None:
            pl["eur_ht"] = round(u * fx, 2)          # pro, autoliquidation
            pl["eur_ttc"] = round(u * fx * (1 + vat), 2)  # particulier, TVA FR

    ocr, ocrb = load("ocr.yaml"), load("ocr_benchmarks.yaml")
    dm, dms = load("dm.yaml"), load("dm_scores.yaml")
    slm, slms = load("slm.yaml"), load("slm_scores.yaml")
    archi = load("archi.yaml")  # structure lue dans les config.json (pipeline/hf_config_ingest.py)
    hf_dep = load("hf_depots.yaml").get("depots", {})
    # Fenêtre glissante : un modèle sorti il y a plus de 18 mois quitte la page à la génération suivante.
    lim = (date.fromisoformat(scope.date_releve()) - timedelta(days=548)).isoformat()
    slm["entries"] = [e for e in slm.get("entries", []) if str(e.get("sortie") or e.get("depot_cree")) >= lim]
    import re
    def fiche(nom):
        return next((e["id"] for e in dm.get("entries", []) if re.search(e["motif"], nom)), None)
    dm_rows = [{"b": r["benchmark"], "n": r["name"], "s": r["score"], "e": fiche(r["name"]),
                "k": r.get("kind") or r.get("board"), "t": r.get("tie_band"), "d": r.get("domains"),
                "x": r.get("axes"), "c": r.get("composite"), "p": r.get("params_b"),
                "lt": r.get("licence"), "lc": r.get("licence_classe"),
                "u": web(r.get("weights_url")), "w": bool(r.get("weights_url")) and r.get("board") != "api"
                and r.get("kind") != "hosted API"}
               for r in dms.get("scores", [])]
    dm_rows += [{"b": r["benchmark"], "n": r["model"], "s": r["score"], "e": fiche(r["model"]),
                 "k": r.get("kind"), "x": {k: v for k, v in (r.get("subscores") or {}).items()
                                            if not k.startswith(("cost", "time"))},
                 "u": web(r.get("source_url")), "w": False, "g": r.get("kind") == "LLM"}
                for r in dm.get("aa_scores", [])]
    # Édition et date de mise à jour des classements ingérés : lues dans le fichier généré,
    # la fiche saisie à la main ne suit pas les rafraîchissements.
    gen = dms.get("_generated") or {}
    releve = {"jev-decision-index": {"mis_a_jour": str(gen.get("upstream_generated_utc") or "")[:10] or None},
              "jevbench": {"edition": (gen.get("jevbench") or {}).get("revision"), "mis_a_jour": str(gen.get("on") or "") or None}}
    # Le suivi de vérification (non_verifie, verified_on) reste au catalogue.
    nett = lambda d: {k: v for k, v in d.items() if k not in ("non_verifie", "verified_on")}
    return {
        "tools_ecartes": [{k: e.get(k) for k in ("id", "name", "vendor", "reason")}
                          for e in load("tools.yaml").get("ecartes", [])],
        "ocr": {"entries": [dict(nett(e), structure=archi.get("ocr", {}).get(e["id"]), nv=e.get("non_verifie"),
                         vo=e.get("verified_on")) for e in ocr.get("entries", [])],
                "ecartes": ocr.get("ecartes", []), "classes": ocr.get("licence_classes", {}),
                "benchmarks": [nett(b) for b in ocrb.get("benchmarks", [])],
                "rejected": ocrb.get("rejected", []),
                "scores": [nett(r) for r in ocrb.get("scores", [])]},
        "dm": {"entries": [{**{k: v for k, v in e.items() if k not in ("non_verifie", "verified_on", "motif", "poids")},
                            "structure": archi.get("dm", {}).get(e["id"]),
                            "nv": e.get("non_verifie"), "vo": e.get("verified_on")}
                           for e in dm.get("entries", [])],
               "benchmarks": [dict(nett(b), **releve.get(b["id"], {})) for b in dm.get("benchmarks", [])],
               "rejected": dm.get("rejected", []), "ecartes": dm.get("ecartes", []),
               "domains": (dms.get("_generated") or {}).get("domains", {}),
               "scores": dm_rows},
        "slm": {"entries": [{**{k: v for k, v in e.items() if k not in ("non_verifie", "verified_on", "motif", "scores_editeur")},
                             "structure": archi.get("slm", {}).get(e["id"]),
                             "nv": e.get("non_verifie"), "vo": e.get("verified_on")}
                            for e in slm.get("entries", [])],
                "benchmarks": slm.get("benchmarks", []), "rejected": slm.get("rejected", []),
                "seuil": (slm.get("_meta") or {}).get("seuil"),
                "lmarena_date": (slms.get("_generated") or {}).get("lmarena_published"),
                "scores": [dict(x, prov="officiel" if x["benchmark"] in ("epoch-eci", "lmarena-text", "vectara-hhem")
                                else "tiers") for x in slms.get("scores", [])]
                          + [dict(x, prov="editeur") for x in slm.get("editeur_scores", [])]},
        "edition": meta.get("audit", {}).get("label", ""),
        "generated": scope.date_releve(),
        "fx": meta.get("fx", {}),
        "benchmarks": benches,
        "rejected": bench.get("rejected", []),
        "labs": [{"id": v["id"], "name": v["name"], "country": v["country"],
                  "pricing_url": v["pricing_url"]} for v in labs.values()],
        "scores": rows,
        "prices": price,
        "priced_models": priced_models,
        "plans": plans,
        "hf": {k: {"url": hf_dep.get(k, {}).get("url"), "structure": v}
               for k, v in archi.get("llm", {}).items()},
        # Les blocs `verification` et les notes de conformité documentent le
        # travail d'audit, pas le sujet : ils restent dans le catalogue mais ne
        # sont pas embarqués dans la page.
        # Un dépôt archivé ne se recommande pas. Les fiches restent au catalogue
        # — savoir qu'un outil est mort a de la valeur pour qui tient la donnée —
        # mais elles ne partent pas dans la page : les compteurs et les listes
        # s'alignent ainsi d'eux-mêmes sur ce qui est encore vivant.
        "tools": [{k: v for k, v in t.items()
                   if k not in ("verification", "caps_sources", "caps_note", "caps_checked_on")}
                  | ({"compliance": {k2: v2 for k2, v2 in (t.get("compliance") or {}).items()
                                     if k2 not in ("note", "status", "verified_on")}}
                     if t.get("compliance") else {})
                  for t in tools if t.get("status") != "retired"],
        "labs_full": [{"id": v["id"], "name": v["name"], "country": v["country"],
                       "pricing_url": v["pricing_url"], "docs": v.get("api_docs_url")}
                      for v in labs.values()],
        "vat": vat,
        "counts": {"labs": len(labs), "models": len(models),
                   "benchmarks": len(benches), "scores": len(rows),
                   "priced": len(priced_models), "plans": len(plans),
                   "tools": len(tools),
                   "tools_verified": sum(1 for t in tools
                       if (t.get("verification") or {}).get("status") != "unverified")},
    }


HTML = r"""<!doctype html>
<html lang="fr">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tandem</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Serif:wght@500;600&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
:root{
  color-scheme:light;
  --bg:#fbfcfd; --panel:#ffffff; --line:#e2e6ec; --line-strong:#c8cfd9;
  --ink:#0a0d12; --ink-2:#4c535e; --ink-3:#676e79;
  --s1:#2a78d6; --s2:#eb6834; --s3:#1baf7a; --s4:#eda100; --s5:#e87ba4;
  --s6:#008300; --s7:#4a3aa7; --s8:#e34948;
  --grid:#edf0f4; --warn:#eda100; --bad:#e34948; --good:#1baf7a;
  --seq1:#cde2fb;--seq2:#9ec5f4;--seq3:#6da7ec;--seq4:#3987e5;--seq5:#256abf;--seq6:#184f95;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  color-scheme:dark;
  --bg:#101317; --panel:#171b21; --line:#2b323b; --line-strong:#3e4753;
  --ink:#ffffff; --ink-2:#bcc3cd; --ink-3:#a7aeb9;
  --s1:#3987e5; --s2:#d95926; --s3:#199e70; --s4:#c98500; --s5:#d55181;
  --s6:#008300; --s7:#9085e9; --s8:#e66767;
  --grid:#232931; --warn:#c98500; --bad:#e66767; --good:#199e70;
  --seq1:#104281;--seq2:#184f95;--seq3:#256abf;--seq4:#2a78d6;--seq5:#5598e7;--seq6:#9ec5f4;
}}
:root[data-theme="dark"]{
  color-scheme:dark;
  --bg:#101317; --panel:#171b21; --line:#2b323b; --line-strong:#3e4753;
  --ink:#ffffff; --ink-2:#bcc3cd; --ink-3:#a7aeb9;
  --s1:#3987e5; --s2:#d95926; --s3:#199e70; --s4:#c98500; --s5:#d55181;
  --s6:#008300; --s7:#9085e9; --s8:#e66767;
  --grid:#232931; --warn:#c98500; --bad:#e66767; --good:#199e70;
  --seq1:#104281;--seq2:#184f95;--seq3:#256abf;--seq4:#2a78d6;--seq5:#5598e7;--seq6:#9ec5f4;
}
*{box-sizing:border-box}
[hidden]{display:none!important}
body{background:var(--bg);color:var(--ink);
 font:14px/1.55 "IBM Plex Sans",ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
 margin:0;padding:0 20px 72px;-webkit-font-smoothing:antialiased}
.wrap{max-width:1180px;margin:0 auto}
header{padding:14px 0 10px;border-bottom:1px solid var(--line)}
.tt{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 14px}
h1{font-family:"IBM Plex Serif",Georgia,serif;font-size:27px;margin:0;
 letter-spacing:-.015em;font-weight:600;text-wrap:balance}
.meta{color:var(--ink-3);font-size:12.5px;margin:0;font-variant-numeric:tabular-nums}
.mb{background:none;border:1px solid var(--line-strong);border-radius:999px;padding:1px 10px;
 font:inherit;font-size:12px;color:var(--ink-2);cursor:pointer}
.mb:hover,.mb[aria-pressed="true"]{border-color:var(--s1);color:var(--s1)}
.mb:focus-visible{outline:2px solid var(--s1);outline-offset:2px}
h2{font-family:"IBM Plex Serif",Georgia,serif;font-size:19px;margin:22px 0 4px;
 letter-spacing:-.01em;font-weight:600;text-wrap:balance}
h2 .n{color:var(--ink-3);font-weight:400;font-size:13px;margin-left:8px}
h2 .en-h{font-family:"IBM Plex Mono",monospace;font-size:12px;color:var(--ink-3);
 text-transform:uppercase;letter-spacing:.1em;font-weight:400;margin-left:9px;
 vertical-align:middle}
.lede{color:var(--ink-2);margin:0 0 14px;font-size:13.5px}
.strip{display:flex;flex-wrap:wrap;gap:2px 16px;margin:8px 0 0;font-size:13px;color:var(--ink-2)}
.cell b{font-family:"IBM Plex Mono",ui-monospace,monospace;font-weight:500;color:var(--ink);
 font-variant-numeric:tabular-nums;margin-right:4px}
.note{border-left:3px solid var(--warn);background:var(--panel);padding:12px 15px;
 border-radius:0 8px 8px 0;margin:18px 0;font-size:13px;color:var(--ink-2)}
.note b{color:var(--ink)}
.note.bad{border-left-color:var(--bad)}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:11px;padding:18px;margin:14px 0}

.cmp{width:100%;border-collapse:collapse;font-size:13px}
.cmp td:first-child{min-width:150px}
.cmp th,.cmp td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
.cmp th{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:var(--ink-3);position:sticky;top:0;background:var(--panel)}
.cmp .c{text-align:center;white-space:nowrap}
.cmp small{display:block;color:var(--ink-3);font-size:11px}
.cmp .mg{font-size:12px;min-width:170px}
.cmp .oui{color:var(--s1);font-size:15px}.cmp .non{color:var(--ink-3)}.cmp .nd{color:var(--ink-3);opacity:.6}
.cmp a.gl{text-decoration:none;color:inherit}
#pas-cf{margin:8px 0}
/* fiche d'un modèle */
.fh .kd{font-size:11px;text-transform:uppercase;letter-spacing:.1em;color:var(--s1)}
.fh h2{margin:2px 0 4px}
.back{margin:10px 0 0;font-size:13px}
.dg{max-width:620px;margin:6px auto}
.ord{display:flex;gap:1px;height:22px}
.ord i{flex:1;min-width:2px;border-radius:1px}
.fp h4{margin:16px 0 6px;font-size:13px}
.fg{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px 22px;margin:0;font-size:13.5px}
.fg>div{min-width:0}.fg>div.w{grid-column:1/-1}
.fg dt{color:var(--ink-3);font-size:11px;text-transform:uppercase;letter-spacing:.05em}
.fg dd{margin:2px 0 0;overflow-wrap:anywhere}
.ft{display:flex;justify-content:space-between;align-items:flex-end;gap:14px;flex-wrap:wrap}
.lks{display:flex;gap:8px;flex-wrap:wrap}
.lb{padding:6px 12px;border:1px solid var(--line);border-radius:99px;font-size:13px;text-decoration:none;background:var(--panel);white-space:nowrap}
.lb:hover{border-color:var(--s1)}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 2px}
.chip{padding:2px 10px;border-radius:99px;background:var(--grid);font-size:12px;color:var(--ink-2)}
.tabs{display:flex;gap:2px;border-bottom:1px solid var(--line);margin-top:10px;flex-wrap:wrap}
.tb{background:none;border:0;border-bottom:2px solid transparent;padding:8px 14px;font:inherit;font-size:13.5px;color:var(--ink-3);cursor:pointer}
.tb[aria-selected=true]{color:var(--ink);border-bottom-color:var(--s1);font-weight:600}
.g2{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:16px;align-items:start}
.g2:has(.fcol:only-child){grid-template-columns:1fr}
@media(max-width:980px){.g2{grid-template-columns:1fr}}
.fcol{min-width:0}
.fp{margin:0;border-top-left-radius:0;border-top-right-radius:0;padding:14px;max-height:calc(100vh - 215px);overflow:auto}
.cols{display:grid;grid-template-columns:minmax(0,340px) minmax(0,1fr);gap:16px;align-items:start;margin-top:12px}
@media(max-width:1250px){.cols{grid-template-columns:1fr}}
.fh .ft{gap:10px 16px}
.fh .chips{margin:0;flex:1}
.fh h2{margin:0;font-size:21px}
.back{margin:6px 0 2px}
.fg{grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:9px 16px}
.dg{max-width:340px;margin:0}
.fp h4{margin:12px 0 5px}
.sr{padding:6px 0;grid-template-columns:minmax(120px,1.1fr) minmax(90px,1fr) minmax(90px,1.2fr);gap:10px}
.sr .nm small{display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden}
.sr .v{font-size:14px}
.sr .v small{font-size:10.5px;line-height:1.25}
.bar{display:flex;height:14px;border-radius:4px;overflow:hidden;background:var(--grid)}
.bar i{display:block;height:100%}
.lg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12px;color:var(--ink-2);margin-top:5px}
.lg i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px;font-style:normal}
.fn{color:var(--ink-3);font-size:12px;margin:8px 0 0}
.sr{display:grid;grid-template-columns:minmax(150px,260px) 1fr minmax(110px,200px);gap:14px;align-items:center;padding:9px 0;border-top:1px solid var(--line)}
.sr:first-of-type{border-top:0}
.sr .nm small,.sr .v small{display:block;color:var(--ink-3);font-size:11px;font-weight:400}
.sr .v{text-align:right;font-variant-numeric:tabular-nums;font-size:15px;font-weight:600}
.pos{position:relative;height:18px}
.pos u{position:absolute;left:0;right:0;top:8px;height:2px;background:var(--grid)}
.pos b{position:absolute;top:4px;width:2px;height:10px;background:var(--line-strong)}
.pos em{position:absolute;top:0;width:10px;height:18px;margin-left:-5px;border-radius:3px;background:var(--s1)}
.ends{display:flex;justify-content:space-between;font-size:10.5px;color:var(--ink-3)}
.nv{margin:0;padding-left:18px;font-size:13px;color:var(--ink-2)}
.res{margin:0;padding-left:18px;line-height:1.7}
.det{margin-top:12px}
@media(max-width:700px){.fh .chips{flex-basis:100%}.fg{grid-template-columns:1fr}.sr{grid-template-columns:1fr}.sr .v{text-align:left}}

nav.tabs{display:flex;width:100%;margin:10px 0 4px;border-bottom:1px solid var(--line)}
nav.tabs button{flex:1 1 0;background:none;border:0;border-bottom:2px solid transparent;
 color:var(--ink-3);padding:9px 6px 8px;font:inherit;cursor:pointer;text-align:center;
 display:flex;flex-direction:column;gap:1px;align-items:center;margin-bottom:-1px}
nav.tabs button .fr{font-size:14px;font-weight:500;letter-spacing:-.01em}
nav.tabs button .en{font-size:10px;text-transform:uppercase;letter-spacing:.1em;
 color:var(--ink-3);font-weight:400}
nav.tabs button:hover{color:var(--ink-2)}
nav.tabs button[aria-selected="true"]{color:var(--ink);border-bottom-color:var(--s1)}
nav.tabs button[aria-selected="true"] .fr{font-weight:600}
nav.tabs button[aria-selected="true"] .en{color:var(--s1)}
nav.tabs button:focus-visible{outline:2px solid var(--s1);outline-offset:-2px;border-radius:4px}
@media(max-width:700px){nav.tabs{display:grid;grid-template-columns:repeat(3,1fr)}nav.tabs button .en{letter-spacing:.03em}}
h3.grp{font-family:"IBM Plex Serif",Georgia,serif;font-size:15.5px;font-weight:600;
 margin:26px 0 3px;letter-spacing:-.01em}
h3.grp .c{color:var(--ink-3);font-weight:400;font-size:12px;font-family:"IBM Plex Sans",sans-serif;
 margin-left:7px}
.layer{border-left:3px solid var(--s1);padding:3px 0 3px 15px;margin:6px 0 4px;
 color:var(--ink-2);font-size:13.5px;line-height:1.5}
.ctrl{display:flex;flex-wrap:wrap;gap:9px;align-items:center;margin-bottom:16px}
/* Rangée des vues : collée à la rangée des filtres qu'elle commande. */
.ctrl:has(>.seg){margin-bottom:13px}
label.f{display:flex;flex-direction:column;gap:4px;font-size:11px;color:var(--ink-3);
 text-transform:uppercase;letter-spacing:.05em}
select{background:var(--bg);color:var(--ink);border:1px solid var(--line-strong);
 border-radius:7px;padding:6px 9px;font:inherit;font-size:13px;min-width:150px;cursor:pointer}
select:focus-visible{outline:2px solid var(--s1);outline-offset:1px}
/* Liste déroulante maison : le menu natif s'ouvre où le navigateur décide,
   sans hauteur maximale et parfois vers le haut. Ici il s'ouvre toujours vers
   le bas et défile au-delà de six options. */
.cb{position:relative}
.cb>select{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none}
.cb-b{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;
 background:var(--bg);color:var(--ink);border:1px solid var(--line-strong);border-radius:7px;
 padding:6px 9px;font:inherit;font-size:13px;min-width:150px;cursor:pointer;
 text-align:left;white-space:nowrap}
.cb-b::after{content:"";flex:none;width:0;height:0;margin-top:2px;
 border:4px solid transparent;border-top-color:var(--ink-3)}
.cb-b:hover{border-color:var(--s1)}
.cb-b:focus-visible{outline:2px solid var(--s1);outline-offset:1px}
.cb[data-open] .cb-b{border-color:var(--s1)}
.cb[data-open] .cb-b::after{transform:rotate(180deg);margin-top:-2px}
.cb-l{position:absolute;top:calc(100% + 4px);left:0;min-width:100%;z-index:40;
 background:var(--panel);border:1px solid var(--line-strong);border-radius:8px;padding:4px;
 box-shadow:0 12px 28px rgba(0,0,0,.22);
 max-height:186px;overflow-y:auto;overscroll-behavior:contain}
.cb-o{display:block;width:100%;background:none;border:0;border-radius:5px;
 padding:6px 9px;font:inherit;font-size:13px;color:var(--ink-2);
 cursor:pointer;text-align:left;white-space:nowrap}
.cb-o:hover,.cb-o[data-act]{background:var(--grid);color:var(--ink)}
.cb-o[aria-selected="true"]{color:var(--ink);font-weight:600}
.seg{display:flex;gap:7px;flex-wrap:wrap;background:none;border:0;padding:0}
#har-cat,#pas-cat,#met-cat,#llm-cat{margin:18px 0 10px}
.seg button[hidden],#vuewrap[hidden],[hidden]{display:none!important}
#vuewrap{margin:12px 0 4px;padding-top:12px;border-top:1px solid var(--line)}
.bpub{font-size:12.5px;color:var(--ink-2);margin:0 0 8px}
.bpub b{color:var(--ink)}
.frow{display:flex;flex-wrap:wrap;align-items:center;gap:7px;margin:14px 0 4px}
.frow .seg{margin:0!important}
.fsep{width:1px;height:20px;background:var(--line-strong)}
.props{margin:0}
.props button::before{content:"＋ ";opacity:.6}
.props button[aria-pressed="true"]::before{content:"✓ "}
.glo{font-size:11.5px;color:var(--ink-3);margin:2px 0 8px;max-width:none}
.glo b{color:var(--ink-2);font-weight:600}
.mes{font-size:12px;margin-top:8px;color:var(--ink-2)}
.mes a{cursor:pointer}
.seg button{background:var(--panel);border:1px solid var(--line-strong);border-radius:999px;
 color:var(--ink-2);padding:7px 15px;font:inherit;font-size:13px;cursor:pointer;
 white-space:nowrap;transition:border-color .12s,color .12s}
.seg button:hover{border-color:var(--s1);color:var(--ink)}
.seg button[aria-pressed="true"]{background:var(--s1);border-color:var(--s1);color:#fff}
.seg button:focus-visible{outline:2px solid var(--s1);outline-offset:2px}
.seg button:disabled{opacity:.4;cursor:not-allowed;border-style:dashed}
.seg button:disabled:hover{border-color:var(--line-strong);color:var(--ink-2)}
.chart{width:100%;overflow-x:auto}
svg{display:block;max-width:100%;height:auto;font:inherit}
/* Sur téléphone, un graphique réduit à la largeur de l'écran a des libellés de 4 px :
   on garde une largeur lisible et on fait glisser. */
@media(max-width:700px){.chart>svg:not(.etroit){max-width:none;width:760px}}
.gl{stroke:var(--grid);stroke-width:1}
.ax{fill:var(--ink-3);font-size:11px;font-family:"IBM Plex Mono",ui-monospace,monospace}
.lbl{fill:var(--ink);font-size:11.5px}
.val{fill:var(--ink-2);font-size:11px;font-family:"IBM Plex Mono",ui-monospace,monospace;
 font-variant-numeric:tabular-nums}
.bar{rx:4}
.tip{position:fixed;pointer-events:none;z-index:60;background:var(--panel);
 border:1px solid var(--line-strong);border-radius:8px;padding:9px 11px;font-size:12px;
 box-shadow:0 8px 26px rgba(0,0,0,.17);max-width:310px;opacity:0;transition:opacity .1s}
.tip b{display:block;margin-bottom:3px}
.tip i{color:var(--ink-3);font-style:normal;display:block;margin-top:4px;font-size:11px}
table{border-collapse:collapse;width:100%;font-size:12.5px;margin-top:6px}
th,td{text-align:left;padding:6px 10px;border-bottom:1px solid var(--line)}
th{color:var(--ink-3);font-weight:500;font-size:11px;text-transform:uppercase;letter-spacing:.05em;
 position:sticky;top:0;background:var(--panel)}
/* En-tête et valeur d'une colonne chiffrée partagent le même axe : centrés
   tous les deux, le titre tombe au-dessus de ses chiffres. */
th.n,td.n{text-align:center}
/* Unité sous l'intitulé : sans elle, « Entrée 2 » et « Fenêtre 1 M » se lisaient
   comme deux grandeurs de même nature. */
th .u{display:block;font-weight:400;font-size:9.5px;letter-spacing:.02em;
 text-transform:none;color:var(--ink-3);margin-top:1px}
td.n{font-family:"IBM Plex Mono",ui-monospace,monospace;
 font-variant-numeric:tabular-nums}
.tw{max-height:420px;overflow:auto;border:1px solid var(--line);border-radius:9px}
details{margin-top:12px}
summary{cursor:pointer;color:var(--ink-2);font-size:13px;padding:5px 0}
summary:focus-visible{outline:2px solid var(--s1);outline-offset:2px}
.tag{display:inline-block;padding:1px 7px;border-radius:99px;font-size:10.5px;
 border:1px solid var(--line-strong);color:var(--ink-2);white-space:nowrap}
.tag.ref{border-color:var(--s1);color:var(--s1)}
.bl{display:grid;grid-template-columns:repeat(auto-fit,minmax(268px,1fr));gap:11px;margin-top:12px}
.bc{border:1px solid var(--line);border-radius:9px;padding:13px 15px;background:var(--panel)}
.bc h3{margin:0 0 3px;font-size:13.5px;font-weight:600}
.bc p{margin:5px 0 0;font-size:12.5px;color:var(--ink-2)}
.bg{grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr))}
.olg{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:12px;color:var(--ink-2);margin:4px 0 10px}
.olg span{display:inline-flex;align-items:center;gap:6px}
.ob{display:inline-block;width:22px;height:10px;border-radius:2px}
.p-officiel{background:var(--s1)}
.p-editeur{background:repeating-linear-gradient(135deg,var(--s1) 0 3px,transparent 3px 6px);
 box-shadow:inset 0 0 0 1px var(--s1)}
.p-tiers{background:transparent;box-shadow:inset 0 0 0 1.5px var(--s1)}
.jp{color:var(--warn);font-weight:600}
.orow{display:grid;grid-template-columns:minmax(150px,260px) 1fr 54px;gap:10px;align-items:center;
 padding:3px 0;font-size:12.5px}
.orow .nm{overflow-wrap:anywhere}
.orow .nm small{color:var(--ink-3);display:block;font-size:11px}
.orow .tr{height:12px;background:var(--grid);border-radius:2px;position:relative}
.orow .tr .ob{position:absolute;inset:0 auto 0 0;height:auto;width:auto}
.orow .v{font-family:"IBM Plex Mono",ui-monospace,monospace;font-variant-numeric:tabular-nums;text-align:right}
.orow.gen{color:var(--ink-3)}
.orow.gen .ob{filter:grayscale(1);opacity:.6}
.lc{display:inline-block;padding:0 6px;border-radius:99px;font-size:10.5px;border:1px solid;white-space:nowrap}
.lc-libre{color:var(--good);border-color:var(--good)}
.lc-conditions{color:var(--warn);border-color:var(--warn)}
.lc-non_commercial,.lc-non_declaree,.lc-exclue_ue{color:var(--bad);border-color:var(--bad)}
.lc-proprietaire{color:var(--ink-2);border-color:var(--line-strong)}
.lc-inconnue{color:var(--ink-3);border-color:var(--line-strong);border-style:dashed}
.ot{max-height:none}
.ot td{vertical-align:top}
.ot td small{display:block;color:var(--ink-3);font-size:11px;margin-top:2px}
#ocr-cat,#dm-cat,#slm-cat{margin:18px 0 10px}
.rg{display:flex;align-items:center;gap:8px}
.rg input{accent-color:var(--s1);width:150px}
.rg output{font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:12px;color:var(--ink-2);min-width:64px}
.cvt{max-height:none}
.cvt th,.cvt td{padding:2px;border:0;text-align:center}
.cvt th.b{writing-mode:vertical-rl;transform:rotate(180deg);height:92px;font-size:10.5px;text-transform:none;
 letter-spacing:0;vertical-align:bottom;padding:4px 2px}
.cvt td.m{text-align:left;white-space:nowrap;padding:2px 10px 2px 4px;font-size:12px}
.cvt td.m small{color:var(--ink-3);margin-left:6px;font-size:11px}
.cvt tr.fam td{text-align:left;font-weight:600;font-size:11.5px;padding:9px 4px 2px;color:var(--ink-2)}
.cvt .c{display:block;width:40px;height:21px;line-height:21px;border-radius:4px;font-size:10px;
 font-variant-numeric:tabular-nums;color:var(--ink)}
.cvt .c.hi{color:#fff}
.cvt .c.ed{background-image:repeating-linear-gradient(135deg,rgba(255,255,255,.4) 0 2px,transparent 2px 5px)}
.cvt .c.vide{border:1px dashed var(--line)}
.orow .tr .ci{position:absolute;top:50%;height:2px;margin-top:-1px;background:var(--ink)}
.orow .tr .ci::before,.orow .tr .ci::after{content:"";position:absolute;top:-4px;height:10px;width:2px;background:var(--ink)}
.orow .tr .ci::before{left:0}.orow .tr .ci::after{right:0}
#dfl{margin:0 0 10px}
.orow .rk{font-family:"IBM Plex Mono",ui-monospace,monospace;color:var(--ink-3);font-size:11px;margin-right:5px}
.orow.alt{background:color-mix(in srgb,var(--grid) 55%,transparent)}
#ofl{margin:0 0 10px}
@media(max-width:600px){.orow{grid-template-columns:minmax(110px,40%) 1fr 46px}}
.bgh{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 16px}
.bg summary{list-style:none;color:inherit;font-size:inherit;padding:0}
.bg summary::-webkit-details-marker{display:none}
.bg summary .mo{color:var(--ink-3);font-size:11.5px;margin-top:6px;display:block}
.bg details[open] summary .mo{display:none}
.bg .fam{font-weight:600;color:var(--ink)}
.bg .bc.on{border-color:var(--s1);box-shadow:0 0 0 1px var(--s1)}
.bg dt{margin-top:9px;font-size:11px;letter-spacing:.04em;text-transform:uppercase;color:var(--ink-3)}
.bg dd{margin:2px 0 0;font-size:12.5px;color:var(--ink-2)}
.bg .au{color:var(--ink-3);font-size:11.5px}
.bc .cv{color:var(--warn);font-size:12px;margin-top:7px;display:block}
footer{margin-top:52px;padding-top:18px;border-top:1px solid var(--line);
 color:var(--ink-3);font-size:12px}
a{color:var(--s1)}
.empty{padding:40px 20px;text-align:center;color:var(--ink-3);font-size:13px;
 border:1px dashed var(--line-strong);border-radius:9px}
.empty p{max-width:62ch;margin:0 auto;line-height:1.6}
.empty p+p{margin-top:10px;color:var(--ink-2)}
/* Changer d'onglet ramène le bandeau en tête de fenêtre. Encore faut-il que la
   page soit assez haute pour défiler jusque-là : sur une section courte —
   Méthode fait 400 px — le défilement s'arrêtait à mi-course et l'onglet
   sélectionné restait hors de vue. */
section[role="tabpanel"]{min-height:calc(100vh - 200px)}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
@media(max-width:640px){.ctrl{flex-direction:column;align-items:stretch}
 select,.cb,.cb-b{width:100%}}
</style>

<div class="wrap">
<header>
  <div class="tt"><h1>Modèles et harnais de développement IA</h1>
  <p class="meta" id="meta"></p>
  <button class="mb" id="metb" type="button" aria-pressed="false">Méthodologie</button></div>
  <div class="strip" id="strip"></div>
</header>

<nav class="tabs" id="nav" role="tablist" aria-label="Sections">
  <button data-s="mesures" role="tab" aria-selected="true">
    <span class="fr">LLM</span><span class="en">models</span></button>
  <button data-s="harnais" role="tab" aria-selected="false">
    <span class="fr">Harnais</span><span class="en">harness</span></button>
  <button data-s="passerelles" role="tab" aria-selected="false">
    <span class="fr">Passerelles</span><span class="en">gateways</span></button>
  <button data-s="ocr" role="tab" aria-selected="false">
    <span class="fr">OCR</span><span class="en">documents</span></button>
  <button data-s="dm" role="tab" aria-selected="false">
    <span class="fr">Décision</span><span class="en">decision models</span></button>
  <button data-s="slm" role="tab" aria-selected="false">
    <span class="fr">SLM</span><span class="en">small models</span></button>
</nav>

<div id="alerts"></div>

<section id="s-mesures" role="tabpanel">
  <h2>Modèles de langage <span class="en-h">LLM</span></h2>
  <p class="layer"><b>Les modèles de fondation</b> qui écrivent le code : leur performance
  mesurée sur des benchmarks, leur tarif d'API et les forfaits qui y donnent accès.</p>
  <div class="seg" id="llm-cat" role="group" aria-label="Sous-sections LLM">
    <button data-l="rank" aria-pressed="true">Classement</button>
    <button data-l="api" aria-pressed="false">Tarifs API</button>
    <button data-l="cover" aria-pressed="false">Couverture</button>
    <button data-l="plans" aria-pressed="false">Forfaits</button>
    <button data-l="bench" aria-pressed="false">Benchmarks</button>
  </div>
  <p class="lede" id="l-lede">Les barres d'erreur affichent l'intervalle de confiance à 95 % : quand deux
  barres se chevauchent, l'écart n'est <b>pas</b> significatif et les deux modèles sont à
  égalité. Chaque point renvoie à sa source et à la date de sa mesure.</p>

  <div class="panel" id="l-panel">
    <div class="ctrl">
      <label class="f">Benchmark<select id="bench"></select></label>
      <label class="f">Fournisseur / provider<select id="lab"><option value="">Tous</option></select></label>
      <label class="f">Licence<select id="llic">
        <option value="">Toutes</option><option value="ouvert">Poids ouverts</option>
        <option value="ferme">Poids fermés</option></select></label>
      <label class="f">Effort / reasoning<select id="eff">
        <option value="">Tous</option><option value="low">low</option>
        <option value="medium">medium</option><option value="high">high</option>
        <option value="xhigh">xhigh</option><option value="max">max</option></select></label>
      <label class="f" id="budwrap" hidden>Budget max / tâche<select id="bud">
        <option value="0.25">0,25 $</option><option value="0.5">0,50 $</option>
        <option value="1">1 $</option><option value="2" selected>2 $</option>
        <option value="5">5 $</option><option value="10">10 $</option>
        <option value="25">25 $</option></select></label>
      <label class="f">Affichage<select id="top">
        <option value="10">10 premiers</option><option value="20" selected>20 premiers</option>
        <option value="0">Tout</option></select></label>
    </div>
    <div id="vuewrap">
      <p class="bpub" id="bpub"></p>
      <div class="seg" id="kind" role="group" aria-label="Vue du benchmark">
        <button data-k="rank" aria-pressed="true">Score</button>
        <button data-k="frontier" aria-pressed="false">Coût × performance</button>
        <button data-k="budget" aria-pressed="false">Sous contrainte de budget</button>
        <button data-k="harness" aria-pressed="false">Effet du harnais</button>
        <button data-k="time" aria-pressed="false">Progression</button>
      </div>
    </div>
    <p class="olg">Toutes les mesures viennent d'Epoch AI ou d'un classement public qu'il reprend
      (tbench.ai pour Terminal-Bench) : aucun chiffre publié par l'éditeur du modèle. La couleur identifie
      le fournisseur ; le détail de provenance est au survol.</p>
    <div class="chart" id="chart"></div>
    <div id="caveat"></div>
    <details><summary>Voir les données sous forme de tableau</summary>
      <div class="tw"><table id="tbl"></table></div>
    </details>
  </div>

  <div id="l-api" hidden>
    <p class="layer">Coût d'accès à l'API, au million de jetons. Seuls figurent les tarifs relevés
    sur la page officielle du fournisseur <i>(provider)</i>. Un modèle absent de cette liste n'est
    pas gratuit : son tarif n'a simplement pas encore été vérifié.</p>
    <div id="mod"></div>
  </div>

  <div id="l-bench">
  <div class="bgh"><h2>Que mesure chaque benchmark ?</h2>
    <div class="seg" id="bgv" role="group" aria-label="Longueur des fiches">
      <button data-v="0" aria-pressed="true">Version courte</button>
      <button data-v="1" aria-pressed="false">Version longue</button></div></div>
  <p class="lede">Aucun benchmark ne résume un modèle : chacun teste une compétence précise.
  Pour choisir un modèle qui code, regardez d'abord ceux qui mettent un agent au travail sur du
  vrai code ; les autres renseignent sur le raisonnement ou le travail de bureau. Le benchmark
  sélectionné dans le classement est encadré ; cliquez sur une fiche pour la déplier.</p>
  <div class="bl bg" id="bgl"></div>
  <details><summary id="rj">Benchmarks écartés</summary><div class="bl" id="rlist"></div></details>
  </div>
</section>


<section id="s-harnais" role="tabpanel" hidden>
  <h2>Harnais <span class="en-h">harness</span></h2>
  <p class="layer"><b>Couche 1 — l'interface développeur.</b> Le <b>harnais</b> est le logiciel
  avec lequel on code et qui pilote le modèle : il lit le dépôt, construit le contexte, décide
  quels outils appeler et enchaîne les étapes. Un score dépend donc du couple modèle et harnais.
  <span id="har-ecart"></span></p>
  <div class="frow"><div class="seg" id="har-cat" role="group" aria-label="Catégories de harnais"></div>
  <span class="fsep" aria-hidden="true"></span>
  <div class="seg props" id="har-prop" role="group" aria-label="Filtrer par propriété"></div></div>
  <p class="glo"><b>BYOK</b> = votre propre clé d'API · <b>MCP</b> = outils externes branchables ·
  <b>Modèles locaux</b> = modèle sur votre machine</p>
  <div id="har"></div>
  <details><summary id="har-ej">Outils écartés</summary><div class="bl" id="har-el"></div></details>
</section>

<section id="s-passerelles" role="tabpanel" hidden>
  <h2>Passerelles <span class="en-h">gateways</span></h2>
  <p class="layer"><b>Couche 2 — le routage et le service.</b> Une <b>passerelle</b> n'écrit
  jamais de code : c'est le tuyau entre le harnais et le modèle. Elle prend la requête du
  harnais et la route, soit vers plusieurs laboratoires derrière une clé d'API unique
  <i>(agrégateur)</i>, soit vers un modèle tournant sur votre propre machine
  <i>(serveur local)</i>. Changer de passerelle ne change pas la qualité du code produit :
  cela change le prix, la latence et qui voit vos données.</p>
  <div class="seg" id="pas-vue" role="group" aria-label="Vue">
    <button data-v="cmp" aria-pressed="true">Comparatif</button>
    <button data-v="cartes" aria-pressed="false">Fiches</button></div>
  <div id="pas-cmp"></div>
  <div class="frow" id="pas-filtres" hidden><div class="seg" id="pas-cat" role="group" aria-label="Catégories de passerelles"></div>
  <span class="fsep" aria-hidden="true"></span>
  <div class="seg props" id="pas-prop" role="group" aria-label="Filtrer par propriété"></div></div>
  <p class="glo"><b>BYOK</b> = votre propre clé d'API · <b>MCP</b> = outils externes branchables ·
  <b>Modèles locaux</b> = modèle sur votre machine</p>
  <div id="pas" hidden></div>
  <details><summary id="pas-ej">Outils écartés</summary><div class="bl" id="pas-el"></div></details>
</section>

<section id="s-ocr" role="tabpanel" hidden>
  <h2>OCR et lecture de documents <span class="en-h">document parsing</span></h2>
  <p class="layer">Transformer des PDF, des scans et des photos en texte exploitable. Trois familles à ne
  pas confondre : les <b>moteurs OCR classiques</b> lisent les caractères ligne par ligne ; les
  <b>modèles de lecture de documents</b> prennent une page et rendent du Markdown structuré ; les
  <b>chaînes de conversion</b> (Docling, Marker, MinerU) orchestrent mise en page, tableaux et formules,
  et confient la lecture des caractères à un moteur ou à un modèle, comme un harnais pilote un modèle.
  Ne figurent que des outils qu'on peut faire tourner soi-même, plus Mistral OCR, service payant, pour
  comparaison.</p>
  <div class="seg" id="ocr-cat" role="group" aria-label="Sous-sections OCR">
    <button data-o="rank" aria-pressed="true">Classement</button>
    <button data-o="cover" aria-pressed="false">Couverture</button>
    <button data-o="modele" aria-pressed="false">Modèles</button>
    <button data-o="moteur" aria-pressed="false">Moteurs classiques</button>
    <button data-o="chaine" aria-pressed="false">Chaînes de conversion</button>
    <button data-o="bench" aria-pressed="false">Benchmarks</button>
  </div>

  <div id="o-rank">
    <div class="panel">
      <div class="ctrl">
        <label class="f">Benchmark<select id="obench"></select></label>
        <label class="f">Taille maximale<span class="rg"><input type="range" id="otai" min="0" step="1" data-tout="1"
          aria-label="Taille maximale en milliards de paramètres"><output></output></span></label>
        <label class="f">Licence<select id="olic">
          <option value="">Toutes</option><option value="libre">Libres seulement</option>
          <option value="gratuit">Gratuites (libres ou sous conditions)</option></select></label>
        <label class="f">Modèles généralistes<select id="ogen">
          <option value="1">Affichés (référence)</option><option value="0">Masqués</option></select></label>
        <label class="f">Affichage<select id="otop">
          <option value="10">10 premiers</option><option value="20" selected>20 premiers</option>
          <option value="0">Tout</option></select></label>
      </div>
      <p class="olg"><span><i class="ob p-officiel"></i>mesuré par l'auteur du benchmark</span>
        <span><i class="ob p-tiers"></i>mesuré par un tiers</span>
        <span><i class="ob p-editeur"></i>publié par l'éditeur du modèle</span>
        <span><b class="jp">⚖</b> auteur du benchmark classant son propre modèle</span></p>
      <div id="obars"></div>
      <div id="onote"></div>
    </div>
  </div>
  <div id="o-bench" hidden>
    <div class="bgh"><h2>Que mesure chaque benchmark ?</h2>
      <div class="seg" id="ogv" role="group" aria-label="Longueur des fiches">
        <button data-v="0" aria-pressed="true">Version courte</button>
        <button data-v="1" aria-pressed="false">Version longue</button></div></div>
    <div class="bl bg" id="ogl"></div>
    <details><summary id="orj">Benchmarks écartés</summary><div class="bl" id="orlist"></div></details>
  </div>
  <div id="o-cover" hidden>
    <p class="lede">Une ligne par modèle, une colonne par benchmark. Plus la case est foncée, meilleur est
    le score parmi les modèles mesurés sur ce benchmark ; une case hachurée est un chiffre publié par l'éditeur ;
    une case en pointillés veut dire qu'aucun score n'est publié.</p>
    <div class="ctrl"><label class="f">Outils<select id="ocmin">
      <option value="1" selected>Au moins 1 score</option><option value="0">Tous, même sans score</option></select></label></div>
    <div class="tw cvt"><table id="ocov"></table></div>
  </div>
  <div id="o-modele" hidden>
    <div class="seg" id="ofl" role="group" aria-label="Filtre de licence"></div>
    <div class="tw ot"><table id="otm"></table></div>
  </div>
  <div id="o-moteur" hidden><div class="tw ot"><table id="otd"></table></div></div>
  <div id="o-chaine" hidden>
    <div class="note"><b>Docling est-il un OCR ?</b> Non. Docling lit lui-même la couche texte des PDF,
    analyse la mise en page avec son propre modèle, reconstruit les tableaux et exporte en Markdown ou
    JSON. La reconnaissance des caractères, il la confie à un moteur installé à part, choisi
    automatiquement : OcrMac sur macOS, Nemotron OCR sous Linux avec GPU, sinon RapidOCR, puis EasyOCR ;
    Tesseract n'est jamais choisi d'office. Il peut aussi confier la page entière à un modèle comme
    Granite-Docling. Sous Linux sans GPU, RapidOCR charge par défaut le modèle chinois : pour du
    français, passer <code>lang=['french']</code>.</div>
    <div class="tw ot"><table id="otc"></table></div>
  </div>
  <details><summary id="oej">Outils écartés</summary><div class="bl" id="oelist"></div></details>
</section>

<section id="s-dm" role="tabpanel" hidden>
  <h2>Modèles de décision <span class="en-h">decision models</span></h2>
  <p class="layer">Des modèles qui ne rédigent pas : on leur donne une situation (texte, JSON, parfois
  une image) et des questions typées — une option parmi plusieurs, oui ou non, une note — et ils
  rendent une probabilité pour chaque réponse, en une seule passe. Plus rapides et moins chers qu'un
  LLM pour classer, router, filtrer ou valider. La famille est née en septembre 2026 avec Jev, de TypeSafe AI :
  « modèle de décision » désigne ce format d'usage, pas une architecture — la plupart sont des LLM ouverts
  (Qwen, Gemma) réentraînés pour lui, d'où leur taille. Les trois classements existants sont bâtis sur ce format,
  par des auteurs indépendants de TypeSafe ; ils définissent donc la catégorie à l'image de Jev.</p>
  <div class="seg" id="dm-cat" role="group" aria-label="Sous-sections Décision">
    <button data-d="rank" aria-pressed="true">Classement</button>
    <button data-d="cover" aria-pressed="false">Couverture</button>
    <button data-d="modele" aria-pressed="false">Modèles</button>
    <button data-d="bench" aria-pressed="false">Benchmarks</button>
  </div>
  <div id="d-rank">
    <div class="panel">
      <div class="ctrl">
        <label class="f">Benchmark<select id="dbench"></select></label>
        <label class="f">Score<select id="dvue"></select></label>
        <label class="f">Taille maximale<span class="rg"><input type="range" id="dtai" min="0" step="1" data-tout="1"
          aria-label="Taille maximale en milliards de paramètres"><output></output></span></label>
        <label class="f">Licence<select id="dlic">
          <option value="">Toutes</option><option value="ouvert">Poids ouverts</option>
          <option value="libre">Libres seulement</option></select></label>
        <label class="f">Affichage<select id="dtop">
          <option value="10">10 premiers</option><option value="20" selected>20 premiers</option>
          <option value="fiche">Modèles présentés</option><option value="0">Tout</option></select></label>
        <label class="f">LLM généralistes<select id="dgen">
          <option value="1">Affichés (référence)</option><option value="0">Masqués</option></select></label>
      </div>
      <p class="olg"><span><i class="ob p-officiel"></i>mesuré par l'auteur du benchmark</span>
        <span>en gris : LLM généraliste ajouté pour comparaison</span></p>
      <div id="dbars"></div>
      <div id="dnote"></div>
    </div>
  </div>
  <div id="d-cover" hidden>
    <p class="lede">Une ligne par modèle, une colonne par benchmark. Plus la case est foncée, meilleur est
    le score parmi les modèles mesurés sur ce benchmark ; une case hachurée est un chiffre publié par l'éditeur ;
    une case en pointillés veut dire qu'aucun score n'est publié.</p>
    <p class="lede">Les modèles présentés (fiches), chacun avec la meilleure de ses tailles ; les domaines
    sont les sous-scores du Jev Decision Index.</p>
    <div class="tw cvt"><table id="dcov"></table></div>
  </div>
  <div id="d-modele" hidden>
    <div class="seg" id="dfl" role="group" aria-label="Filtre de licence"></div>
    <div class="tw ot"><table id="dtm"></table></div>
  </div>
  <div id="d-bench" hidden>
    <div class="bgh"><h2>Que mesure chaque benchmark ?</h2>
      <div class="seg" id="dgv" role="group" aria-label="Longueur des fiches">
        <button data-v="0" aria-pressed="true">Version courte</button>
        <button data-v="1" aria-pressed="false">Version longue</button></div></div>
    <div class="bl bg" id="dgl"></div>
    <details><summary id="drj">Benchmarks écartés</summary><div class="bl" id="drlist"></div></details>
  </div>
  <details><summary id="dej">Modèles écartés</summary><div class="bl" id="delist"></div></details>
</section>

<section id="s-slm" role="tabpanel" hidden>
  <h2>Petits modèles ouverts <span class="en-h">SLM</span></h2>
  <p class="layer">Les modèles à poids ouverts de <b>35 milliards de paramètres ou moins</b>, sortis depuis
  moins de 18 mois, qu'on peut
  faire tourner sur ses propres serveurs. Un modèle <b>MoE</b> (mixture of experts) n'active qu'une partie
  de ses paramètres à chaque mot : il répond aussi vite qu'un petit modèle, mais tous ses poids doivent
  tenir en mémoire. Un modèle <b>hybride</b> remplace une partie de l'attention par des couches plus
  légères (Mamba, attention linéaire) pour mieux tenir les longs contextes. Le seuil porte sur la
  taille annoncée par l'éditeur ; le compte exact des poids, affiché, peut la dépasser de moins d'un
  milliard (encodeur d'images, embeddings).</p>
  <div class="seg" id="slm-cat" role="group" aria-label="Sous-sections SLM">
    <button data-p="rank" aria-pressed="true">Classement</button>
    <button data-p="cover" aria-pressed="false">Couverture</button>
    <button data-p="modele" aria-pressed="false">Modèles</button>
    <button data-p="bench" aria-pressed="false">Benchmarks</button>
  </div>
  <div id="p-rank">
    <div class="panel">
      <div class="ctrl">
        <label class="f">Benchmark<select id="pbench"></select></label>
        <label class="f">Taille maximale<span class="rg"><input type="range" id="ptai" min="0" max="4" step="1" value="4"
          aria-label="Taille maximale en milliards de paramètres"><output id="ptaio"></output></span></label>
        <label class="f">Architecture<select id="parch">
          <option value="">Toutes</option><option value="dense">Dense</option>
          <option value="moe">MoE</option><option value="hybride">Hybride</option></select></label>
        <label class="f">Licence<select id="plic">
          <option value="">Toutes</option><option value="libre">Libres seulement</option></select></label>
        <label class="f">Affichage<select id="ptop">
          <option value="10">10 premiers</option><option value="20" selected>20 premiers</option>
          <option value="0">Tout</option></select></label>
      </div>
      <p class="olg"><span><i class="ob p-officiel"></i>mesuré par l'auteur du benchmark</span>
        <span><i class="ob p-tiers"></i>mesuré par un tiers</span>
        <span><i class="ob p-editeur"></i>publié par l'éditeur du modèle (fiche Hugging Face)</span></p>
      <div id="pbars"></div>
      <div id="pnote"></div>
    </div>
  </div>
  <div id="p-cover" hidden>
    <p class="lede">Une ligne par modèle, groupée par famille ; une colonne par benchmark. Plus la case
    est foncée, meilleur est le score parmi les modèles mesurés sur ce benchmark ; une case hachurée est un
    chiffre publié par l'éditeur, une case pleine une mesure tierce ; une case en pointillés veut dire
    qu'aucun score n'est publié — le trou compte autant que le chiffre.</p>
    <div class="ctrl">
      <label class="f">Taille maximale<span class="rg"><input type="range" id="ctai" min="0" step="1"
        aria-label="Taille maximale en milliards de paramètres"><output></output></span></label>
      <label class="f">Modèles<select id="cmin">
        <option value="2" selected>Au moins 2 scores</option><option value="1">Au moins 1 score</option>
        <option value="0">Tous, même sans score</option></select></label>
    </div>
    <div class="tw cvt"><table id="pcov"></table></div>
  </div>
  <div id="p-modele" hidden>
    <div class="ctrl">
      <label class="f">Famille<select id="mfam"></select></label>
      <label class="f">Taille maximale<span class="rg"><input type="range" id="mtai" min="0" max="4" step="1" value="4"
        aria-label="Taille maximale en milliards de paramètres"><output id="mtaio"></output></span></label>
      <label class="f">Architecture<select id="march">
        <option value="">Toutes</option><option value="dense">Dense</option>
        <option value="moe">MoE</option><option value="hybride">Hybride</option></select></label>
      <label class="f">Licence<select id="mlic"></select></label>
    </div>
    <div class="tw ot"><table id="ptm"></table></div>
  </div>
  <div id="p-bench" hidden>
    <div class="bgh"><h2>Que mesure chaque benchmark ?</h2>
      <div class="seg" id="pgv" role="group" aria-label="Longueur des fiches">
        <button data-v="0" aria-pressed="true">Version courte</button>
        <button data-v="1" aria-pressed="false">Version longue</button></div></div>
    <div class="bl bg" id="pgl"></div>
    <details><summary id="prj">Sources écartées</summary><div class="bl" id="prlist"></div></details>
  </div>
</section>

<section id="s-fiche" role="tabpanel" hidden></section>

<section id="s-methode" role="tabpanel" hidden>
  <h2>Méthodologie</h2>
  <div class="seg" id="met-cat" role="group" aria-label="Sous-sections">
    <button data-m="regles" aria-pressed="true">Les six règles</button>
    <button data-m="etat" aria-pressed="false">État du référentiel</button>
  </div>

  <div id="m-regles">
    <p class="layer">Ce que ce référentiel s'autorise à affirmer, et ce qu'il refuse.</p>
    <div class="bl" id="meth"></div>
  </div>

  <div id="m-etat" hidden>
    <p class="layer">Ce que la vérification couvre à ce jour, et ce qu'elle ne couvre pas encore.</p>
    <div id="alerts"></div>
  </div>
</section>

<footer id="foot"></footer>
</div>
<div class="tip" id="tip" role="status"></div>

<script id="payload" type="application/json">__DATA__</script>
<script>
const D=JSON.parse(document.getElementById('payload').textContent);
let CUR='mesures',FROM='mesures',SCR=0,INIT=true;
const $=s=>document.querySelector(s), tip=$('#tip');
// ── listes déroulantes ─────────────────────────────────────────────────────
// Le menu d'un <select> natif est dessiné par le navigateur : ni sa hauteur ni
// son sens d'ouverture ne sont adressables. Sur une page où certains menus
// comptent vingt entrées, il s'ouvrait vers le haut ou vers le bas selon la
// place, sans jamais défiler. On l'habille donc d'un combobox — le <select>
// reste dans le document et garde la valeur : tout le reste du code continue
// de le lire et d'écouter son événement `change`.
const jauge=document.createElement('canvas').getContext('2d');
function habiller(sel){
  if(!sel||sel.dataset.cb)return;
  sel.dataset.cb='1';
  const cb=document.createElement('div');cb.className='cb';
  sel.parentElement.insertBefore(cb,sel);cb.append(sel);
  const btn=document.createElement('button');
  btn.type='button';btn.className='cb-b';
  btn.setAttribute('role','combobox');
  btn.setAttribute('aria-haspopup','listbox');
  btn.setAttribute('aria-expanded','false');
  const nom=document.createElement('span');btn.append(nom);
  const list=document.createElement('div');
  list.className='cb-l';list.setAttribute('role','listbox');list.hidden=true;
  list.id='cbl-'+sel.id;btn.setAttribute('aria-controls',list.id);
  cb.append(btn,list);
  let actif=-1;

  const libelle=()=>{nom.textContent=sel.options[sel.selectedIndex]?.textContent||'';};
  // Largeur calée sur l'option la plus longue : sans cela le bouton change de
  // taille à chaque sélection et fait sauter toute la rangée.
  const caler=()=>{
    jauge.font=getComputedStyle(btn).font||'13px sans-serif';
    const w=Math.max(0,...[...sel.options].map(o=>jauge.measureText(o.textContent).width));
    btn.style.minWidth=Math.min(320,Math.ceil(w)+48)+'px';
  };
  const peupler=()=>{
    list.textContent='';
    [...sel.options].forEach((o,i)=>{
      const b=document.createElement('button');
      b.type='button';b.className='cb-o';b.textContent=o.textContent;b.hidden=o.hidden;
      b.setAttribute('role','option');
      b.setAttribute('aria-selected',String(i===sel.selectedIndex));
      b.addEventListener('click',()=>choisir(i));
      list.append(b);});
    libelle();caler();
  };
  const marquer=()=>[...list.children].forEach((c,i)=>{
    if(i===actif){c.setAttribute('data-act','');c.scrollIntoView({block:'nearest'});}
    else c.removeAttribute('data-act');});
  const ouvrir=()=>{
    peupler();list.hidden=false;cb.setAttribute('data-open','');
    btn.setAttribute('aria-expanded','true');
    actif=sel.selectedIndex;marquer();};
  const fermer=()=>{
    list.hidden=true;cb.removeAttribute('data-open');
    btn.setAttribute('aria-expanded','false');actif=-1;};
  const choisir=i=>{
    if(sel.selectedIndex!==i){
      sel.selectedIndex=i;
      sel.dispatchEvent(new Event('change',{bubbles:true}));}
    peupler();fermer();btn.focus();};
  const bouger=d=>{
    if(list.hidden){ouvrir();return;}
    actif=Math.max(0,Math.min(list.children.length-1,actif+d));marquer();};

  btn.addEventListener('click',()=>list.hidden?ouvrir():fermer());
  btn.addEventListener('keydown',e=>{
    const k=e.key;
    if(k==='ArrowDown'){e.preventDefault();bouger(1);}
    else if(k==='ArrowUp'){e.preventDefault();bouger(-1);}
    else if(k==='Home'&&!list.hidden){e.preventDefault();actif=0;marquer();}
    else if(k==='End'&&!list.hidden){e.preventDefault();actif=list.children.length-1;marquer();}
    else if(k==='Enter'||k===' '){
      e.preventDefault();
      if(list.hidden)ouvrir();else if(actif>=0)choisir(actif);}
    else if(k==='Escape'&&!list.hidden){e.preventDefault();fermer();}
    else if(k==='Tab')fermer();});
  document.addEventListener('click',e=>{if(!cb.contains(e.target))fermer();});
  // Une valeur posée par le code doit se voir sur le bouton.
  sel.addEventListener('change',libelle);
  peupler();
}

const LABC={anthropic:'--s2',openai:'--s3',google:'--s1',deepseek:'--s7',alibaba:'--s4',
 mistral:'--s5',moonshot:'--s8',zhipu:'--s6',xai:'--ink-2',meta:'--s1',minimax:'--s3',autre:'--ink-3'};
const cv=v=>getComputedStyle(document.documentElement).getPropertyValue(v)||'#888';
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const pct=(v,u)=>u==='minutes'?v.toFixed(2):(v*100).toFixed(1)+'%';
let K='rank';

// ── bandeau ────────────────────────────────────────────────────────────────
$('#meta').textContent=`${D.edition} · benchmarks relevés le ${D.generated.split('-').reverse().join('/')}`;
const C=D.counts;
// L'écart propre au harnais ne se mesure que sur un même modèle passé par deux outils
// dans le même benchmark : on le compte, plutôt que de l'affirmer.
const paires=new Map();
D.scores.filter(s=>s.h&&s.mb).forEach(s=>{const k=s.b+'|'+s.mb;(paires.get(k)||paires.set(k,new Set()).get(k)).add(s.h);});
const NB2=[...paires.values()].filter(v=>v.size>1).length;
const ECART=NB2?`${NB2} mesure${NB2>1?'s':''} d'un même modèle sous deux harnais permettent d'isoler leur écart.`
  :"Aucun benchmark suivi ne mesure aujourd'hui un même modèle sous deux harnais : leur écart propre n'est pas chiffré ici.";
$('#har-ecart').textContent=ECART;
$('#strip').innerHTML=[
 [C.scores.toLocaleString('fr-FR'),'mesures sourcées'],
 [C.models,'modèles'],
 [C.labs,'fournisseurs'],
 [D.tools.filter(t=>t.layer===1).length,'harnais'],
 [D.tools.filter(t=>t.layer===2).length,'passerelles'],
 [C.benchmarks,'benchmarks'],
 [C.priced,'tarifs vérifiés'],
 [C.plans,'forfaits'],
].map(([v,k])=>`<span class="cell"><b>${v}</b>${k}</span>`).join('');

const al=[];
// N'alerter que sur ce qui rend un chiffre INEXPLOITABLE. L'état d'avancement
// du relevé regarde celui qui tient le catalogue, pas celui qui le lit.
if(C.priced===0)al.push(['bad','Aucun tarif vérifié.',
 'Les tarifs du catalogue sont vides et marqués <code>unverified</code> : ils doivent être relevés sur la page /pricing officielle de chaque fournisseur avant toute publication chiffrée. Le graphique « Prix × performance » reste vide jusque-là.']);
if(D.fx&&D.fx.status!=='verified')al.push(['','Taux de change non vérifié.',
 'Toute conversion en euros hérite de cette incertitude.']);
$('#alerts').innerHTML=al.map(([c,t,b])=>
 `<div class="note ${c}"><b>${t}</b> ${b}</div>`).join('');

// ── sélecteurs ─────────────────────────────────────────────────────────────
const bsel=$('#bench');
// Par ordre alphabétique : dix-huit entrées se cherchent par leur nom, pas par
// l'ordre de curation du catalogue. La matrice de couverture, elle, garde
// l'ordre du catalogue — ses colonnes vont du plus mesuré au moins mesuré.
const bench_tri=[...D.benchmarks].sort((a,b)=>
  a.name.localeCompare(b.name,'fr',{sensitivity:'base',numeric:true}));
// Étiquettes : ce que le benchmark publie, donc les vues qu'il permet.
const aCout=b=>D.scores.some(s=>s.b===b&&s.c>0);
const nbHarnais=b=>new Set(D.scores.filter(s=>s.b===b&&s.h).map(s=>s.h.toLowerCase())).size;
bench_tri.forEach(b=>bsel.add(new Option(b.name+
  [aCout(b.name)&&'coût',nbHarnais(b.name)>1&&'harnais'].filter(Boolean).map(x=>' · '+x).join(''),b.name)));
bsel.value=bench_tri.some(b=>b.name==='Terminal-Bench 4.1')
  ?'Terminal-Bench 4.1':bench_tri[0]?.name;
const lsel=$('#lab');
[...new Set(D.scores.map(s=>s.o))].sort().forEach(o=>lsel.add(new Option(o,o)));
['#bench','#lab','#llic','#eff','#bud','#top'].forEach(q=>habiller($(q)));

// ── utilitaires ────────────────────────────────────────────────────────────
const cur=()=>D.benchmarks.find(b=>b.name===bsel.value)||{};
function rows(){
  let r=D.scores.filter(s=>s.b===bsel.value);
  if(lsel.value)r=r.filter(s=>s.o===lsel.value);
  if($('#llic').value)r=r.filter(s=>s.a===$('#llic').value);
  const e=$('#eff').value;
  if(e)r=r.filter(s=>s.ef===e);
  return r;
}
// Un modèle peut avoir plusieurs runs : on garde le meilleur, en mémorisant combien.
function best(r){
  const m=new Map();
  r.forEach(s=>{const k=s.m+'|'+(s.h||'');const p=m.get(k);
    if(!p||s.s>p.s)m.set(k,{...s,runs:(p?.runs||0)+1});else p.runs++;});
  return [...m.values()].sort((a,b)=>b.s-a.s);
}
function show(e,html){tip.innerHTML=html;tip.style.opacity='1';
  const r=tip.getBoundingClientRect();
  tip.style.left=Math.min(e.clientX+14,innerWidth-r.width-10)+'px';
  tip.style.top=Math.max(8,e.clientY-r.height-12)+'px';}
const hide=()=>tip.style.opacity='0';
function wire(el,html){el.style.cursor='pointer';
  el.addEventListener('mousemove',e=>show(e,html));el.addEventListener('mouseleave',hide);
  el.setAttribute('tabindex','0');el.setAttribute('role','img');
  el.addEventListener('focus',e=>show({clientX:el.getBoundingClientRect().left+40,
    clientY:el.getBoundingClientRect().top+40},html));el.addEventListener('blur',hide);}
const llmClic=(el,id)=>{const go=()=>{location.hash='fiche/llm/'+encodeURIComponent(id);};
  el.addEventListener('click',go);el.addEventListener('keydown',e=>{if(e.key==='Enter')go();});};
// ── échelle logarithmique ──────────────────────────────────────────────────
// Un prix ne se lit pas sur une échelle linéaire : entre 0,03 $ et 30 $ il y a
// trois décades, et tout le bas de gamme se retrouve collé à l'axe.
function decades(lo,hi){
  const out=[];
  for(let e=Math.floor(lo);e<=Math.ceil(hi);e++)
    for(const m of [1,2,5]){const v=m*Math.pow(10,e);
      if(Math.log10(v)>=lo&&Math.log10(v)<=hi)out.push(v);}
  return out;
}
const money=v=>'$'+(v<1?v.toFixed(2):v.toFixed(0));
// Une fenêtre de contexte se lit en millions dès qu'elle en atteint un :
// « 1049k » ne dit rien à personne, « 1,05 M » se comprend d'un coup d'œil.
const fenetre=n=>!n?'—':n>=1e6
  ?(n/1e6).toFixed(n%1e6?2:0).replace('.',',').replace(',00','')+' M'
  :Math.round(n/1e3)+' k';
const NS='http://www.w3.org/2000/svg';
const mk=(t,a={})=>{const e=document.createElementNS(NS,t);
  for(const k in a)e.setAttribute(k,a[k]);return e;};

// ── graphiques ─────────────────────────────────────────────────────────────
const PROV_LLM={independent_run:'mesuré par Epoch AI (tiers)',
 independent_leaderboard:'classement public repris par Epoch AI'};
function rank(){
  const b=cur(),unit=b.name==='METR Time Horizons'?'minutes':'fraction';
  let r=best(rows());
  // Sans filtre d'effort : une barre par modèle et par harnais, au meilleur niveau d'effort ;
  // les autres niveaux restent visibles sur la même barre (traits) et au survol.
  if(!$('#eff').value){const g=new Map();
    r.forEach(s=>{const k=(s.mb||s.m)+'|'+(s.h||'');const p=g.get(k);
      if(!p)g.set(k,{...s,autres:[]});else p.autres.push(s);});
    r=[...g.values()];}
  const n=+$('#top').value; if(n)r=r.slice(0,n);
  if(!r.length)return empty('Aucune mesure pour ce filtre.');
  // Sur téléphone, le nom passe au-dessus de sa barre et le dessin tient dans l'écran.
  const petit=matchMedia('(max-width:700px)').matches;
  const W=petit?360:940,L=petit?4:290,R=petit?48:78,BH=petit?38:25,D0=petit?13:0,
    H=r.length*BH+52,max=Math.max(...r.map(x=>x.s+(x.e||0)))*1.06;
  const sv=mk('svg',{viewBox:`0 0 ${W} ${H}`,width:W,role:'group',class:petit?'etroit':'',
    'aria-label':`Classement sur ${b.name}`});
  const x=v=>L+v/max*(W-L-R);
  for(let i=0;i<=4;i++){const v=max*i/4;
    sv.append(mk('line',{x1:x(v),x2:x(v),y1:30,y2:H-20,class:'gl'}));
    const t=mk('text',{x:x(v),y:22,'text-anchor':petit&&!i?'start':'middle',class:'ax'});
    t.textContent=unit==='minutes'?v.toFixed(1):(v*100).toFixed(0)+'%';sv.append(t);}
  // Le meilleur score et son IC95 : tout ce qui chevauche n'est pas séparable.
  const t0=r[0], band=t0.e?t0.s-1.96*t0.e:null;
  if(band!==null){sv.append(mk('rect',{x:x(band),y:30,width:x(t0.s)-x(band),height:H-50,
    fill:cv('--s1'),opacity:.07}));
   const tt=mk('text',petit?{x:x(t0.s),y:H-6,'text-anchor':'end',class:'ax'}:{x:x(band)+3,y:H-6,class:'ax'});
   tt.textContent=petit?'bande : égalité avec le 1ᵉʳ':'◂ égalité statistique avec le 1ᵉʳ';sv.append(tt);}
  r.forEach((s,i)=>{const y0=34+i*BH,y=y0+D0,c=cv(LABC[s.l]||'--ink-3');
    const g=mk('g');
    const lb=mk('text',petit?{x:L,y:y0+11,class:'lbl'}:{x:L-9,y:y+13,'text-anchor':'end',class:'lbl'});
    // Sans nom d'affichage, l'identifiant porte l'effort en suffixe (« _high ») : l'étiquette le montre déjà.
    lb.textContent=((s.d&&s.d!==s.m?s.d:(s.mb||s.m))+(s.h?' · '+s.h:'')).slice(0,40);g.append(lb);
    if(s.ef){  // l'effort est une variable de décision, pas un détail de nommage
      const eb=mk('text',{x:L+4,y:y+14,class:'ax','font-size':'9.5'});
      eb.textContent=s.ef;eb.setAttribute('fill',cv('--panel'));
      const bw=s.ef.length*6+8;
      g.append(mk('rect',{x:L+2,y:y+4,width:bw,height:13,rx:3,
        fill:cv('--ink-2'),opacity:.9}));
      eb.setAttribute('x',L+6);g.append(eb);}
    g.append(mk('rect',{x:L,y:y+3,width:Math.max(2,x(s.s)-L),height:15,class:'bar',fill:c}));
    (s.autres||[]).forEach(o=>g.append(mk('line',{x1:x(o.s),x2:x(o.s),y1:y+4,y2:y+17,
      stroke:cv('--panel'),'stroke-width':2,opacity:.85})));
    if(s.e){const a=x(s.s-1.96*s.e),z=x(s.s+1.96*s.e);
      g.append(mk('line',{x1:a,x2:z,y1:y+10.5,y2:y+10.5,stroke:cv('--ink-2'),'stroke-width':1.5}));
      [a,z].forEach(p=>g.append(mk('line',{x1:p,x2:p,y1:y+6,y2:y+15,
        stroke:cv('--ink-2'),'stroke-width':1.5})));}
    const vt=mk('text',{x:W-R+7,y:y+14,class:'val'});vt.textContent=pct(s.s,unit);g.append(vt);
    llmClic(g,(s.mb||s.m));
    wire(g,`<b>${esc(s.d||s.m)}</b>${esc(s.o)}<br>${pct(s.s,unit)}${s.ef?' (effort '+esc(s.ef)+')':''}`+
      (s.e?` ± ${(1.96*s.e*100).toFixed(1)} pts (IC95)`:'')+
      ((s.autres||[]).length?'<br>autres efforts : '+s.autres.map(o=>`${esc(o.ef||'?')} ${pct(o.s,unit)}`).join(' · '):'')+
      (s.h?`<br>harnais : <b>${esc(s.h)}</b>`:'')+
      `<i>${esc(PROV_LLM[s.p]||s.p)}${s.r?' · modèle publié le '+esc(s.r):''}`+
      `${s.v?' · logs disponibles':''}</i>`);
    sv.append(g);});
  render(sv,r.flatMap(s=>[s,...(s.autres||[])]),unit);
}

function harness(){
  // Même modèle, harnais différents : l'écart mesure l'effet du harnais.
  const r=rows().filter(s=>s.h);
  if(!r.length){
    // Dire lesquels le publient vaut mieux que de laisser un cadre vide.
    const ok=[...new Set(D.scores.filter(s=>s.h).map(s=>s.b))].sort();
    return empty('Ce benchmark ne nomme pas l\'outil utilisé pour lancer les modèles : '+
      'l\'écart entre outils n\'y est donc pas mesurable.'+
      (ok.length?'\n\nCeux qui le publient : '+ok.join(', ')+'.':''));}
  const by=new Map();
  r.forEach(s=>{if(!by.has(s.m))by.set(s.m,[]);by.get(s.m).push(s);});
  let g=[...by.entries()].filter(([,v])=>v.length>1)
    .map(([m,v])=>({m,d:v[0].d,o:v[0].o,l:v[0].l,v:v.sort((a,b)=>b.s-a.s)}))
    .sort((a,b)=>(b.v[0].s-b.v.at(-1).s)-(a.v[0].s-a.v.at(-1).s));
  const n=+$('#top').value; if(n)g=g.slice(0,n);
  if(!g.length)return empty('Aucun modèle mesuré sous plusieurs harnais ici.');
  const W=940,L=290,R=78,RH=27,H=g.length*RH+52;
  const max=Math.max(...r.map(s=>s.s))*1.06;
  const sv=mk('svg',{viewBox:`0 0 ${W} ${H}`,width:W,role:'group',
    'aria-label':'Écart de score selon le harnais'});
  const x=v=>L+v/max*(W-L-R);
  for(let i=0;i<=4;i++){const v=max*i/4;
    sv.append(mk('line',{x1:x(v),x2:x(v),y1:30,y2:H-20,class:'gl'}));
    const t=mk('text',{x:x(v),y:22,'text-anchor':'middle',class:'ax'});
    t.textContent=(v*100).toFixed(0)+'%';sv.append(t);}
  g.forEach((row,i)=>{const y=34+i*RH,c=cv(LABC[row.l]||'--ink-3'),
    hi=row.v[0],lo=row.v.at(-1),gap=hi.s-lo.s;
    const gr=mk('g');
    const lb=mk('text',{x:L-9,y:y+14,'text-anchor':'end',class:'lbl'});
    lb.textContent=(row.d||row.m).slice(0,42);gr.append(lb);
    gr.append(mk('line',{x1:x(lo.s),x2:x(hi.s),y1:y+11,y2:y+11,
      stroke:c,'stroke-width':2,opacity:.45}));
    row.v.forEach(s=>gr.append(mk('circle',{cx:x(s.s),cy:y+11,r:4.5,fill:c,
      stroke:cv('--panel'),'stroke-width':2})));
    const vt=mk('text',{x:W-R+7,y:y+15,class:'val'});
    vt.textContent='+'+(gap*100).toFixed(1)+' pts';gr.append(vt);
    wire(gr,`<b>${esc(row.d||row.m)}</b>${row.v.length} harnais mesurés<br>`+
      `meilleur : <b>${esc(hi.h)}</b> ${pct(hi.s)}<br>`+
      `moins bon : <b>${esc(lo.h)}</b> ${pct(lo.s)}`+
      `<i>Le choix du harnais vaut ${(gap*100).toFixed(1)} points sur ce modèle.</i>`);
    sv.append(gr);});
  render(sv,r,'fraction');
}

function time(){
  const r=best(rows()).filter(s=>s.r);
  if(r.length<2)return empty('Pas assez de dates de publication.');
  const W=940,H=430,L=58,B=46,T=26,R=22;
  const ds=r.map(s=>+new Date(s.r)),mn=Math.min(...ds),mx=Math.max(...ds);
  const my=Math.max(...r.map(s=>s.s))*1.06;
  const x=d=>L+(+new Date(d)-mn)/((mx-mn)||1)*(W-L-R);
  const y=v=>H-B-v/my*(H-B-T);
  const sv=mk('svg',{viewBox:`0 0 ${W} ${H}`,width:W,role:'group',
    'aria-label':'Progression des scores dans le temps'});
  for(let i=0;i<=4;i++){const v=my*i/4;
    sv.append(mk('line',{x1:L,x2:W-R,y1:y(v),y2:y(v),class:'gl'}));
    const t=mk('text',{x:L-8,y:y(v)+4,'text-anchor':'end',class:'ax'});
    t.textContent=(v*100).toFixed(0)+'%';sv.append(t);}
  const yr=new Set();
  r.forEach(s=>{const d=new Date(s.r),k=d.getFullYear()+'-'+(d.getMonth()<6?'S1':'S2');
    if(yr.has(k))return;yr.add(k);
    const t=mk('text',{x:x(s.r),y:H-B+17,'text-anchor':'middle',class:'ax'});
    t.textContent=k;sv.append(t);});
  // Front de progression : meilleur score atteint à chaque date.
  let bs=0;const front=[...r].sort((a,b)=>+new Date(a.r)-+new Date(b.r))
    .filter(s=>{if(s.s>bs){bs=s.s;return true;}return false;});
  if(front.length>1){const d=front.map(s=>`${x(s.r)},${y(s.s)}`).join(' L');
    sv.append(mk('path',{d:'M'+d,fill:'none',stroke:cv('--ink-3'),
      'stroke-width':1.5,'stroke-dasharray':'4 3',opacity:.6}));}
  r.forEach(s=>{const c=cv(LABC[s.l]||'--ink-3');
    const g=mk('g');
    g.append(mk('circle',{cx:x(s.r),cy:y(s.s),r:5,fill:c,
      stroke:cv('--panel'),'stroke-width':2}));
    llmClic(g,(s.mb||s.m));
    wire(g,`<b>${esc(s.d||s.m)}</b>${esc(s.o)}<br>${pct(s.s)} — publié le ${esc(s.r)}`);
    sv.append(g);});
  legend(sv,r,W);
  render(sv,r,'fraction');
}

function cover(){
  // La matrice des trous : ce qui n'a PAS été mesuré compte autant.
  // Une ligne par modèle de base : `_max`, `_high`… sont des réglages du même
  // modèle, pas des modèles distincts. Trier par nombre de mesures faisait
  // remonter les générations anciennes, mesurées partout depuis longtemps :
  // on montre d'abord les plus récentes.
  const K=s=>s.mb||s.m;
  let ms=[...new Set(D.scores.map(K))];
  if(lsel.value)ms=ms.filter(m=>D.scores.some(s=>K(s)===m&&s.o===lsel.value));
  if($('#llic').value)ms=ms.filter(m=>D.scores.some(s=>K(s)===m&&s.a===$('#llic').value));
  const cnt=new Map(),rel=new Map();
  D.scores.forEach(s=>{const k=K(s);cnt.set(k,(cnt.get(k)||0)+1);
    if(s.r&&s.r>(rel.get(k)||''))rel.set(k,s.r);});
  ms.sort((a,b)=>(rel.get(b)||'').localeCompare(rel.get(a)||'')||cnt.get(b)-cnt.get(a));
  const n=+$('#top').value; if(n)ms=ms.slice(0,n);
  const bs=D.benchmarks.map(b=>b.name);
  if(!ms.length)return empty('Aucun modèle pour ce filtre.');

  // Regroupement par fournisseur : comparer deux générations d'un même
  // laboratoire n'a de sens que si elles se suivent à l'écran.
  const info=new Map();
  // Libellé le plus court : le nom du modèle sans mention d'effort.
  D.scores.forEach(s=>{const p=info.get(K(s));
    if(!p||(s.d||'').length<(p.d||'').length)info.set(K(s),s);});
  const parO=new Map();
  ms.forEach(m=>{const o=info.get(m)?.o||'—';
    if(!parO.has(o))parO.set(o,[]);parO.get(o).push(m);});
  const grp=[...parO.entries()]
    .map(([o,v])=>({o,v,tot:v.reduce((a,m)=>a+cnt.get(m),0)}))
    .sort((a,b)=>b.tot-a.tot);
  const ordre=grp.flatMap(g=>g.v);

  const GUT=118,CW=40,L=GUT+212,T=118,RH=23,GAP=9,
        W=L+bs.length*CW+24,
        H=T+ordre.length*RH+grp.length*GAP+18;
  const sv=mk('svg',{viewBox:`0 0 ${W} ${H}`,width:W,role:'group',
    'aria-label':'Couverture des benchmarks par modèle, groupée par fournisseur'});
  // Même encre que les noms de lignes : pivoté et petit, ce texte a besoin du
  // contraste maximal pour rester lisible.
  bs.forEach((b,j)=>{const t=mk('text',{x:L+j*CW+CW/2,y:T-9,class:'lbl','font-size':'11',
    transform:`rotate(-52 ${L+j*CW+CW/2} ${T-9})`,'text-anchor':'start'});
    t.textContent=b.length>17?b.slice(0,16)+'…':b;sv.append(t);});
  const mp=new Map();
  D.scores.forEach(s=>{const k=K(s)+'|'+s.b;const p=mp.get(k);
    if(!p||s.s>p.s)mp.set(k,s);});

  // Position verticale de chaque modèle, décalée d'un cran par groupe.
  const posY=new Map();
  let k=0;
  grp.forEach((g,gi)=>{
    const y0=T+k*RH+gi*GAP;
    g.v.forEach((m,j)=>posY.set(m,y0+j*RH));
    k+=g.v.length;
    const y1=y0+g.v.length*RH-4,xb=GUT-10;
    // Crochet : il tient ensemble les modèles d'un même laboratoire. Neutre —
    // la couleur est déjà prise par l'intensité des cases.
    sv.append(mk('path',{d:`M${xb+6},${y0+2} H${xb} V${y1} H${xb+6}`,
      fill:'none',stroke:cv('--line-strong'),'stroke-width':1.5}));
    const t=mk('text',{x:8,y:(y0+y1)/2+4,class:'lbl','font-size':'11','font-weight':'600'});
    t.textContent=g.o.length>15?g.o.slice(0,14)+'…':g.o;sv.append(t);});

  ordre.forEach(m=>{const y=posY.get(m),row=info.get(m);
    const lb=mk('text',{x:L-9,y:y+15,'text-anchor':'end',class:'lbl'});
    lb.textContent=(row?.d||m).slice(0,32);sv.append(lb);
    bs.forEach((b,j)=>{const s=mp.get(m+'|'+b),X=L+j*CW;
      const g=mk('g');
      if(!s){g.append(mk('rect',{x:X+2,y:y+2,width:CW-4,height:RH-4,rx:4,
        fill:'none',stroke:cv('--line'),'stroke-width':1,'stroke-dasharray':'2 2'}));
        wire(g,`<b>${esc(row?.d||m)}</b>${esc(b)}<i>Non mesuré — aucune donnée publiée.</i>`);}
      else{const st=Math.min(5,Math.max(0,Math.floor(s.s*6)));
        g.append(mk('rect',{x:X+2,y:y+2,width:CW-4,height:RH-4,rx:4,
          fill:cv('--seq'+(st+1))}));
        const t=mk('text',{x:X+CW/2,y:y+16,'text-anchor':'middle',
          fill:st>=3?'#fff':cv('--ink'),'font-size':'10',
          style:'font-variant-numeric:tabular-nums'});
        t.textContent=(s.s*100).toFixed(0);g.append(t);
        wire(g,`<b>${esc(row?.d||m)}</b>${esc(b)} — ${pct(s.s)}`+
          (s.h?`<br>harnais : ${esc(s.h)}`:'')+`<i>${esc(PROV_LLM[s.p]||s.p)}</i>`);}
      sv.append(g);});});
  render(sv,[],'fraction');
}

function price(){
  if(!Object.keys(D.prices).length)
    return empty('Aucun tarif vérifié dans le catalogue. '+
     'Ce graphique croise le coût au million de tokens avec la performance — '+
     'il s\'activera dès que les tarifs auront été relevés sur les pages officielles '+
     'et validés par pipeline/validate.py.');
  // Les tarifs s'étalent sur trois décades — de 0,03 $ à 30 $ le million. Une
  // échelle linéaire écrase tout le bas de gamme contre l'axe : elle est log.
  let all=best(rows()).filter(s=>D.prices[s.m]);
  const n=+$('#top').value; if(n)all=all.slice(0,n);   // le sélecteur d'affichage vaut ici aussi
  const r=all.filter(s=>D.prices[s.m].in>0);
  const gratuits=all.length-r.length;
  if(!r.length)return empty('Aucun modèle tarifé pour ce benchmark.');
  const W=940,H=470,L=58,B=52,T=34,R=178;
  const ps=r.map(s=>D.prices[s.m].in);
  const lo=Math.log10(Math.min(...ps)*0.7),hi=Math.log10(Math.max(...ps)*1.4);
  // Cadrage sur la plage réellement occupée : partir de zéro laissait la moitié
  // du graphique vide et écrasait les écarts entre modèles.
  const smax=Math.max(...r.map(s=>s.s))*1.04,
        smin=Math.max(0,Math.min(...r.map(s=>s.s))-0.05);
  // Même convention que le coût mesuré : moins cher vers la droite.
  const x=v=>W-R-(Math.log10(v)-lo)/(hi-lo)*(W-L-R),
        y=v=>H-B-(v-smin)/(smax-smin)*(H-B-T);
  const sv=mk('svg',{viewBox:`0 0 ${W} ${H}`,width:W,role:'group',
    'aria-label':'Prix catalogue contre performance, échelle logarithmique'});
  for(let i=0;i<=4;i++){const v=smin+(smax-smin)*i/4;
    sv.append(mk('line',{x1:L,x2:W-R,y1:y(v),y2:y(v),class:'gl'}));
    const t=mk('text',{x:L-8,y:y(v)+4,'text-anchor':'end',class:'ax'});
    t.textContent=(v*100).toFixed(0)+'%';sv.append(t);}
  decades(lo,hi).forEach(v=>{
    sv.append(mk('line',{x1:x(v),x2:x(v),y1:T,y2:H-B,class:'gl'}));
    const t=mk('text',{x:x(v),y:H-B+16,'text-anchor':'middle',class:'ax'});
    t.textContent=money(v);sv.append(t);});
  r.forEach(s=>{const c=cv(LABC[s.l]||'--ink-3'),g=mk('g');
    g.append(mk('circle',{cx:x(D.prices[s.m].in),cy:y(s.s),r:5.5,fill:c,
      stroke:cv('--panel'),'stroke-width':2}));
    llmClic(g,(s.mb||s.m));
    wire(g,`<b>${esc(s.d||s.m)}</b>${esc(s.o)}<br>${pct(s.s)} pour `+
      `<b>$${D.prices[s.m].in}</b> le million de tokens d'entrée`+
      `<i>prix affiché au catalogue, pas un coût de tâche mesuré</i>`);
    sv.append(g);});
  const xt=mk('text',{x:(L+W-R)/2,y:H-8,'text-anchor':'middle',class:'ax'});
  xt.textContent='◀ plus cher      prix d\'entrée par million de tokens (échelle log)      moins cher ▶';
  sv.append(xt);
  if(gratuits){const t=mk('text',{x:W-8,y:H-8,'text-anchor':'end',class:'ax'});
    t.textContent=gratuits+' modèle'+(gratuits>1?'s':'')+' gratuit'+(gratuits>1?'s':'')+
      ' — hors échelle';sv.append(t);}
  // L'identité ne doit pas reposer sur la seule couleur : chaque point est nommé.
  gouttiere(sv,r.map(s=>({nom:s.d||s.m,c:cv(LABC[s.l]||'--ink-3'),
    cx:x(D.prices[s.m].in),cy:y(s.s)})),W,R,T,B,H);
  render(sv,r,'fraction');
}

function legend(sv,r,W){
  // Espacement calculé sur la longueur réelle : à pas fixe, les noms longs
  // débordaient sur le suivant.
  let X=58;
  [...new Set(r.map(s=>s.o))].slice(0,8).forEach(o=>{
    const z=r.find(v=>v.o===o),lb=o.length>20?o.slice(0,19)+'…':o;
    if(X+lb.length*6.3+30>W)return;
    sv.append(mk('circle',{cx:X,cy:12,r:4,fill:cv(LABC[z.l]||'--ink-3')}));
    const t=mk('text',{x:X+8,y:16,class:'ax'});t.textContent=lb;sv.append(t);
    X+=lb.length*6.3+30;});
}

// Étiquettes directes posées dans la gouttière de droite. Au point, elles se
// recouvrent dès que le nuage est dense ; ici elles sont décollées d'un pas
// minimum et reliées à leur marque par un filet.
function gouttiere(sv,items,W,R,T,B,H){
  const PAS=13,lab=items.slice().sort((a,b)=>a.cy-b.cy);
  let prev=T-PAS;
  lab.forEach(z=>{z.ly=Math.max(z.cy,prev+PAS);prev=z.ly;});
  const debord=lab.length?lab.at(-1).ly-(H-B):0;
  if(debord>0){prev=H-B+PAS;
    for(let i=lab.length-1;i>=0;i--){lab[i].ly=Math.min(lab[i].ly,prev-PAS);prev=lab[i].ly;}}
  lab.forEach(z=>{const lx=W-R+12;
    sv.append(mk('path',{d:`M${z.cx+7},${z.cy} L${lx-8},${z.ly-4} L${lx-3},${z.ly-4}`,
      fill:'none',stroke:z.c,'stroke-width':1,opacity:.4}));
    const t=mk('text',{x:lx,y:z.ly,class:'lbl','font-size':'11'});
    t.textContent=z.nom.slice(0,26);sv.append(t);});
}
// Ce que montre chaque vue, en une phrase. Sans elle, un graphique juste reste
// un graphique qu'on ne sait pas lire.
const HOWTO={
 rank:"Une barre par modèle : la longueur est son score sur le benchmark choisi. Le trait "+
   "fin qui la traverse est sa marge d'erreur — deux modèles dont les traits se chevauchent "+
   "ne sont pas départageables, même si le classement les sépare. Sans filtre d'effort, un modèle "+
   "mesuré à plusieurs niveaux d'effort n'a qu'une barre : son meilleur niveau (étiquette sur la "+
   "barre) ; les traits clairs marquent les autres niveaux, détaillés au survol. Le nom du harnais "+
   "suit celui du modèle quand le benchmark le publie.",
 harness:"Un même modèle, relancé sous plusieurs outils différents. Chaque point est un "+
   "outil, la ligne relie le pire au meilleur : sa longueur, c'est ce que le choix de "+
   "l'outil vous fait gagner ou perdre, à modèle identique.",
 time:"Chaque point est un modèle, placé à sa date de publication et à la hauteur de son "+
   "score. La ligne pointillée suit le record du moment : elle montre à quelle vitesse ce "+
   "benchmark se fait battre, et quand il commence à saturer.",
 cover:()=>"Une ligne par modèle, une colonne par benchmark, regroupées par fournisseur. Plus "+
   "la case est foncée, meilleur est le score ; une case en pointillés veut dire que "+
   "personne n'a publié la mesure — le trou compte autant que le chiffre. Chaque benchmark "+
   "choisit les modèles qu'il mesure et suit son propre rythme : "+
   (()=>{const m=new Map();D.scores.forEach(x=>{if(x.r&&(!m.has(x.b)||x.r>m.get(x.b)))m.set(x.b,x.r);});
     const top=[...m.values()].sort().pop();
     const ret=[...m].filter(([,r])=>(new Date(top)-new Date(r))/864e5>30).sort((a,b)=>a[1].localeCompare(b[1]));
     return ret.length?ret.map(([b,r])=>`${esc(b)} (dernier modèle mesuré sorti le ${r.split('-').reverse().join('/')})`)
       .join(', ')+(ret.length>1?" n'ont":" n'a")+" mesuré aucun modèle plus récent : leurs colonnes sont vides pour les dernières sorties."
       :'tous ont mesuré un modèle récent.';})(),
 // Cette note sert au repli « prix catalogue » de la vue coût × performance :
 // quand le benchmark publie un coût mesuré, frontier() écrit la sienne.
 frontier:"Chaque point est un modèle : son <b>prix affiché au catalogue</b> par million de "+
   "tokens d'entrée en abscisse, son score en ordonnée. <b>L'axe des prix est logarithmique "+
   "et inversé</b> — chaque graduation vaut dix fois la précédente, et <b>le meilleur rapport "+
   "se lit en haut à droite</b>. Ce benchmark ne publiant pas le coût réel des runs, c'est le "+
   "tarif au token qui sert d'approximation : il ne dit rien du nombre de tokens qu'une tâche "+
   "consomme réellement.",
};
function empty(msg){
  $('#chart').innerHTML='<div class="empty">'+
    msg.split('\n\n').map(x=>`<p>${esc(x)}</p>`).join('')+'</div>';
  $('#tbl').innerHTML='';$('#caveat').innerHTML='';}
function render(sv,r,unit){
  $('#chart').innerHTML='';$('#chart').append(sv);
  const b=cur();
  // Deux notes distinctes : comment lire le dessin, puis ce que le benchmark
  // lui-même ne garantit pas. Les confondre rendait les deux illisibles.
  $('#caveat').innerHTML=
    (HOWTO[K]?`<div class="note"><b>Comment lire.</b> ${typeof HOWTO[K]==='function'?HOWTO[K]():HOWTO[K]}</div>`:'')+
    // La couverture ne dépend pas du benchmark sélectionné : lui accoler la
    // réserve de SWE-Bench laisserait croire qu'elle porte sur toute la matrice.
    (b.caveat&&K!=='cover'?
      `<div class="note"><b>Réserve sur ce benchmark.</b> ${esc(b.caveat)}</div>`:'');
  $('#tbl').innerHTML=r.length?
    '<thead><tr><th>Modèle</th><th>Fournisseur</th><th>Harnais</th><th>Effort</th>'+
    '<th class="n">Score</th><th class="n">IC95</th><th>Provenance</th><th>Source</th></tr></thead>'+
    '<tbody>'+r.map(s=>`<tr><td>${esc(s.d||s.m)}</td><td>${esc(s.o)}</td>`+
      `<td>${esc(s.h||'—')}</td><td>${esc(s.ef||'—')}</td><td class="n">${pct(s.s,unit)}</td>`+
      `<td class="n">${s.e?'±'+(1.96*s.e*100).toFixed(1):'—'}</td>`+
      `<td>${esc(PROV_LLM[s.p]||s.p)}</td><td>${s.u?`<a href="${esc(s.u)}" rel="noopener">lien</a>`:'—'}</td></tr>`
    ).join('')+'</tbody>':'';
}

const EFF=['low','medium','high','xhigh','max'];
// Benchmarks qui publient un coût mesuré : lus dans les données, pour qu'un
// benchmark retiré ne reste pas cité comme source de coût.
const AVEC_COUT=[...new Set(D.scores.filter(s=>s.c!=null&&s.c>0).map(s=>s.b))]
  .sort((a,b)=>a.localeCompare(b,'fr',{sensitivity:'base'})).join(', ');
function frontier(){
  // Coût RÉELLEMENT MESURÉ (pas le prix catalogue) contre score, avec les
  // points d'un même modèle reliés par son échelle d'effort de raisonnement.
  // Axe des coûts inversé : moins cher vers la droite, donc « mieux » = haut-droite.
  let r=rows().filter(s=>s.c!=null&&s.c>0);
  if(!r.length)return empty(
    "Ce benchmark ne publie pas de coût mesuré. Les benchmarks qui le font : "+AVEC_COUT+
    ". CursorBench est le plus complet — plusieurs niveaux d'effort par modèle, harnais unique.");
  const by=new Map();
  r.forEach(s=>{const k=s.mb||s.m;if(!by.has(k))by.set(k,[]);by.get(k).push(s);});
  let g=[...by.entries()].map(([k,v])=>({k,d:v[0].d,o:v[0].o,l:v[0].l,
    v:v.sort((a,b)=>(EFF.indexOf(a.ef)-EFF.indexOf(b.ef))||a.c-b.c)}));
  g.sort((a,b)=>Math.max(...b.v.map(x=>x.s))-Math.max(...a.v.map(x=>x.s)));
  const n=+$('#top').value; if(n)g=g.slice(0,n);
  const pts=g.flatMap(x=>x.v);
  if(!pts.length)return empty('Aucun point exploitable.');

  const W=940,H=560,L=62,R=188,T=34,B=54;
  const cmin=Math.min(...pts.map(p=>p.c)),cmax=Math.max(...pts.map(p=>p.c));
  const smax=Math.max(...pts.map(p=>p.s))*1.08,smin=Math.max(0,Math.min(...pts.map(p=>p.s))-0.05);
  const lo=Math.log10(cmin*0.8),hi=Math.log10(cmax*1.25);
  // Inversion : le coût le plus BAS est à droite.
  const x=c=>W-R-(Math.log10(c)-lo)/(hi-lo)*(W-L-R);
  const y=v=>H-B-(v-smin)/(smax-smin)*(H-B-T);
  const sv=mk('svg',{viewBox:`0 0 ${W} ${H}`,width:W,role:'group',
    'aria-label':'Coût mesuré contre performance, par niveau d\'effort'});

  // grille + graduations de coût (décades)
  for(let i=0;i<=4;i++){const v=smin+(smax-smin)*i/4;
    sv.append(mk('line',{x1:L,x2:W-R,y1:y(v),y2:y(v),class:'gl'}));
    const t=mk('text',{x:L-8,y:y(v)+4,'text-anchor':'end',class:'ax'});
    t.textContent=(v*100).toFixed(0)+'%';sv.append(t);}
  decades(lo,hi).forEach(v=>{
    sv.append(mk('line',{x1:x(v),x2:x(v),y1:T,y2:H-B,class:'gl'}));
    const t=mk('text',{x:x(v),y:H-B+16,'text-anchor':'middle',class:'ax'});
    t.textContent=money(v);sv.append(t);});

  // Front de Pareto : rien n'est à la fois moins cher ET meilleur.
  const par=pts.filter(p=>!pts.some(q=>q!==p&&q.c<=p.c&&q.s>=p.s&&(q.c<p.c||q.s>p.s)))
               .sort((a,b)=>a.c-b.c);
  if(par.length>1){
    let d=`M${x(par[0].c)},${y(par[0].s)}`;
    for(let i=1;i<par.length;i++)d+=` L${x(par[i].c)},${y(par[i-1].s)} L${x(par[i].c)},${y(par[i].s)}`;
    sv.append(mk('path',{d,fill:'none',stroke:cv('--ink-3'),'stroke-width':1.5,
      'stroke-dasharray':'5 4',opacity:.55}));
    const t=mk('text',{x:x(par.at(-1).c)+6,y:y(par.at(-1).s)-8,class:'ax'});
    t.textContent='front de Pareto';sv.append(t);}

  // Une polyligne par modèle : son échelle d'effort.
  g.forEach(row=>{const c=cv(LABC[row.l]||'--ink-3');
    if(row.v.length>1){
      const d='M'+row.v.map(p=>`${x(p.c)},${y(p.s)}`).join(' L');
      sv.append(mk('path',{d,fill:'none',stroke:c,'stroke-width':2,opacity:.55,
        'stroke-linejoin':'round'}));}
    row.v.forEach((p,i)=>{const gg=mk('g');
      // Taille croissante avec l'effort : la position dans l'échelle se lit sans légende.
      const rad=row.v.length>1?3+2.4*i/Math.max(1,row.v.length-1):4.6;
      gg.append(mk('circle',{cx:x(p.c),cy:y(p.s),r:rad,fill:c,
        stroke:cv('--panel'),'stroke-width':1.8}));
      llmClic(gg,(p.mb||p.m));
      wire(gg,`<b>${esc(p.d||p.m)}</b>${esc(p.o)}`+
        (p.ef?`<br>effort : <b>${esc(p.ef)}</b>`:'')+
        `<br>score <b>${(p.s*100).toFixed(1)}%</b> pour <b>$${p.c.toFixed(2)}</b> par tâche`+
        (p.h?`<br>harnais : ${esc(p.h)}`:'')+
        `<i>coût mesuré lors du run, pas un prix catalogue</i>`);
      sv.append(gg);});
    });

  // Étiquettes directes — l'identité ne doit pas reposer sur la seule couleur.
  // Posées au point, elles se recouvraient toutes au centre du nuage : elles
  // vivent donc dans la gouttière de droite, décollées verticalement, chacune
  // reliée à son modèle par un filet.
  gouttiere(sv,g.map(row=>{const b=row.v.reduce((a,c)=>c.s>a.s?c:a);
    return {nom:row.d||row.k,c:cv(LABC[row.l]||'--ink-3'),cx:x(b.c),cy:y(b.s)};}),
    W,R,T,B,H);

  const xt=mk('text',{x:(L+W-R)/2,y:H-8,'text-anchor':'middle',class:'ax'});
  xt.textContent='◀ plus cher      coût mesuré par tâche (échelle log)      moins cher ▶';
  sv.append(xt);
  const yt=mk('text',{x:14,y:H/2,'text-anchor':'middle',class:'ax',
    transform:`rotate(-90 14 ${H/2})`});
  yt.textContent='score';sv.append(yt);

  $('#chart').innerHTML='';$('#chart').append(sv);
  $('#caveat').innerHTML='<div class="note"><b>Comment lire.</b> Chaque polyligne est '+
    "un modèle, chaque point un niveau d'effort de raisonnement (du plus petit cercle, "+
    "<code>low</code>, au plus grand, <code>max</code>). L'axe des coûts est inversé : "+
    "<b>en haut à droite = meilleur et moins cher</b>. Le coût affiché est celui "+
    "<b>réellement mesuré pendant le run</b>, pas un prix au token — c'est ce qui rend "+
    "les niveaux d'effort comparables. Une courbe qui s'aplatit signale que l'effort "+
    "supplémentaire ne s'achète plus : le point <code>max</code> coûte souvent le double "+
    "du <code>xhigh</code> pour un gain nul, voire négatif.</div>";
  $('#tbl').innerHTML='<thead><tr><th>Modèle</th><th>Effort</th><th class="n">Score</th>'+
    '<th class="n">Coût/tâche</th><th class="n">$ par point</th><th>Harnais</th></tr></thead><tbody>'+
    pts.sort((a,b)=>b.s-a.s).map(p=>`<tr><td>${esc(p.d||p.m)}</td><td>${esc(p.ef||'—')}</td>`+
      `<td class="n">${(p.s*100).toFixed(1)}%</td><td class="n">$${p.c.toFixed(2)}</td>`+
      `<td class="n">$${(p.c/(p.s*100)).toFixed(3)}</td><td>${esc(p.h||'—')}</td></tr>`
    ).join('')+'</tbody>';
}


function budget(){
  // Question inverse : sous plafond de coût, que peut-on espérer de mieux ?
  const cap=parseFloat($('#bud').value);
  let r=rows().filter(s=>s.c!=null&&s.c>0);
  if(!r.length)return empty(
    "Cette vue a besoin d'un coût mesuré. Benchmarks concernés : "+AVEC_COUT+".");
  const within=r.filter(s=>s.c<=cap);
  // Meilleure configuration atteignable par modèle sous le plafond.
  const by=new Map();
  within.forEach(s=>{const k=s.mb||s.m;const p=by.get(k);
    if(!p||s.s>p.s)by.set(k,s);});
  let g=[...by.values()].sort((a,b)=>b.s-a.s);
  const n=+$('#top').value; if(n)g=g.slice(0,n);
  const exclus=new Set(r.map(s=>s.mb||s.m)).size-by.size;
  if(!g.length)return empty(
    `Aucun modèle n'atteint ce benchmark pour ${cap} $ ou moins par tâche. `+
    `Le moins cher mesuré coûte ${Math.min(...r.map(s=>s.c)).toFixed(2)} $.`);
  const W=940,L=290,R=150,BH=26,H=g.length*BH+52;
  const max=Math.max(...g.map(x=>x.s))*1.06;
  const sv=mk('svg',{viewBox:`0 0 ${W} ${H}`,width:W,role:'group',
    'aria-label':`Meilleur score atteignable sous ${cap} dollars par tâche`});
  const x=v=>L+v/max*(W-L-R);
  for(let i=0;i<=4;i++){const v=max*i/4;
    sv.append(mk('line',{x1:x(v),x2:x(v),y1:30,y2:H-20,class:'gl'}));
    const t=mk('text',{x:x(v),y:22,'text-anchor':'middle',class:'ax'});
    t.textContent=(v*100).toFixed(0)+'%';sv.append(t);}
  g.forEach((s,i)=>{const y=34+i*BH,c=cv(LABC[s.l]||'--ink-3'),gg=mk('g');
    const lb=mk('text',{x:L-9,y:y+14,'text-anchor':'end',class:'lbl'});
    lb.textContent=(s.d||s.m).slice(0,40);gg.append(lb);
    gg.append(mk('rect',{x:L,y:y+3,width:Math.max(2,x(s.s)-L),height:15,rx:4,fill:c}));
    const vt=mk('text',{x:W-R+7,y:y+15,class:'val'});
    vt.textContent=`${(s.s*100).toFixed(1)}% · $${s.c.toFixed(2)}`;gg.append(vt);
    llmClic(gg,(s.mb||s.m));
    wire(gg,`<b>${esc(s.d||s.m)}</b>${esc(s.o)}<br>`+
      `meilleur résultat sous ${cap} $ : <b>${(s.s*100).toFixed(1)}%</b> pour `+
      `<b>$${s.c.toFixed(2)}</b>`+(s.ef?`<br>à l'effort <b>${esc(s.ef)}</b>`:'')+
      `<i>marge restante : $${(cap-s.c).toFixed(2)} par tâche</i>`);
    sv.append(gg);});
  $('#chart').innerHTML='';$('#chart').append(sv);
  const meilleur=g[0];
  $('#caveat').innerHTML=`<div class="note"><b>Sous ${cap} $ par tâche.</b> `+
    `Le meilleur résultat atteignable est <b>${esc(meilleur.d||meilleur.m)}</b> `+
    `à <b>${(meilleur.s*100).toFixed(1)}%</b>`+
    (meilleur.ef?` avec un effort <code>${esc(meilleur.ef)}</code>`:'')+
    `, pour ${meilleur.c.toFixed(2)} $. `+
    (exclus>0?`${exclus} modèle${exclus>1?'s sont exclus':' est exclu'} du plafond. `:'')+
    `Chaque barre montre la <b>meilleure configuration accessible</b> du modèle, `+
    `pas sa performance maximale : un modèle plus puissant mais hors budget `+
    `n'apparaît qu'à un palier d'effort qu'il peut se payer ici.</div>`;
  $('#tbl').innerHTML='<thead><tr><th>Modèle</th><th>Effort accessible</th>'+
    '<th class="n">Score</th><th class="n">Coût</th><th class="n">Marge</th></tr></thead><tbody>'+
    g.map(s=>`<tr><td>${esc(s.d||s.m)}</td><td>${esc(s.ef||'—')}</td>`+
      `<td class="n">${(s.s*100).toFixed(1)}%</td><td class="n">$${s.c.toFixed(2)}</td>`+
      `<td class="n">$${(cap-s.c).toFixed(2)}</td></tr>`).join('')+'</tbody>';
}

function api(){
  // Barres du coût d'entrée, avec le coût de sortie en repère secondaire.
  let r=D.priced_models.slice();
  if(lsel.value){const m={'Anthropic':'anthropic','OpenAI':'openai','Google DeepMind':'google',
   'DeepSeek':'deepseek','Alibaba':'alibaba','Mistral AI':'mistral','Moonshot':'moonshot',
   'Z.ai (Zhipu AI)':'zhipu','xAI':'xai','Meta AI':'meta','MiniMax':'minimax'}[lsel.value];
   if(m)r=r.filter(x=>x.lab===m);}
  const n=+$('#top').value; if(n)r=r.slice(0,n);
  if(!r.length)return empty('Aucun modèle tarifé pour ce filtre.');
  // Les tarifs couvrent trois décades : en linéaire, tout ce qui est sous 1 $
  // se colle à l'axe et devient illisible. L'échelle est donc logarithmique —
  // ce qui interdit la barre, qui a besoin d'un zéro. Chaque modèle est une
  // haltère : un point pour l'entrée, un pour la sortie, reliés par leur écart.
  const W=940,L=250,R=132,BH=25,TOP=46,H=r.length*BH+TOP+22;
  const vals=r.flatMap(m=>[m.in,m.out]).filter(v=>v!=null&&v>0);
  const gratuits=r.filter(m=>!m.in);
  const lo=Math.log10(Math.min(...vals)*0.7),hi=Math.log10(Math.max(...vals)*1.4);
  const sv=mk('svg',{viewBox:`0 0 ${W} ${H}`,width:W,role:'group',
    'aria-label':'Tarifs API par million de tokens, échelle logarithmique'});
  const x=v=>L+(Math.log10(v)-lo)/(hi-lo)*(W-L-R);
  decades(lo,hi).forEach(v=>{
    sv.append(mk('line',{x1:x(v),x2:x(v),y1:TOP-10,y2:H-20,class:'gl'}));
    const t=mk('text',{x:x(v),y:TOP-16,'text-anchor':'middle',class:'ax'});
    t.textContent=money(v);sv.append(t);});
  [['entrée','--s1',0],['sortie','--s2',108]].forEach(([lb,c,off])=>{
    sv.append(mk('circle',{cx:L+off,cy:11,r:4.5,fill:cv(c)}));
    const t=mk('text',{x:L+off+9,y:15,class:'ax'});t.textContent=lb;sv.append(t);});
  const eh=mk('text',{x:W-8,y:15,'text-anchor':'end',class:'ax'});
  eh.textContent='échelle logarithmique';sv.append(eh);
  r.forEach((m,i)=>{const y=TOP+i*BH,g=mk('g'),cy=y+11;
    const lb=mk('text',{x:L-9,y:y+15,'text-anchor':'end',class:'lbl'});
    lb.textContent=(m.name||m.id).slice(0,34);g.append(lb);
    if(m.in){
      if(m.out)g.append(mk('line',{x1:x(m.in),x2:x(m.out),y1:cy,y2:cy,
        stroke:cv('--ink-3'),'stroke-width':2,opacity:.35}));
      g.append(mk('circle',{cx:x(m.in),cy,r:4.5,fill:cv('--s1'),
        stroke:cv('--panel'),'stroke-width':1.8}));
      if(m.out)g.append(mk('circle',{cx:x(m.out),cy,r:4.5,fill:cv('--s2'),
        stroke:cv('--panel'),'stroke-width':1.8}));}
    const vt=mk('text',{x:W-R+7,y:y+15,class:'val'});
    vt.textContent=m.in?`$${m.in} / $${m.out??'—'}`:'gratuit';g.append(vt);
    llmClic(g,m.id);
    wire(g,`<b>${esc(m.name)}</b>${esc(m.api_id||m.id)}<br>`+
      `entrée <b>$${m.in}</b> · cache $${m.cached??'—'} · sortie <b>$${m.out??'—'}</b> /1M`+
      (m.ctx?`<br>fenêtre de contexte : ${fenetre(m.ctx)}`:'')+
      (m.offpeak?`<br>heures creuses : $${m.offpeak.input_per_1m} / $${m.offpeak.output_per_1m}`:'')+
      (m.promo?`<br>${esc(m.promo)}`:'')+(m.tier?`<br>${esc(m.tier)}`:'')+
      ``);
    sv.append(g);});
  $('#chart').innerHTML='';$('#chart').append(sv);
  $('#caveat').innerHTML='<div class="note"><b>Comment lire.</b> Chaque ligne est un modèle. '+
    'Le point bleu est le prix d\'un million de tokens envoyés, le point orange celui d\'un '+
    'million de tokens produits ; l\'écart entre les deux est le facteur de sortie. '+
    '<b>L\'axe est logarithmique</b> : chaque graduation vaut dix fois la précédente, sans quoi '+
    'les modèles à quelques centimes seraient tous écrasés contre le bord gauche.</div>'+
    '<div class="note"><b>Réserve de lecture.</b> Le coût réel d\'une tâche dépend du ratio '+
    'entrée/sortie et du taux de cache. Un modèle cher au token peut revenir moins cher '+
    's\'il réussit du premier coup.</div>';
  $('#tbl').innerHTML='<thead><tr><th>Modèle</th><th>Identifiant API</th>'+
    '<th class="n">Entrée</th><th class="n">Cache</th><th class="n">Sortie</th>'+
    '<th class="n">Fenêtre</th></tr></thead><tbody>'+
    r.map(m=>`<tr><td>${fiche('llm',m.id,esc(m.name))}</td><td>${esc(m.api_id||'—')}</td>`+
      `<td class="n">$${m.in}</td><td class="n">${m.cached!=null?'$'+m.cached:'—'}</td>`+
      `<td class="n">${m.out!=null?'$'+m.out:'—'}</td>`+
      `<td class="n">${fenetre(m.ctx)}</td></tr>`).join('')+'</tbody>';
}

function plans(){
  const r=D.plans.filter(p=>p.price_usd_month!=null)
                 .sort((a,b)=>a.price_usd_month-b.price_usd_month);
  if(!r.length)return empty('Aucun forfait au catalogue.');
  const W=940,L=250,R=176,BH=27,H=r.length*BH+56;
  const max=Math.max(...r.map(p=>p.eur_ttc||0))*1.08||1;
  const sv=mk('svg',{viewBox:`0 0 ${W} ${H}`,width:W,role:'group',
    'aria-label':'Forfaits mensuels, montants débités en France'});
  const x=v=>L+v/max*(W-L-R);
  for(let i=0;i<=4;i++){const v=max*i/4;
    sv.append(mk('line',{x1:x(v),x2:x(v),y1:30,y2:H-20,class:'gl'}));
    const t=mk('text',{x:x(v),y:22,'text-anchor':'middle',class:'ax'});
    t.textContent=v.toFixed(0)+' €';sv.append(t);}
  [['HT (pro, autoliquidation)','--s3',0],['TTC (particulier)','--s1',196]]
    .forEach(([lb,c,off])=>{
    sv.append(mk('circle',{cx:L+off,cy:12,r:4,fill:cv(c)}));
    const t=mk('text',{x:L+off+8,y:16,class:'ax'});t.textContent=lb;sv.append(t);});
  r.forEach((p,i)=>{const y=34+i*BH,g=mk('g');
    const lb=mk('text',{x:L-9,y:y+15,'text-anchor':'end',class:'lbl'});
    lb.textContent=`${p.product} · ${p.name}`.slice(0,36);g.append(lb);
    if(p.eur_ttc)g.append(mk('rect',{x:L,y:y+3,width:Math.max(2,x(p.eur_ttc)-L),height:16,
      rx:4,fill:cv('--s1'),opacity:.28}));
    if(p.eur_ht)g.append(mk('rect',{x:L,y:y+3,width:Math.max(2,x(p.eur_ht)-L),height:16,
      rx:4,fill:cv('--s3')}));
    const vt=mk('text',{x:W-R+7,y:y+15,class:'val'});
    vt.textContent=p.price_usd_month===0?'gratuit':
      `${p.eur_ht} € HT · ${p.eur_ttc} € TTC`;g.append(vt);
    wire(g,`<b>${esc(p.vendor)} — ${esc(p.product)} ${esc(p.name)}</b>`+
      `affiché ${p.price_usd_month} $/mois${p.per_seat?' par siège':''}<br>`+
      `pro (autoliquidation) : <b>${p.eur_ht} € HT</b><br>`+
      `particulier (TVA 20 %) : <b>${p.eur_ttc} € TTC</b>`+
      (p.credits_usd_month?`<br>crédits inclus : ${p.credits_usd_month} $/mois`:'')+
      (p.price_usd_month_annual?`<br>engagement annuel : ${p.price_usd_month_annual} $/mois`:'')+
      `<br>${esc(p.includes||'')}`);
    sv.append(g);});
  $('#chart').innerHTML='';$('#chart').append(sv);
  $('#caveat').innerHTML='<div class="note"><b>Deux régimes de facturation.</b> '+
    'Un professionnel qui renseigne son numéro de TVA intracommunautaire est facturé '+
    'en autoliquidation (0 % débité) : il paie le montant HT. Un particulier paie la '+
    'TVA française de 20 %. Les euros sont calculés au taux de '+
    `${D.fx.usd_eur} $/€, lui-même ${D.fx.status==='verified'?'vérifié':'NON vérifié'}.</div>`;
  $('#tbl').innerHTML='<thead><tr><th>Éditeur</th><th>Forfait</th><th class="n">Affiché</th>'+
    '<th class="n">€ HT (pro)</th><th class="n">€ TTC</th><th>Inclus</th></tr></thead><tbody>'+
    r.map(p=>`<tr><td>${esc(p.vendor)}</td><td>${esc(p.product)} ${esc(p.name)}</td>`+
      `<td class="n">$${p.price_usd_month}${p.per_seat?'/u':''}</td>`+
      `<td class="n">${p.eur_ht} €</td><td class="n">${p.eur_ttc} €</td>`+
      `<td>${esc(p.includes||'—')}</td></tr>`).join('')+'</tbody>';
}

// Deux façons de croiser coût et performance, sous un même bouton : le coût
// réellement mesuré quand le benchmark le publie, le prix catalogue sinon. Les
// deux ne se valent pas — chaque vue le dit dans sa note de lecture.
const coutPerf=()=>mesure(bsel.value)?frontier():price();
const DRAW={rank,frontier:coutPerf,budget,harness,time,cover,api,plans};

// Toutes les vues ne s'appliquent pas à tous les benchmarks : le coût mesuré et
// le nom du harnais ne sont publiés que par une minorité d'entre eux. Proposer
// un bouton qui ne peut rien afficher se lit comme une panne — on le désactive
// et on dit où la vue existe.
const EXIGE={budget:'le coût mesuré de chaque run',
             harness:"le nom du harnais utilisé"};
const mesure=b=>D.scores.some(s=>s.b===b&&s.c!=null&&s.c>0);
function dispo(k,b){
  b=b||bsel.value;
  // Le coût mesuré n'existe que sur quelques benchmarks, mais le prix catalogue
  // existe pour tout modèle tarifé : la vue reste donc ouverte, et dit lequel
  // des deux elle montre.
  if(k==='frontier')
    return mesure(b)||D.scores.some(s=>s.b===b&&D.prices[s.m]);
  if(k==='budget')return mesure(b);
  if(k==='harness'){
    const vus=new Map();
    for(const s of D.scores){
      if(s.b!==b||!s.h)continue;
      if(!vus.has(s.m))vus.set(s.m,new Set());
      vus.get(s.m).add(s.h);
      if(vus.get(s.m).size>1)return true;   // il faut deux harnais pour comparer
    }
    return false;
  }
  return true;
}
// Un filtre qui n'agit sur rien ne doit pas être affiché : la matrice de
// couverture montre TOUS les benchmarks, les vues tarifaires n'en dépendent
// d'aucun. Laisser le sélecteur visible laissait croire qu'il agissait.
const CTRL={rank:'blet',frontier:'blet',budget:'blet',harness:'blet',time:'blet',
            cover:'lt',api:'lt',plans:''};
function majControles(){
  const c=CTRL[K]??'blet';
  bsel.closest('label').hidden=!c.includes('b');
  lsel.closest('label').hidden=!c.includes('l');
  $('#llic').closest('label').hidden=!c.includes('l');
  const effs=new Set(D.scores.filter(s=>s.b===bsel.value&&s.ef).map(s=>s.ef));
  [...$('#eff').options].forEach(o=>{o.hidden=!!o.value&&!effs.has(o.value);});
  if($('#eff').value&&!effs.has($('#eff').value)){$('#eff').value='';$('#eff').dispatchEvent(new Event('change'));}
  $('#eff').closest('label').hidden=!c.includes('e')||!effs.size;
  $('#top').closest('label').hidden=!c.includes('t');
  $('#budwrap').hidden=(K!=='budget');
}
// Une vue qui ne peut rien montrer n'est pas proposée : la phrase au-dessus des
// boutons dit ce que le benchmark publie, donc pourquoi certaines vues manquent.
let LC='rank', AK='rank', REPLI='';
function majBoutons(){
  const b=bsel.value, c=aCout(b), h=nbHarnais(b);
  if(LC==='rank'&&!dispo(AK)){REPLI=$('#kind').querySelector(`[data-k="${AK}"]`).textContent;AK='rank';}
  if(LC==='rank')K=AK;
  [...$('#kind').children].forEach(btn=>{btn.hidden=!dispo(btn.dataset.k);
    btn.setAttribute('aria-pressed',String(btn.dataset.k===AK));});
  const iso=dispo('harness',b);
  const pub=[c&&'le coût mesuré de chaque essai',h>1&&`le nom du harnais (${h} différents)`].filter(Boolean);
  const manque=[!c&&'pas de coût mesuré : le coût × performance utilise le prix catalogue, et la vue budget est absente',
    h<2?"un seul harnais ou aucun : pas d'effet du harnais"
      :!iso&&"aucun modèle n'y est mesuré dans deux harnais : l'effet du harnais n'est pas isolable"].filter(Boolean);
  $('#bpub').innerHTML=(REPLI?`La vue « ${esc(REPLI)} » n'existe pas pour ce benchmark : retour au score. `:'')+
    (pub.length?`<b>${esc(b)}</b> publie ${pub.join(' et ')}.`:`<b>${esc(b)}</b> publie le score seul.`)+
    (manque.length?` Ici : ${manque.join(' ; ')}.`:'');
  REPLI='';
}
function majSous(){
  const r=LC==='rank';
  $('#vuewrap').hidden=!r;$('#l-bench').hidden=LC!=='bench';$('#l-lede').hidden=!r;
  $('#l-panel').hidden=LC==='bench';
  $('#l-api').hidden=LC!=='api';
  if(!r)K=LC;
}
function draw(){majSous();if(LC==='bench')return;majBoutons();majControles();DRAW[K]();}
$('#kind').addEventListener('click',e=>{const b=e.target.closest('button');
  if(!b||b.hidden)return;
  AK=b.dataset.k;draw();});
$('#llm-cat').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  LC=b.dataset.l;[...$('#llm-cat').children].forEach(x=>
    x.setAttribute('aria-pressed',String(x===b)));
  draw();});
// Lien depuis une fiche harnais : ouvre le benchmark sur la vue « effet du harnais ».
function allerBench(nom,vue){
  showSection('mesures',true);
  LC='rank';[...$('#llm-cat').children].forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.l==='rank')));
  bsel.value=nom;bsel.dispatchEvent(new Event('change'));
  AK=vue;draw();markB();
}
[bsel,lsel,$('#llic'),$('#top'),$('#eff'),$('#bud')].forEach(el=>el.addEventListener('change',draw));

// ── navigation par onglets ────────────────────────────────────────────────
const SEC=['mesures','harnais','passerelles','ocr','dm','slm','methode','fiche'];
function showSection(name,remonter){
  CUR=name;
  SEC.forEach(x=>{const el=$('#s-'+x);if(el)el.hidden=(x!==name);});
  [...$('#nav').children].forEach(b=>
    b.setAttribute('aria-selected',String(b.dataset.s===name)));
  $('#metb').setAttribute('aria-pressed',String(name==='methode'));
  if(name==='mesures')draw();
  if(remonter){
    const doux=!matchMedia('(prefers-reduced-motion: reduce)').matches;
    $('#nav').scrollIntoView({block:'start',behavior:doux?'smooth':'auto'});
  }
  try{if(name!=='fiche')localStorage.setItem('tandem.section',name);}catch(e){}
}
$('#nav').addEventListener('click',e=>{const b=e.target.closest('button');
  if(b)showSection(b.dataset.s,true);});
$('#metb').addEventListener('click',()=>showSection('methode',true));

$('#met-cat').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  [...$('#met-cat').children].forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
  ['regles','etat'].forEach(k=>{$('#m-'+k).hidden=(k!==b.dataset.m);});});

// ── fiches outils, groupées par catégorie ─────────────────────────────────
const CATL={ide_fork:'IDE dérivés',vscode_extension:'Extensions VS Code',
 desktop_app:'Applications desktop',cli_agent:'Agents CLI',
 gateway:'Agrégateurs cloud',local_server:'Serveurs locaux'};
const CATD={
 ide_fork:"Éditeurs complets, généralement dérivés de VS Code, où l'IA est intégrée au cœur de l'outil.",
 vscode_extension:"Greffons installés dans un VS Code ou un JetBrains standard : on garde son éditeur.",
 desktop_app:"Applications autonomes, hors éditeur de code, disposant d'un accès aux fichiers locaux.",
 cli_agent:"Agents pilotés depuis le terminal, au plus près du dépôt Git.",
 gateway:"Un point d'accès unique à plusieurs laboratoires, avec une seule clé d'API.",
 local_server:"Exécution des modèles sur la machine de l'utilisateur, exposée en API compatible OpenAI."};

// Harnais nommés dans les scores, rapprochés des fiches par leur nom normalisé.
// CursorBench est exclu : son harnais « Cursor » est supposé, pas publié.
const norm=x=>String(x||'').toLowerCase().replace(/[^a-z0-9]/g,'');
const H_ALIAS={codex:'codexcli'};
const mesuresDe=t=>{const n=norm(t.name);
  return [...new Set(D.scores.filter(s=>s.h&&s.b!=='CursorBench'&&
    (H_ALIAS[norm(s.h)]||norm(s.h))===n).map(s=>s.b))].sort();};
function carteOutil(t){
  const caps=[t.byok&&'BYOK',t.local_models&&'modèles locaux',t.mcp&&'MCP',t.free&&'gratuit']
    .filter(Boolean);
  const pl=(t.plans||[]).map(id=>D.plans.find(p=>p.id===id)).filter(Boolean);
  const c=t.compliance||{};
  const cf=[c.zero_data_retention&&'rétention zéro',c.self_hosted&&'auto-hébergeable',
    c.sso&&'SSO',c.audit_logs&&"journaux d'audit",
    c.data_residency==='local'&&'données locales'].filter(Boolean);
  return `<div class="bc">
   <h3>${esc(t.name)}</h3>
   <p style="color:var(--ink-3);font-size:11.5px;margin:2px 0 7px">${esc(t.vendor||'—')}</p>
   <p>${esc(t.note||'')}</p>
   ${caps.length?`<p style="margin-top:8px">${caps.map(x=>`<span class="tag">${x}</span>`).join(' ')}</p>`:''}
   ${t.serves_openai_api?`<p style="margin-top:7px;font-size:12px;color:var(--ink-2)">
     Endpoint : <code>${esc(t.serves_openai_api)}</code></p>`:''}
   ${pl.length?`<p style="margin-top:8px;font-size:12px;color:var(--ink-2)">
     ${pl.map(x=>`${esc(x.name)} — ${x.price_usd_month===0?'gratuit':
       x.eur_ht+' € HT'+(x.per_seat?'/siège':'')}`).join(' · ')}</p>`:''}
   ${cf.length?`<p style="margin-top:9px;padding-top:9px;border-top:1px solid var(--line)">
     <span style="color:var(--ink-3);font-size:10.5px;text-transform:uppercase;
     letter-spacing:.06em">Conformité</span><br>
     ${cf.map(x=>`<span class="tag">${x}</span>`).join(' ')}</p>`:''}
   ${(m=>m.length?`<p class="mes">Mesuré sur ${m.map(b=>
     `<a data-bench="${esc(b)}" tabindex="0">${esc(b)}</a>`).join(', ')}</p>`:'')(mesuresDe(t))}
   ${(t.url||t.repo_url)?`<p style="margin-top:10px;font-size:12px">
     ${t.url?`<a href="${esc(t.url)}" rel="noopener">site officiel</a>`:''}
     ${t.url&&t.repo_url?' · ':''}
     ${t.repo_url?`<a href="${esc(t.repo_url)}" rel="noopener">dépôt</a>`:''}</p>`:''}
  </div>`;
}

// Propriétés cumulables : un outil reste affiché s'il les a TOUTES.
const PROPS=[['free','Gratuit',"Utilisable sans payer l'éditeur, sans limite de durée"],
 ['byok','BYOK',"Bring your own key : on branche sa propre clé d'API (Anthropic, OpenAI, OpenRouter…) au lieu de l'abonnement de l'éditeur"],
 ['mcp','MCP',"Model Context Protocol : l'outil se connecte à des serveurs d'outils externes"],
 ['local_models','Modèles locaux',"Peut utiliser un modèle qui tourne sur votre machine (Ollama, LM Studio…)"]];
const ETAT={'#har':{cat:null,props:new Set()},'#pas':{cat:null,props:new Set()}};
function rendreCouche(cible,couche,ordre,filtre){
  const el=$(cible);let html='';
  if(filtre!==undefined)ETAT[cible].cat=filtre;
  filtre=ETAT[cible].cat;const pr=ETAT[cible].props;
  if(pr.size){const tous=D.tools.filter(t=>t.layer===couche&&(!filtre||t.category===filtre));
    const ok=tous.filter(t=>[...pr].every(k=>t[k]===true));
    const inc=tous.filter(t=>[...pr].some(k=>t[k]==null)).length;
    html+=`<p class="lede" style="font-size:12.5px">${ok.length} outil${ok.length>1?'s':''} sur ${tous.length}`+
      (inc?` · ${inc} non renseigné${inc>1?'s':''} pour ce critère, donc absent${inc>1?'s':''} de la liste`:'')+'.</p>';}
  ordre.filter(c=>!filtre||c===filtre).forEach(cat=>{
    const items=D.tools.filter(t=>t.layer===couche&&t.category===cat&&[...pr].every(k=>t[k]===true))
      .sort((a,b)=>a.name.localeCompare(b.name,'fr',{sensitivity:'base'}));
    if(!items.length)return;
    html+=`<h3 class="grp">${CATL[cat]}<span class="c">${items.length} outil${
      items.length>1?'s':''}</span></h3>
      <p class="lede" style="font-size:13px">${CATD[cat]}</p>
      <div class="bl">${items.map(carteOutil).join('')}</div>`;
  });
  el.innerHTML=html;
}

// Sélecteur de catégorie : évite de faire défiler toute la couche pour
// atteindre une famille d'outils.
function brancherCategories(idBoutons,cible,couche,ordre){
  const bar=$(idBoutons);
  const dispo=ordre.filter(c=>D.tools.some(t=>t.layer===couche&&t.category===c));
  bar.innerHTML=`<button data-c="" aria-pressed="true">Toutes</button>`+
    dispo.map(c=>`<button data-c="${c}" aria-pressed="false">${CATL[c]}</button>`).join('');
  bar.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
    [...bar.children].forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
    rendreCouche(cible,couche,ordre,b.dataset.c||null);});
  const pb=$(idBoutons.replace('-cat','-prop'));
  pb.innerHTML=PROPS.map(([k,l,t])=>`<button data-p="${k}" aria-pressed="false" title="${esc(t)}">${l}</button>`).join('');
  pb.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
    const on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',String(on));
    ETAT[cible].props[on?'add':'delete'](b.dataset.p);rendreCouche(cible,couche,ordre);});
}

// ── Passerelles : comparatif par critère ──────────────────────────────────
const GWC=[['cache','Cache'],['limites_debit','Limites de débit'],['journaux','Journaux et coûts'],
  ['failover','Bascule auto'],['mcp_passerelle','Passerelle MCP'],['byok','BYOK'],['local_models','Modèles locaux']];
const HEB={auto:'à héberger',heberge:'en ligne',les_deux:'les deux'};
const gwv=(t,k)=>k==='byok'||k==='local_models'?t[k]:(t.gw||{})[k];
const ico=(v,src)=>{const m=v===true?'<b class="oui">✓</b>':v===false?'<span class="non">✗</span>':'<span class="nd" title="non documenté">—</span>';
  return src?`<a href="${esc(src)}" target="_blank" rel="noopener noreferrer" class="gl">${m}</a>`:m;};
const PGF={libre:false,auto:false};
function cmpPas(){
  let L=D.tools.filter(t=>t.layer===2&&t.category==='gateway'&&t.gw);
  if(PGF.libre)L=L.filter(t=>t.gw.licence&&t.gw.licence!=='proprietaire');
  if(PGF.auto)L=L.filter(t=>t.gw.hebergement&&t.gw.hebergement!=='heberge');
  L.sort((a,b)=>a.name.localeCompare(b.name,'fr'));
  $('#pas-cmp').innerHTML=`<div class="seg props" id="pas-cf"><button data-f="libre" aria-pressed="${PGF.libre}">Code libre</button>`+
    `<button data-f="auto" aria-pressed="${PGF.auto}">Auto-hébergeable</button></div>`+
    `<div class="tw ot"><table class="cmp"><thead><tr><th>Passerelle</th><th>Hébergement</th><th>Licence</th><th>Marge sur les jetons</th>`+
    GWC.map(([,l])=>`<th class="c">${l}</th>`).join('')+`</tr></thead><tbody>`+
    L.map(t=>{const g=t.gw,sr=g.sources||{};
      return `<tr><td><b>${lien(t.url||t.repo_url,esc(t.name))}</b><small>${esc((t.vendor||'').replace(/\s*\(open-source\)/,''))}</small></td>`+
        `<td>${esc(HEB[g.hebergement]||'—')}</td><td>${g.licence?esc(g.licence):'—'}</td>`+
        `<td class="mg">${g.marge?(sr.marge?`<a href="${esc(sr.marge)}" target="_blank" rel="noopener noreferrer" class="gl">${esc(g.marge)}</a>`:esc(g.marge)):'—'}</td>`+
        GWC.map(([k])=>`<td class="c">${ico(gwv(t,k),sr[k])}</td>`).join('')+'</tr>';}).join('')+
    `</tbody></table></div><p class="fn">${L.length} passerelles. Une case « — » veut dire que la documentation de l’éditeur ne le dit pas : ce n’est pas un « non ». Cliquer une coche ouvre la page qui l’établit.</p>`;
  $('#pas-cf').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
    PGF[b.dataset.f]=!PGF[b.dataset.f];cmpPas();});}
$('#pas-vue').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  [...$('#pas-vue').children].forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
  const c=b.dataset.v==='cmp';$('#pas-cmp').hidden=!c;$('#pas').hidden=c;$('#pas-filtres').hidden=c;
});
const ORD_H=['desktop_app','vscode_extension','ide_fork','cli_agent'];
const ORD_P=['gateway','local_server'];
rendreCouche('#har',1,ORD_H,null);
rendreCouche('#pas',2,ORD_P,null);
brancherCategories('#har-cat','#har',1,ORD_H);
brancherCategories('#pas-cat','#pas',2,ORD_P);
['#har','#pas'].forEach(q=>$(q).addEventListener('click',e=>{const a=e.target.closest('a[data-bench]');
  if(a)allerBench(a.dataset.bench,'rank');}));
// Les écartés des couches 1 et 2 sont dans une seule liste du catalogue.
const ECART_PAS=new Set(['tgi','tensorrt-llm','requesty','portkey','koboldcpp',
  'foundry-local','omniroute','relais-abonnements']);
const carteEcart=e=>`<div class="bc"><h3>${esc(e.name)}</h3><p class="au" style="color:var(--ink-3);font-size:11.5px">${esc(e.vendor||'')}</p><p>${esc(e.reason)}</p></div>`;
[['#har',false],['#pas',true]].forEach(([q,pas])=>{
  const L=D.tools_ecartes.filter(e=>ECART_PAS.has(e.id)===pas);
  $(q+'-ej').textContent=`Outils écartés (${L.length}) — et pourquoi`;
  $(q+'-el').innerHTML=L.map(carteEcart).join('');});

// ── modèles & tarifs ──────────────────────────────────────────────────────
(function(){
  const parLab=new Map();
  D.priced_models.forEach(m=>{if(!parLab.has(m.lab))parLab.set(m.lab,[]);
    parLab.get(m.lab).push(m);});
  const nomLab=id=>(D.labs_full.find(l=>l.id===id)||{}).name||id;
  let html='';
  [...parLab.entries()].sort((a,b)=>nomLab(a[0]).localeCompare(nomLab(b[0]))).forEach(([lab,ms])=>{
    const L=D.labs_full.find(l=>l.id===lab)||{};
    html+=`<h3 class="grp">${esc(nomLab(lab))}<span class="c">${ms.length} tarif${
      ms.length>1?'s':''} relevé${ms.length>1?'s':''}${L.country?' · '+esc(L.country):''}</span></h3>
     <div class="tw" style="max-height:none"><table>
     <thead><tr><th>Modèle</th><th>Identifiant API</th><th>Rôle</th>
     <th class="n">Entrée<br><span class="u">$ / 1M jetons</span></th>
     <th class="n">Cache<br><span class="u">$ / 1M jetons</span></th>
     <th class="n">Sortie<br><span class="u">$ / 1M jetons</span></th>
     <th class="n">Entrée<br><span class="u">€ HT / 1M jetons</span></th>
     <th class="n">Fenêtre<br><span class="u">jetons</span></th></tr></thead><tbody>`;
    // Les générations récentes d'abord : c'est ce qu'on vient voir. Le tri
    // alphabétique mettait Qwen3.5 au-dessus de Qwen3.8, et le tri par prix
    // noyait le flagship au milieu de la liste.
    // La génération se lit sur le NOM COMMERCIAL, pas sur l'identifiant : chez
    // Mistral celui-ci encode une date (`mistral-medium-2604`), et le tri plaçait
    // Large 4 derrière Medium 3.5 en croyant comparer 4 à 2604.
    // Pas de repli sur l'identifiant : « Codestral » n'a pas de numéro de version,
    // et retomber sur `codestral-2508` le faisait passer pour une version 2508.
    // Un modèle sans version au nom se range en fin de liste, ce qui est exact.
    const gen=x=>{const n=(String(x.name||'').match(/\d+(?:\.\d+)?/g)||[])
      .slice(0,2).map(Number);
      while(n.length<2)n.push(0);return n;};
    ms.sort((a,b)=>{const g=gen(a),h=gen(b);
      return (h[0]-g[0])||(h[1]-g[1])||(b.in-a.in);}).forEach(m=>{
      html+=`<tr><td><b>${esc(m.name)}</b></td><td><code style="font-size:11px">${
        esc(m.api_id||'—')}</code></td><td>${esc(m.role||'—')}</td>
        <td class="n">$${m.in}</td><td class="n">${m.cached!=null?'$'+m.cached:'—'}</td>
        <td class="n">$${m.out!=null?m.out:'—'}</td>
        <td class="n">${(m.in*D.fx.usd_eur).toFixed(3).replace('.',',')} €</td>
        <td class="n">${m.ctx_src
          ?`<a href="${esc(m.ctx_src)}" rel="noopener" title="source de la fenêtre">${fenetre(m.ctx)}</a>`
          :fenetre(m.ctx)}</td></tr>`;
      const notes=[m.offpeak&&`heures creuses : $${m.offpeak.input_per_1m} / $${m.offpeak.output_per_1m}`,
        m.promo,m.tier].filter(Boolean);
      if(notes.length)html+=`<tr><td colspan="8" style="color:var(--ink-3);font-size:11.5px;
        padding-top:0;border-bottom:1px solid var(--line)">↳ ${esc(notes.join(' · '))}</td></tr>`;
    });
    html+=`</tbody></table></div>
     ${L.pricing_url?`<p style="font-size:12px;margin-top:6px"><a href="${esc(L.pricing_url)}"
       rel="noopener">page tarifaire officielle</a></p>`:''}`;
  });
  $('#mod').innerHTML=html;
})();

// ── méthode ───────────────────────────────────────────────────────────────
$('#meth').innerHTML=[
 ['Un score appartient à un triplet',
  "Modèle, harnais et effort de raisonnement. Le catalogue recense "+
  new Set(D.scores.map(s=>s.h).filter(Boolean)).size+" harnais distincts. "+ECART+
  " Aucun classement n'est publié sans son harnais, quand le benchmark le nomme."],
 ['Aucun chiffre sans source',
  "Chaque tarif porte l'URL réellement consultée, la date du relevé et un niveau de "+
  "provenance. En cas de doute, le champ reste vide plutôt que rempli d'une valeur plausible."],
 ["L'incertitude fait partie de la donnée",
  "Deux modèles dont les intervalles de confiance à 95 % se chevauchent sont à égalité. "+
  "Le validateur refuse les classements qui l'ignorent."],
 ['Le coût se mesure, il ne se déduit pas',
  "Le prix au token ne permet pas de comparer deux niveaux d'effort : le tarif est identique, "+
  "seule la consommation change. Les vues de coût n'utilisent que des dépenses réellement "+
  "mesurées pendant les runs."],
 ['Les trous sont affichés, jamais comblés',
  "Un modèle non mesuré sur un benchmark reste vide. La vue Couverture montre les absences "+
  "en pointillés plutôt que de les interpoler."],
 ['Une disparition est une information',
  "Un outil dont le dépôt est archivé sort de cette page : un projet qui n'est plus maintenu "+
  "n'a pas à être recommandé. Sa fiche reste au catalogue, avec la date de son dernier commit — "+
  "savoir qu'un outil est mort compte, mais c'est une information de suivi, pas de choix."],
].map(([t,d])=>`<div class="bc"><h3>${esc(t)}</h3><p>${d}</p></div>`).join('');

// ── curseur de taille, commun aux onglets (paliers en milliards de paramètres) ──
// 36 couvre les « 35B » dont le compte exact des poids dépasse 35.
const TAI=[1,2,3,4,5,8,10,12,15,20,25,30,36];
const taiMax=el=>{const i=Math.min(+el.value,TAI.length-1);el.nextElementSibling.value=i===TAI.length-1&&el.dataset.tout?'Toutes':'≤ '+Math.min(TAI[i],35)+' Md';return i===TAI.length-1&&el.dataset.tout?Infinity:TAI[i];};
document.querySelectorAll('.rg input').forEach(el=>{el.max=TAI.length-1;el.value=TAI.length-1;});

// ── OCR ───────────────────────────────────────────────────────────────────
const O=D.ocr, OE=Object.fromEntries(O.entries.map(e=>[e.id,e]));
const LCL={libre:'libre',conditions:'sous conditions',non_commercial:'non commercial',
 non_declaree:'licence non déclarée',exclue_ue:'exclue de l’UE',proprietaire:'propriétaire'};
const FAML={modele:'modèle',moteur:'moteur',chaine:'chaîne'};
const lchip=c=>c?`<span class="lc lc-${c}" title="${esc(O.classes[c]||'')}">${LCL[c]}</span>`:'';
const PROVL={officiel:"mesuré par l'auteur du benchmark",editeur:"publié par l'éditeur du modèle",
 tiers:'mesuré par un tiers'};
const obsel=$('#obench');
O.benchmarks.forEach(b=>obsel.add(new Option(`${b.nom} — ${b.categorie}`,b.id)));
// Taille lue seulement quand la fiche l'écrit en tête (« 0.9B », « 650M ») ; sinon inconnue.
const ocrTaille=e=>{const m=String(e.parametres||'').match(/^~?(\d+(?:\.\d+)?)([BM])\b/);
  return m?(+m[1])/(m[2]==='M'?1000:1):null;};
function ocrRank(){
  const b=O.benchmarks.find(x=>x.id===obsel.value), lic=$('#olic').value, gen=$('#ogen').value==='1';
  const tmax=taiMax($('#otai'));
  let r=O.scores.filter(x=>x.benchmark===b.id).filter(x=>{
    const e=OE[x.entry];
    if(tmax!==Infinity&&!(e&&ocrTaille(e)!=null&&ocrTaille(e)<=tmax))return false;
    if(!e)return x.type==='generaliste'?gen:!lic;
    return !lic||e.licence_classe==='libre'||(lic==='gratuit'&&e.licence_classe==='conditions');});
  r.sort((a,c)=>c.score-a.score);
  if(+$('#otop').value)r=r.slice(0,+$('#otop').value);
  $('#obars').innerHTML=r.map(x=>{const e=OE[x.entry];
    const sub=e?`${FAML[e.famille]} · ${lchip(e.licence_classe)}`:
      (x.type==='generaliste'?'modèle généraliste':'hors catalogue');
    const jp=e&&b.juge_et_partie.includes(e.id)?' <b class="jp" title="Classé par l’auteur du benchmark, qui publie aussi ce modèle">⚖</b>':'';
    const tip=`${PROVL[x.provenance]} — ${x.measured_by}`;
    return `<div class="orow${x.type==='generaliste'?' gen':''}"><div class="nm">${esc(x.model)}${jp}<small>${sub}</small></div>
      <div class="tr" title="${esc(tip)}"><i class="ob p-${x.provenance}" style="width:${Math.max(0,Math.min(100,x.score))}%"></i></div>
      <div class="v"><a href="${esc(x.source_url)}" rel="noopener" title="${esc(tip)}">${x.score.toFixed(1)}</a></div></div>`;}).join('')
    ||'<p class="empty">Aucun score pour ce filtre.</p>';
  const top=r.filter(x=>x.provenance==='officiel');
  $('#onote').innerHTML=`<div class="note"><b>Comment lire.</b> Score ${esc(b.unite)}, plus haut = mieux. `+
    `Classement officiel mis à jour le ${esc(b.mis_a_jour||'—')} (<a href="${esc(b.classement)}" rel="noopener">source</a>). `+
    `Les barres pleines viennent du classement officiel ; les barres hachurées ou vides sont des chiffres publiés `+
    `ailleurs, à prendre avec prudence et à ne pas comparer finement aux premières.`+
    (top.length>1&&top[0].score-top[1].score<1?` Les deux premiers du classement officiel sont à moins d'un point, sans intervalle de confiance publié : pas de vainqueur.`:'')+
    (b.conflit_note?` <b class="jp">⚖</b> ${esc(b.conflit_note)}`:'')+'</div>';
  document.querySelectorAll('#ogl .bc').forEach(c=>c.classList.toggle('on',c.dataset.b===b.id));
}
['#obench','#olic','#ogen','#otop'].forEach(k=>$(k).addEventListener('change',ocrRank));
$('#otai').addEventListener('input',ocrRank);
$('#ogl').innerHTML=O.benchmarks.map(b=>`<details class="bc" data-b="${esc(b.id)}"><summary>
  <h3>${esc(b.nom)}</h3><p><span class="fam">${esc(b.categorie)}.</span> ${esc(b.court)}</p>
  <span class="mo">▸ En savoir plus</span></summary><p class="au">${esc(b.auteur)}</p><dl>
  <dt>Ce qu'il évalue</dt><dd>${esc(b.evalue)}</dd><dt>Comment</dt><dd>${esc(b.comment)}</dd>
  <dt>Pour choisir un outil</dt><dd>${esc(b.pourquoi)}</dd></dl>
  <p><a href="${esc(b.classement)}" rel="noopener">Classement</a> · <a href="${esc(b.article)}" rel="noopener">Article</a></p></details>`).join('');
$('#ogv').addEventListener('click',e=>{const v=e.target.closest('button');if(!v)return;
  $('#ogv').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===v)));
  document.querySelectorAll('#ogl details').forEach(d=>d.open=v.dataset.v==='1');});
$('#orj').textContent=`Benchmarks écartés (${O.rejected.length}) — et pourquoi`;
$('#orlist').innerHTML=O.rejected.map(b=>`<div class="bc"><h3>${esc(b.benchmark)}</h3><p>${esc(b.motif)}</p></div>`).join('');
ocrRank();

const fiche=(k,id,t)=>`<a href="#fiche/${k}/${encodeURIComponent(id)}">${t}</a>`;
const lien=(u,t)=>u?`<a href="${esc(u)}" rel="noopener">${t}</a>`:'';
// Structure interne, lue dans le config.json de l'éditeur : affichée ici, donc lisible hors ligne.
const TCOUCHE={full_attention:'attention complète',linear_attention:'attention linéaire',sliding_attention:'fenêtre glissante'};
const struct=e=>{const s=e.structure;if(!s||s.statut!=='lu')return '';
  const n=v=>v.toLocaleString('fr-FR'),L=[];
  if(s.couches)L.push(`${s.couches} couches`+(s.taille_cachee?` · taille cachée ${n(s.taille_cachee)}`:''));
  if(s.tetes)L.push(`${s.tetes} têtes`+(s.tetes_kv?` (${s.tetes_kv} clé-valeur)`:''));
  if(s.experts)L.push(`${n(s.experts)} experts`+(s.experts_actifs?` dont ${s.experts_actifs} actifs par jeton`:''));
  if(s.types_de_couches)L.push(Object.entries(s.types_de_couches).map(([k,v])=>`${v} ${TCOUCHE[k]||esc(k)}`).join(' · '));
  if(s.vocabulaire)L.push(`vocabulaire ${n(s.vocabulaire)}`);
  return L.length?L.map(x=>`<small>${x}</small>`).join('')+`<small><a href="${esc(s.source)}" rel="noopener" title="Valeurs recopiées du fichier de l’éditeur (dépôt ${esc(s.depot)})">config.json · ${esc(s.depot.split('/')[1])}</a></small>`:'';};
// Service tiers (Embedl), en ligne seulement : rien n'est chargé, le lien ne s'ouvre qu'au clic.
// Dépôts de modèles Hugging Face uniquement (https://huggingface.co/org/depot, ni datasets ni Space).
const hfv=u=>{const p=(u||'').split('/');
  return p.length===5&&p[0]==='https:'&&p[2]==='huggingface.co'&&p[3]&&p[4]&&!/[?#]/.test(p[4])
    ?`https://hfviewer.com/${esc(p[3])}/${esc(p[4])}`:null;};
const archi=u=>{const v=hfv(u);
  return v?` <span style="white-space:nowrap">· <a href="${v}" target="_blank" rel="noopener noreferrer" title="Graphe d’architecture sur hfviewer.com : service tiers, en ligne ; la première ouverture d’un modèle peut prendre quelques minutes">architecture ↗</a></span>`:'';};
const licCell=e=>`${lchip(e.licence_classe)}<small>${esc(e.licence)}</small>${e.licence_note?`<small>${esc(e.licence_note)}</small>`:''}`;
const frCell=e=>`${e.francais?'oui':'non cité'}${e.francais_note?`<small>${esc(e.francais_note)}</small>`:''}`;
const parNom=(a,c)=>a.nom.localeCompare(c.nom,'fr');
let OFL='';
function ocrModeles(){
  const L=O.entries.filter(e=>e.famille==='modele'&&(!OFL||e.licence_classe===OFL)).sort(parNom);
  $('#otm').innerHTML='<thead><tr><th>Modèle</th><th>Éditeur</th><th>Taille</th><th>Licence</th>'+
    '<th>Français</th><th>Pour le faire tourner</th><th>Sortie</th></tr></thead><tbody>'+
    L.map(e=>`<tr><td><b>${fiche('ocr',e.id,esc(e.nom))}</b><small>${esc(e.sortie||'')}${archi(e.url)}</small></td>
      <td>${esc(e.editeur)}</td><td>${esc(e.parametres||'—')}${struct(e)}</td><td>${licCell(e)}</td>
      <td>${frCell(e)}</td><td>${esc((e.inference||[]).join(', ')||'—')}</td>
      <td><small>${esc(e.sortie_format||'—')}</small></td></tr>`).join('')+'</tbody>';
}
const cls=[...new Set(O.entries.filter(e=>e.famille==='modele').map(e=>e.licence_classe))];
$('#ofl').innerHTML=`<button data-l="" aria-pressed="true">Toutes (${O.entries.filter(e=>e.famille==='modele').length})</button>`+
  Object.keys(LCL).filter(c=>cls.includes(c)).map(c=>`<button data-l="${c}" aria-pressed="false">${LCL[c]} (${
    O.entries.filter(e=>e.famille==='modele'&&e.licence_classe===c).length})</button>`).join('');
$('#ofl').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  OFL=b.dataset.l;$('#ofl').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));ocrModeles();});
ocrModeles();
const outilRow=(e,chaine)=>`<tr><td><b>${fiche('ocr',e.id,esc(e.nom))}</b><small>${esc(e.editeur)}</small></td>
  <td>${licCell(e)}</td><td>${frCell(e)}</td>
  <td>${e.gpu_requis?'GPU requis':'CPU possible'}${e.materiel_note?`<small>${esc(e.materiel_note)}</small>`:''}</td>
  ${chaine?`<td><small>${esc(e.ocr_defaut||'—')}</small></td>`:''}
  <td class="n">${e.etoiles?e.etoiles.toLocaleString('fr-FR'):'—'}<small>${esc(e.derniere_version||'')} ${esc(e.derniere_version_date||'')}</small></td></tr>`;
const outilHead=chaine=>'<thead><tr><th>Outil</th><th>Licence</th><th>Français</th><th>Matériel</th>'+
  (chaine?'<th>OCR utilisé par défaut</th>':'')+'<th class="n">Étoiles GitHub</th></tr></thead>';
$('#otd').innerHTML=outilHead(false)+'<tbody>'+O.entries.filter(e=>e.famille==='moteur').sort(parNom).map(e=>outilRow(e,false)).join('')+'</tbody>';
$('#otc').innerHTML=outilHead(true)+'<tbody>'+O.entries.filter(e=>e.famille==='chaine').sort(parNom).map(e=>outilRow(e,true)).join('')+'</tbody>';
$('#oej').textContent=`Outils écartés (${O.ecartes.length}) — et pourquoi`;
$('#oelist').innerHTML=O.ecartes.map(e=>`<div class="bc"><h3>${esc(e.nom)}</h3><p>${esc(e.motif)}</p></div>`).join('');
$('#ocr-cat').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  $('#ocr-cat').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
  ['rank','cover','modele','moteur','chaine','bench'].forEach(k=>{$('#o-'+k).hidden=(k!==b.dataset.o);});});
// Une case par outil et par vue de benchmark : le classement officiel d'abord, puis un tiers, puis l'éditeur.
function ocrCover(){
  const RG={officiel:0,tiers:1,editeur:2}, cel={};
  O.scores.filter(x=>OE[x.entry]).forEach(x=>{const k=x.entry+'|'+x.benchmark,p=cel[k];
    if(!p||RG[x.provenance]<RG[p.provenance]||(RG[x.provenance]===RG[p.provenance]&&x.score>p.score))cel[k]=x;});
  const min=+$('#ocmin').value, nb=e=>O.benchmarks.filter(b=>cel[e.id+'|'+b.id]).length;
  couverture($('#ocov'),{
    groupes:['modele','moteur','chaine'].map(f=>({nom:FAML[f][0].toUpperCase()+FAML[f].slice(1)+'s',
      lignes:O.entries.filter(e=>e.famille===f&&nb(e)>=min).sort((a,c)=>nb(c)-nb(a)||parNom(a,c))
        .map(e=>({id:e.id,nom:e.nom,html:`${fiche('ocr',e.id,esc(e.nom))}<small>${esc(e.parametres||'')}</small>`}))})),
    cols:O.benchmarks.map(b=>({...b,unite:b.unite})),
    val:(l,b)=>{const x=cel[l.id+'|'+b.id];return x&&{score:x.score,ed:x.provenance==='editeur',titre:PROVL[x.provenance]};}});
}
$('#ocmin').addEventListener('change',ocrCover);ocrCover();

// ── modèles de décision ───────────────────────────────────────────────────
const DM=D.dm, DE=Object.fromEntries(DM.entries.map(e=>[e.id,e]));
const dbsel=$('#dbench'), dvsel=$('#dvue');
DM.benchmarks.forEach(b=>dbsel.add(new Option(b.nom,b.id)));
const VUES={
 'jev-decision-index':[['s','Score complet'],...Object.entries(DM.domains).filter(([k])=>
   DM.scores.some(r=>r.d&&r.d[k]!=null)).map(([k,l])=>['d.'+k,l])],
 'jevbench':[['s','Capacité (exactitude + calibration)'],['c','Composite (avec vitesse et coût)'],
   ['x.intelligence','Exactitude'],['x.calibration','Calibration'],['x.speed','Vitesse'],['x.cost','Coût']],
 'aa-decision-index':[['s','Indice global'],['x.paperclip','Documents (Paperclip)'],
   ['x.evalsafe_onet','Jugement sur documents (EvalSafe)'],['x.when2call','Appel d’outils (When2Call)'],
   ['x.omniscience','Connaissance (Omniscience)'],['x.hle','Raisonnement (HLE)'],
   ['x.invariance','Stabilité de la décision (Symmetry)']]};
// Licence d'une ligne sans fiche : celle que déclare son dépôt Hugging Face, sinon « non relevée ».
const lcRepo=x=>x.lc?`<span class="lc lc-${x.lc}" title="licence déclarée sur le dépôt : ${esc(x.lt)} — un dérivé hérite aussi des conditions de son modèle de base">${LCL[x.lc]}</span>`:
  x.lt?`<span class="lc lc-inconnue" title="licence maison déclarée sur le dépôt (${esc(x.lt)}) : texte à lire">licence maison</span>`:
  `<span class="lc lc-inconnue" title="aucune licence lue : pas de dépôt Hugging Face, ou dépôt sans licence déclarée. Ce n’est pas forcément propriétaire.">licence non relevée</span>`;
const val=(r,v)=>v==='s'?r.s:v==='c'?r.c:(r[v[0]]||{})[v.slice(2)];
function dmVues(){dvsel.textContent='';(VUES[dbsel.value]||[['s','Score']]).forEach(([k,l])=>dvsel.add(new Option(l,k)));}
function dmRank(){
  const b=DM.benchmarks.find(x=>x.id===dbsel.value), v=dvsel.value||'s', lic=$('#dlic').value, top=$('#dtop').value;
  const tmax=taiMax($('#dtai')), gen=$('#dgen').value==='1', lim=tmax!==Infinity;
  // Taille : seul le Jev Decision Index la publie ; filtrer masque les lignes sans taille connue.
  const sansTaille=lim?DM.scores.filter(x=>x.b===b.id&&!x.p).length:0;
  let r=DM.scores.filter(x=>x.b===b.id&&val(x,v)!=null&&(gen||!x.g)&&(!lim||(x.p&&x.p<=tmax))).filter(x=>{const e=DE[x.e];
    if(lic==='libre')return (e?e.licence_classe:x.lc)==='libre';
    if(lic==='ouvert')return e?e.ouvert:x.w;return true;});
  r.sort((a,c)=>val(c,v)-val(a,v));
  if(top==='fiche')r=r.filter(x=>x.e);else if(+top)r=r.slice(0,+top);
  const bande=v==='s'&&b.id==='jev-decision-index';
  $('#dbars').innerHTML=r.map(x=>{const e=DE[x.e];
    const sub=[e?`${esc(e.editeur.replace(/\s*\(.*$/,''))} · ${lchip(e.licence_classe)}`:
      [x.g?'LLM généraliste':x.w?'poids ouverts':/api/i.test(x.k||'')?'API':'',x.g?'':lcRepo(x)].filter(Boolean).join(' · '),
      x.p?x.p+' Md':''].filter(Boolean).join(' · ');
    const nm=e&&e.url?`<a href="${esc(e.url)}" rel="noopener">${esc(x.n)}</a>`:esc(x.n);
    return `<div class="orow${x.g?' gen':''}${bande&&x.t%2===0?' alt':''}"><div class="nm">${bande&&x.t?`<span class="rk">=${x.t}</span>`:''}${nm}<small>${sub}</small></div>
      <div class="tr"><i class="ob p-officiel" style="width:${Math.max(0,Math.min(100,val(x,v)))}%"></i></div>
      <div class="v">${val(x,v).toFixed(1)}</div></div>`;}).join('')||'<p class="empty">Aucun modèle pour ce filtre.</p>';
  $('#dnote').innerHTML=`<div class="note"><b>Comment lire.</b> Score sur 100, plus haut = mieux. `+
    (bande?`<b>=n</b> est la bande d'égalité publiée par l'index : les modèles à moins de 0,9 point du premier de leur bande partagent son rang ; aucun vainqueur unique ne se lit donc dans une même bande. `:'')+
    (b.id==='aa-decision-index'?`Les LLM généralistes (en gris) ont été ajoutés par Artificial Analysis comme points de comparaison : un modèle de décision fait-il mieux qu'un grand LLM ? Ils sont interrogés avec un autre protocole (réponse JSON avec ses probabilités) : la comparaison reste indicative. `:'')+
    (sansTaille?`${sansTaille} lignes sans taille publiée sont masquées par le filtre de taille. `:'')+
    (b.id==='jevbench'?`Seuls figurent les systèmes classés, sous les plafonds de coût et de latence fixés par le benchmark ; coût et vitesse sont des notes (plus haut = moins cher, plus rapide). `:'')+
    `Classement : <a href="${esc(b.classement)}" rel="noopener">source</a>${b.mis_a_jour?', mis à jour le '+esc(b.mis_a_jour):''}.</div>`;
  document.querySelectorAll('#dgl .bc').forEach(c=>c.classList.toggle('on',c.dataset.b===b.id));
}
dbsel.addEventListener('change',()=>{dmVues();dmRank();});
['#dvue','#dlic','#dtop','#dgen'].forEach(k=>$(k).addEventListener('change',dmRank));
$('#dtai').addEventListener('input',dmRank);
dmVues();dmRank();
$('#dgl').innerHTML=DM.benchmarks.map(b=>`<details class="bc" data-b="${esc(b.id)}"><summary>
  <h3>${esc(b.nom)}</h3><p><span class="fam">${esc(b.categorie||'')}.</span> ${esc(b.court)}</p>
  <span class="mo">▸ En savoir plus</span></summary><p class="au">${esc(b.auteur||'')}</p><dl>
  <dt>Ce qu'il évalue</dt><dd>${esc(b.evalue)}</dd><dt>Comment</dt><dd>${esc(b.comment)}</dd>
  <dt>Pour choisir un modèle</dt><dd>${esc(b.pourquoi)}</dd></dl>
  <p>${lien(b.classement,'Classement')}${b.article?' · '+lien(b.article,'Méthode'):''}</p></details>`).join('');
$('#dgv').addEventListener('click',e=>{const v=e.target.closest('button');if(!v)return;
  $('#dgv').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===v)));
  document.querySelectorAll('#dgl details').forEach(d=>d.open=v.dataset.v==='1');});
$('#drj').textContent=`Benchmarks écartés (${DM.rejected.length}) — et pourquoi`;
$('#drlist').innerHTML=DM.rejected.map(b=>`<div class="bc"><h3>${esc(b.benchmark)}</h3><p>${esc(b.motif)}</p></div>`).join('');
$('#dej').textContent=`Modèles écartés (${DM.ecartes.length}) — et pourquoi`;
$('#delist').innerHTML=DM.ecartes.map(e=>`<div class="bc"><h3>${esc(e.nom)}</h3><p>${esc(e.motif)}</p></div>`).join('');
let DFL='';
function dmModeles(){
  const L=DM.entries.filter(e=>!DFL||e.licence_classe===DFL).sort(parNom);
  $('#dtm').innerHTML='<thead><tr><th>Modèle</th><th>Éditeur</th><th>Tailles</th><th>Licence</th>'+
    '<th>Français</th><th>Entrées · décisions</th><th>Pour le faire tourner</th></tr></thead><tbody>'+
    L.map(e=>`<tr><td><b>${fiche('dm',e.id,esc(e.nom))}</b><small>${esc(e.sortie||'')}${archi(e.url)}</small></td>
      <td>${esc(e.editeur)}</td><td>${esc(e.tailles||'—')}${e.base?`<small>base : ${esc(e.base)}</small>`:''}${struct(e)}</td>
      <td>${licCell(e)}${e.prix?`<small>${esc(e.prix)}</small>`:''}</td>
      <td>${e.francais?'oui':'non cité'}${e.langues?`<small>${esc(e.langues)}</small>`:''}</td>
      <td>${esc((e.entrees||[]).join(', ')||'—')}<small>${esc((e.types_decision||[]).join(', '))}</small></td>
      <td><small>${esc((e.inference||[]).join(' · ')||'—')}</small></td></tr>`).join('')+'</tbody>';
}
const dcls=[...new Set(DM.entries.map(e=>e.licence_classe))];
$('#dfl').innerHTML=`<button data-l="" aria-pressed="true">Toutes</button>`+
  Object.keys(LCL).filter(c=>dcls.includes(c)).map(c=>`<button data-l="${c}" aria-pressed="false">${LCL[c]}</button>`).join('');
$('#dfl').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  DFL=b.dataset.l;$('#dfl').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));dmModeles();});
dmModeles();
$('#dm-cat').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  $('#dm-cat').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
  ['rank','cover','modele','bench'].forEach(k=>{$('#d-'+k).hidden=(k!==b.dataset.d);});});
(function dmCover(){
  const J='jev-decision-index';
  const cols=[{id:J+'|s',nom:'Jev Decision Index — score complet',court:'Jev Index'},
    ...Object.entries(DM.domains).filter(([k])=>DM.scores.some(r=>r.d&&r.d[k]!=null))
      .map(([k,l])=>({id:J+'|d.'+k,nom:'Jev Decision Index — '+l,court:l})),
    {id:'jevbench|s',nom:'JevBench — capacité',court:'JevBench'},
    {id:'aa-decision-index|s',nom:'Artificial Analysis Decision Index',court:'AA Index'}];
  const cel={};
  DM.scores.filter(x=>x.e&&!x.g).forEach(x=>cols.forEach(c=>{const [b,v]=c.id.split('|');
    if(x.b!==b)return;const y=val(x,v);if(y==null)return;const k=x.e+'|'+c.id;
    if(!cel[k]||y>cel[k].score)cel[k]={score:y,titre:x.n};}));
  const nb=e=>cols.filter(c=>cel[e.id+'|'+c.id]).length, G={};
  DM.entries.forEach(e=>(G[e.licence_classe]=G[e.licence_classe]||[]).push(e));
  couverture($('#dcov'),{cols,
    groupes:Object.entries(G).map(([c,L])=>({nom:'Licence : '+LCL[c],lignes:L.sort((a,c)=>nb(c)-nb(a)||parNom(a,c))
      .map(e=>({id:e.id,nom:e.nom,html:`${fiche('dm',e.id,esc(e.nom))}<small>${esc(e.editeur.replace(/\s*\(.*$/,''))}</small>`}))})),
    val:(l,c)=>cel[l.id+'|'+c.id]});
})();

// ── petits modèles (SLM) ──────────────────────────────────────────────────
const P=D.slm, PE=Object.fromEntries(P.entries.map(e=>[e.id,e]));
const ARCH={dense:'dense',moe:'MoE',hybride:'hybride'};
const md=v=>v==null?'—':v.toLocaleString('fr-FR',{maximumFractionDigits:v<10?2:1})+' Md';
const taille=e=>md(e.params_total_b)+(e.params_actifs_b?` · ${md(e.params_actifs_b)} actifs`:'');
// Paliers du curseur de taille ; 36 couvre les « 35B » dont le compte exact dépasse 35.
const pbsel=$('#pbench');
P.benchmarks.forEach(b=>pbsel.add(new Option(`${b.nom} — ${b.categorie}${b.provenance_type==='editeur'?' (chiffres éditeurs)':''}`,b.id)));
// Une ligne par modèle : la mesure tierce quand elle existe (le chiffre de l'éditeur passe au survol),
// sinon le meilleur chiffre publié par l'éditeur ; plusieurs modes → le meilleur, mode nommé.
const meilleur=L=>{const t={},ed={};
  L.forEach(x=>{const m=x.prov!=='editeur'?t:ed;if(!m[x.entry]||x.score>m[x.entry].score)m[x.entry]=x;});
  return Object.keys({...ed,...t}).map(k=>t[k]?{...t[k],ed:ed[k]}:ed[k]);};
function slmRank(){
  const b=P.benchmarks.find(x=>x.id===pbsel.value), ar=$('#parch').value, lic=$('#plic').value, tmax=taiMax($('#ptai'));
  const r=meilleur(P.scores.filter(x=>x.benchmark===b.id)).filter(x=>{const e=PE[x.entry];
    return e&&(!ar||e.architecture===ar)&&(!lic||e.licence_classe==='libre')&&(e.params_total_b??0)<=tmax;});
  const bas=b.mieux==='bas';
  r.sort((a,c)=>bas?a.score-c.score:c.score-a.score);
  const n=r.length, top=+$('#ptop').value;if(top)r.splice(top);
  // Échelle : 0–max quand le score est borné, sinon calée sur l'étendue des valeurs et intervalles.
  const vals=r.flatMap(x=>x.ci||[x.score]);
  const lo=b.max?0:Math.min(...vals)-(Math.max(...vals)-Math.min(...vals))*0.15, hi=b.max?b.max:Math.max(...vals);
  const pos=v=>Math.max(0,Math.min(100,(v-lo)/(hi-lo)*100));
  $('#pbars').innerHTML=r.map(x=>{const e=PE[x.entry];
    const sub=[esc(e.famille),taille(e),ARCH[e.architecture]||'',lchip(e.licence_classe)].filter(Boolean).join(' · ');
    const det=[x.prov==='editeur'?'publié par l’éditeur — '+x.libelle+(x.fiche!=null?` (fiche : ${x.fiche})`:''):PROVL[x.prov],
      x.mode?'mode '+x.mode:'',x.effort?'effort '+x.effort:'',
      x.ed?`l’éditeur publie ${x.ed.score} (${x.ed.libelle}${x.ed.mode?', '+x.ed.mode:''})`:'',x.rank?'rang '+x.rank+' toutes catégories':'',
      x.ci?`IC 95 % : ${x.ci[0]} – ${x.ci[1]}`:''].filter(Boolean).join(' · ');
    return `<div class="orow"><div class="nm">${fiche('slm',e.id,esc(e.nom))}<small>${sub}</small></div>
      <div class="tr" title="${esc(det)}"><i class="ob p-${x.prov}" style="width:${pos(x.score)}%"></i>${
      x.ci?`<i class="ci" style="left:${pos(x.ci[0])}%;width:${pos(x.ci[1])-pos(x.ci[0])}%"></i>`:''}</div>
      <div class="v">${x.source?`<a href="${esc(x.source)}" rel="noopener" title="${esc(det)}">${x.score.toLocaleString('fr-FR')}</a>`:x.score.toLocaleString('fr-FR')}</div></div>`;}).join('')||'<p class="empty">Aucun modèle pour ce filtre.</p>';
  const [a,c]=r, egal=a&&c&&a.ci&&c.ci&&(bas?a.ci[1]>=c.ci[0]:a.ci[0]<=c.ci[1]), edi=r.some(x=>x.prov==='editeur');
  const mes=new Set(P.scores.filter(x=>x.benchmark===b.id&&PE[x.entry]).map(x=>x.entry)).size;
  $('#pnote').innerHTML=`<div class="note"><b>Comment lire.</b> ${esc(b.unite)}, plus ${bas?'bas':'haut'} = mieux. `+
    (b.max?'':'Échelle sans borne : la barre part du plus faible score affiché, seuls les écarts comptent. ')+
    (r.some(x=>x.ci)?'Le trait noir est l’intervalle de confiance à 95 % : deux traits qui se chevauchent = égalité. ':'Pas d’intervalle de confiance publié : un faible écart ne départage pas deux modèles. ')+
    (egal?'<b>Les deux premiers ne sont pas séparés statistiquement.</b> ':'')+
    (r.some(x=>x.effort||x.mode)?'Un modèle publié en plusieurs modes (raisonnement, effort) apparaît avec son meilleur score, mode indiqué au survol. ':'')+
    (edi?'<b>Les barres hachurées sont des chiffres publiés par l’éditeur du modèle</b>, chacun avec son propre protocole et parfois sa propre version du benchmark (libellé exact au survol) : écart de quelques points = pas de conclusion. ':'')+
    (b.provenance_type==='tiers'?`Source : ${esc(b.provenance)} (<a href="${esc(b.classement)}" rel="noopener">classement</a>`+
    `${b.id==='lmarena-text'&&P.lmarena_date?', publié le '+esc(P.lmarena_date):''}). `:'')+
    `${mes} des ${P.entries.length} modèles du catalogue ont un score ici.</div>`;
  document.querySelectorAll('#pgl .bc').forEach(c=>c.classList.toggle('on',c.dataset.b===b.id));
}
pbsel.addEventListener('change',slmRank);['#parch','#plic','#ptop'].forEach(k=>$(k).addEventListener('change',slmRank));
$('#ptai').addEventListener('input',slmRank);
slmRank();
// ── couverture, commune aux onglets ───────────────────────────────────────
// Une ligne par modèle (groupée), une colonne par benchmark ; intensité normalisée
// par colonne parce que les échelles diffèrent (%, points, Elo, taux d'erreur).
// Groupes triés par nombre de cases remplies : ce qui est mesuré d'abord.
function couverture(el,{groupes,cols,val}){
  const ext={};
  cols.forEach(c=>{const v=groupes.flatMap(g=>g.lignes.map(l=>val(l,c))).filter(Boolean).map(x=>x.score);
    ext[c.id]=[Math.min(...v),Math.max(...v)];});
  const plein=g=>g.lignes.reduce((a,l)=>a+cols.filter(c=>val(l,c)).length,0);
  const G=groupes.filter(g=>g.lignes.length).sort((a,c)=>plein(c)-plein(a)||a.nom.localeCompare(c.nom,'fr'));
  const cell=(l,c)=>{const x=val(l,c);
    if(!x)return `<td><span class="c vide" title="${esc(l.nom)} — ${esc(c.nom)} : aucun score publié"></span></td>`;
    const [lo,hi]=ext[c.id];let f=hi>lo?(x.score-lo)/(hi-lo):1;if(c.mieux==='bas')f=1-f;
    const st=Math.min(5,Math.floor(f*6));
    const t=`${l.nom} — ${c.nom} : ${x.score.toLocaleString('fr-FR')}${c.unite?' '+c.unite:''}${x.titre?' · '+x.titre:''}`;
    return `<td><span class="c${st>=3?' hi':''}${x.ed?' ed':''}" style="background-color:var(--seq${st+1})" title="${esc(t)}">${
      Math.round(x.score).toLocaleString('fr-FR')}</span></td>`;};
  el.innerHTML='<thead><tr><th></th>'+cols.map(c=>`<th class="b" title="${esc(c.nom)}">${esc(c.court||c.nom)}</th>`).join('')+
    '</tr></thead><tbody>'+(G.map(g=>`<tr class="fam"><td colspan="${cols.length+1}">${esc(g.nom)}</td></tr>`+
      g.lignes.map(l=>`<tr><td class="m">${l.html}</td>${cols.map(c=>cell(l,c)).join('')}</tr>`).join('')).join('')||
      `<tr><td colspan="${cols.length+1}"><p class="empty">Aucun modèle pour ce filtre.</p></td></tr>`)+'</tbody>';
}
// Couverture : intensité normalisée par benchmark (échelles différentes : %, points ECI, Elo, taux d'erreur).
const COURT={'gpqa-diamond':'GPQA Diamond','mmlu-pro':'MMLU-Pro','livecodebench':'LiveCodeBench','ifbench':'IFBench',
 'ifeval':'IFEval','aime26':'AIME 2026','aime25':'AIME 2025','math-500':'MATH-500','epoch-eci':'Indice ECI',
 'otis-aime':'OTIS AIME','lmarena-text':'LMArena','vectara-hhem':'Hallucinations'};
function slmCover(){
  const tmax=taiMax($('#ctai')), min=+$('#cmin').value;
  const cel={};
  P.benchmarks.forEach(b=>meilleur(P.scores.filter(x=>x.benchmark===b.id&&PE[x.entry])).forEach(x=>cel[x.entry+'|'+b.id]=x));
  const nb=e=>P.benchmarks.filter(b=>cel[e.id+'|'+b.id]).length;
  const fam={};P.entries.filter(e=>(e.params_total_b??0)<=tmax&&nb(e)>=min).forEach(e=>(fam[e.famille]=fam[e.famille]||[]).push(e));
  couverture($('#pcov'),{
    groupes:Object.entries(fam).map(([f,L])=>({nom:f,lignes:L.sort((a,c)=>nb(c)-nb(a)||(c.params_total_b||0)-(a.params_total_b||0))
      .map(e=>({id:e.id,html:`${fiche('slm',e.id,esc(e.nom))}<small>${md(e.params_total_b)}</small>`,nom:e.nom}))})),
    cols:P.benchmarks.map(b=>({...b,court:COURT[b.id]})),
    val:(l,b)=>{const x=cel[l.id+'|'+b.id];return x&&{score:x.score,ed:x.prov==='editeur',
      titre:x.prov==='editeur'?`publié par l’éditeur (${x.libelle}${x.mode?', '+x.mode:''})`:PROVL[x.prov]};}});
}
['#cmin'].forEach(k=>$(k).addEventListener('change',slmCover));$('#ctai').addEventListener('input',slmCover);
slmCover();
const mfam=$('#mfam');mfam.add(new Option('Toutes',''));
[...new Set(P.entries.map(e=>e.famille))].sort((a,c)=>a.localeCompare(c,'fr')).forEach(f=>mfam.add(new Option(f,f)));
const pcls=[...new Set(P.entries.map(e=>e.licence_classe))];
$('#mlic').add(new Option('Toutes',''));
Object.keys(LCL).filter(c=>pcls.includes(c)).forEach(c=>$('#mlic').add(new Option(LCL[c],c)));
function slmModeles(){
  const f=mfam.value, tmax=taiMax($('#mtai')), ar=$('#march').value, lic=$('#mlic').value;
  const L=P.entries.filter(e=>(!f||e.famille===f)&&(!ar||e.architecture===ar)&&(!lic||e.licence_classe===lic)
    &&(e.params_total_b??0)<=tmax)
    .sort((a,c)=>a.famille.localeCompare(c.famille,'fr')||(c.params_total_b||0)-(a.params_total_b||0));
  $('#ptm').innerHTML='<thead><tr><th>Modèle</th><th>Paramètres</th><th>Architecture</th><th class="n">Contexte</th>'+
    '<th>Entrées</th><th>Raisonnement</th><th>Licence</th><th>Français</th><th>Sortie</th></tr></thead><tbody>'+
    L.map(e=>`<tr><td><b>${fiche('slm',e.id,esc(e.nom))}</b><small>${esc(e.editeur)} · ${esc(e.pays||'')}${archi(e.url)}</small></td>
      <td>${md(e.params_total_b)}${e.params_actifs_b?`<small>${md(e.params_actifs_b)} actifs</small>`:''}</td>
      <td title="${esc(e.archi_note||'')}">${ARCH[e.architecture]||'—'}${struct(e)}</td>
      <td class="n">${e.contexte_k?e.contexte_k+' k':'—'}</td>
      <td>${esc((e.modalites||[]).join(', '))}</td>
      <td>${e.raisonnement==null?'—':e.raisonnement?'oui':'non'}</td>
      <td>${licCell(e)}</td>
      <td>${e.francais?'oui':'non cité'}</td>
      <td>${esc(e.sortie||'—')}${(e.quantif_officielles||[]).length?`<small>quantifié : ${esc(e.quantif_officielles.join(', '))}</small>`:''}</td></tr>`).join('')+'</tbody>';
}
['#mfam','#march','#mlic'].forEach(k=>$(k).addEventListener('change',slmModeles));
$('#mtai').addEventListener('input',slmModeles);
slmModeles();
$('#pgl').innerHTML=P.benchmarks.map(b=>`<details class="bc" data-b="${esc(b.id)}"><summary>
  <h3>${esc(b.nom)}</h3><p><span class="fam">${esc(b.categorie)}.</span> ${esc(b.court)}</p>
  <span class="mo">▸ En savoir plus</span></summary><p class="au">${esc(b.auteur)}</p><dl>
  <dt>Ce qu'il évalue</dt><dd>${esc(b.evalue)}</dd><dt>Comment</dt><dd>${esc(b.comment)}</dd>
  <dt>Pour choisir un modèle</dt><dd>${esc(b.pourquoi)}</dd></dl>
  <p>${lien(b.classement,'Classement')}${b.article?' · '+lien(b.article,'Article'):''}</p></details>`).join('');
$('#pgv').addEventListener('click',e=>{const v=e.target.closest('button');if(!v)return;
  $('#pgv').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===v)));
  document.querySelectorAll('#pgl details').forEach(d=>d.open=v.dataset.v==='1');});
$('#prj').textContent=`Sources écartées (${P.rejected.length}) — et pourquoi`;
$('#prlist').innerHTML=P.rejected.map(b=>`<div class="bc"><h3>${esc(b.benchmark)}</h3><p>${esc(b.motif)}</p></div>`).join('');
$('#slm-cat').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  $('#slm-cat').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
  ['rank','cover','modele','bench'].forEach(k=>{$('#p-'+k).hidden=(k!==b.dataset.p);});});

// ── fiches benchmarks ─────────────────────────────────────────────────────
$('#bgl').innerHTML=D.benchmarks.map(b=>{const x=b.x||{};
 return `<details class="bc" data-b="${esc(b.name)}"><summary><h3>${esc(b.name)} ${b.tier==='reference'?
   '<span class="tag ref">référence</span>':'<span class="tag">secondaire</span>'}</h3>
  <p>${x.famille?`<span class="fam">${esc(x.famille)}.</span> `:''}${esc(x.court||b.measures)}</p>
  <span class="mo">▸ En savoir plus</span></summary>
  ${x.auteur?`<p class="au">${esc(x.auteur)}</p>`:''}<dl>
  ${x.evalue?`<dt>Ce qu'il évalue</dt><dd>${esc(x.evalue)}</dd>`:''}
  ${x.comment?`<dt>Comment</dt><dd>${esc(x.comment)}</dd>`:''}
  ${x.pourquoi?`<dt>Pour choisir un modèle</dt><dd>${esc(x.pourquoi)}</dd>`:''}
  ${b.caveat?`<dt>Réserve</dt><dd>${esc(b.caveat)}</dd>`:''}</dl>
  <p class="au">provenance : ${esc(b.provenance)}${b.released?' · publié en '+esc(b.released.slice(0,4)):''}</p>
  ${x.source?`<p><a href="${esc(x.source)}" rel="noopener">Source</a></p>`:''}</details>`;}).join('');
$('#bgv').addEventListener('click',e=>{const v=e.target.closest('button');if(!v)return;
  $('#bgv').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===v)));
  document.querySelectorAll('#bgl details').forEach(d=>d.open=v.dataset.v==='1');});
const markB=()=>document.querySelectorAll('#bgl .bc').forEach(c=>
  c.classList.toggle('on',c.dataset.b===bsel.value));
bsel.addEventListener('change',markB);markB();
$('#rj').textContent=`Benchmarks écartés (${D.rejected.length}) — et pourquoi`;
$('#rlist').innerHTML=D.rejected.map(b=>
 `<div class="bc"><h3>${esc(b.benchmark)}</h3><p>${esc(b.reason)}</p></div>`).join('');

$('#foot').innerHTML=`Données de benchmark : <a href="https://epoch.ai/benchmarks" rel="noopener">`+
 `Epoch AI — Capabilities &amp; Benchmarking</a>, sous licence `+
 `<a href="https://creativecommons.org/licenses/by/4.0/" rel="noopener">CC-BY 4.0</a>. `+
 `Page générée par <code>pipeline/build_site.py</code> à partir du relevé du ${D.generated} — ne pas éditer à la main.`;

// ── Fiche d'un modèle : une page de l'app, lisible hors ligne ─────────────────
// Adresse : #fiche/<slm|ocr|dm|llm>/<id>. Tout vient du payload embarqué ; seuls les
// liens de la rubrique « Ressources » sortent de la page (au clic, en ligne).
const KINDS={slm:{E:PE,nom:'Petit modèle ouvert',onglet:'slm'},ocr:{E:OE,nom:'OCR',onglet:'ocr'},
  dm:{E:DE,nom:'Modèle de décision',onglet:'dm'},llm:{nom:'Modèle généraliste',onglet:'mesures'}};
const nf=v=>v.toLocaleString('fr-FR',{maximumFractionDigits:2});
const LST=v=>Array.isArray(v)?v.join(', '):(v||'');
const FRC=e=>`${e.francais?'oui':'non cité'}${e.francais_note?` — ${esc(e.francais_note)}`:''}`;
const FACTS=[
  ['Éditeur',e=>esc(e.editeur)+(e.pays?' · '+esc(e.pays):'')],
  ['Sortie',e=>esc(e.sortie||'')],
  ['Type',e=>FAML[e.famille]||''],
  ['Famille',e=>FAML[e.famille]?'':esc(e.famille||'')],
  ['Paramètres',e=>e.params_total_b!=null?taille(e):esc(e.parametres||e.tailles||'')],
  ['Architecture',e=>e.architecture?(ARCH[e.architecture]||esc(e.architecture))+(e.archi_note?` — ${esc(e.archi_note)}`:''):''],
  ['Base',e=>esc(e.base||'')],
  ['Contexte',e=>e.contexte_k?`${nf(e.contexte_k)} k jetons`:''],
  ['Entrées',e=>esc(LST(e.modalites||e.entrees))],
  ['Décisions',e=>esc(LST(e.types_decision))],
  ['Raisonnement',e=>e.raisonnement==null?'':e.raisonnement?'oui':'non'],
  ['Langues',e=>esc(e.langues||'')],
  ['Français',FRC],
  ['Licence',e=>e.licence?`${lchip(e.licence_classe)} ${esc(e.licence)}${e.licence_note?`<br><small>${esc(e.licence_note)}</small>`:''}`:''],
  ['Matériel',e=>esc(e.materiel_cite||(e.gpu_requis!=null?(e.gpu_requis?'GPU requis':'CPU possible')+(e.materiel_note?' — '+e.materiel_note:''):''))],
  ['Quantifications officielles',e=>esc(LST(e.quantif_officielles))],
  ['Pour le faire tourner',e=>esc(LST(e.inference))],
  ['Format de sortie',e=>esc(e.sortie_format||'')],
  ['Prix',e=>esc(e.prix||'')],
  ['Remarque',e=>esc(e.remarque||'')]];
const dl=rows=>{const r=rows.filter(([,v])=>v!==''&&v!=null);
  return r.length?`<dl class="fg">${r.map(([k,v])=>`<div${String(v).replace(/<[^>]*>/g,'').length>90?' class="w"':''}><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>`:'';};
const lienExt=(u,t)=>`<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${t} ↗</a>`;
const barre=(parts,legende)=>{const T=parts.reduce((a,p)=>a+p.n,0)||1;
  return `<div class="bar" role="img" aria-label="${esc(legende)}">${parts.map(p=>
    `<i style="width:${p.n/T*100}%;background:var(${p.c})" title="${esc(p.l)}"></i>`).join('')}</div>`+
    `<div class="lg">${parts.map(p=>`<span><i style="background:var(${p.c})"></i>${esc(p.l)}</span>`).join('')}</div>`;};
const COLS=['--s1','--s3','--s2','--s4','--s5','--s7'];
// Schéma de l'architecture, dessiné ici à partir du seul config.json (rien n'est déduit).
// shortcut : décodeur générique (embedding → N blocs → sortie) ; un montage atypique n'est pas redessiné.
const TC={full_attention:'--s1',sliding_attention:'--s3',linear_attention:'--s2'};
function diagramme(e){const s=e.structure,W=400,bw=290,x0=(W-bw)/2;let y=8;const sv=mk('svg',{viewBox:'0 0 '+W+' 10',width:'100%',role:'img',
  'aria-label':'Schéma de l’architecture, lu dans config.json'});
  const box=(t1,t2,h,c,dash)=>{const g=mk('g');g.append(mk('rect',{x:x0,y,width:bw,height:h,rx:8,fill:'none',stroke:cv(c),'stroke-width':1.6,
      'stroke-dasharray':dash?'5 4':''}));
    const a=mk('text',{x:W/2,y:y+(t2?h/2-3:h/2+4),'text-anchor':'middle',class:'lbl','font-weight':600});a.textContent=t1;g.append(a);
    if(t2){const b=mk('text',{x:W/2,y:y+h/2+13,'text-anchor':'middle',class:'ax'});b.textContent=t2;g.append(b);}
    sv.append(g);y+=h;};
  const fl=()=>{sv.append(mk('line',{x1:W/2,x2:W/2,y1:y,y2:y+14,stroke:cv('--ink-3'),'stroke-width':1.4}));y+=14;};
  const H=s.taille_cachee,n=v=>v.toLocaleString('fr-FR');
  const vis=(s.sous_modeles||[]).includes('vision')||(s.sous_modeles||[]).includes('vision_config');
  if(vis){box('Encodeur d’image','sous-modèle « vision » du fichier',44,'--ink-3',true);fl();}
  box('Jetons en entrée',s.vocabulaire?'vocabulaire de '+n(s.vocabulaire)+' jetons':'',40,'--ink-3');fl();
  box('Plongement (embedding)',s.vocabulaire&&H?n(s.vocabulaire)+' × '+n(H):'',40,'--ink-3');fl();
  // Bloc répété N fois : attention puis feed-forward.
  const hb=132,yb=y;sv.append(mk('rect',{x:x0-14,y:yb,width:bw+28,height:hb,rx:11,fill:cv('--grid'),opacity:.35}));
  const tb=mk('text',{x:x0-6,y:yb+15,class:'ax'});tb.textContent='× '+s.couches+' couches';sv.append(tb);y=yb+24;
  const att=[s.tetes?s.tetes+' têtes':'',s.tetes_kv?s.tetes_kv+' clé-valeur':'',s.fenetre_glissante?'fenêtre '+n(s.fenetre_glissante):''].filter(Boolean).join(' · ');
  box('Attention',att,44,'--s1');fl();
  let ff,fd;
  if(s.experts){ff='Feed-forward · experts (MoE)';fd=n(s.experts)+' experts'+(s.experts_actifs?' · '+s.experts_actifs+' actifs':'')
      +(s.experts_partages?' · +'+s.experts_partages+' partagé(s)':'');}
  else{ff='Feed-forward dense';fd=s.taille_ffn?n(H||'?')+' → '+n(s.taille_ffn)+' → '+n(H||'?'):'';}
  box(ff,fd,44,s.experts?'--s2':'--s3');y=yb+hb+6;fl();
  box('Normalisation finale','',34,'--ink-3');fl();
  box('Tête de sortie',s.vocabulaire&&H?n(H)+' → '+n(s.vocabulaire)+' (jetons suivants)':'',40,'--ink-3');
  sv.setAttribute('viewBox','0 0 '+W+' '+(y+8));return sv.outerHTML;}
function ordre(s){const o=s.ordre_couches;if(!o)return '';
  const cells=o.flatMap(([t,k])=>Array(k).fill(t));
  return `<h4>Les ${cells.length} couches dans l’ordre</h4><div class="ord" role="img" aria-label="Types de couches dans l’ordre">`+
    cells.map((t,i)=>`<i style="background:var(${TC[t]||'--ink-3'})" title="couche ${i+1} : ${esc(TCOUCHE[t]||t)}"></i>`).join('')+'</div>'+
    `<div class="lg">${[...new Set(cells)].map(t=>`<span><i style="background:var(${TC[t]||'--ink-3'})"></i>${esc(TCOUCHE[t]||t)}</span>`).join('')}</div>`;}
function schema(e){const s=e.structure;if(!s||s.statut!=='lu')return ['',''];
  const out=[],dg=[];
  if(s.couches)dg.push(`<div class="dg">${diagramme(e)}</div>`
    +'<p class="fn">Dessiné ici à partir du seul fichier config.json : ce qu’il ne déclare pas n’est pas dessiné. Le graphe détaillé, bloc par bloc, est sur hfviewer.com (bouton en haut de la page).</p>');
  if(s.couches&&!s.ordre_couches)out.push(barre([{n:s.couches,c:'--s1',l:`${s.couches} couches`}],'Nombre de couches'));
  out.push(ordre(s));
  if(s.experts&&s.experts_actifs)out.push(`<h4>Experts : ${s.experts_actifs} actifs sur ${nf(s.experts)} par jeton</h4>`+
    barre([{n:s.experts_actifs,c:'--s2',l:`${s.experts_actifs} actifs`},{n:s.experts-s.experts_actifs,c:'--grid',l:`${nf(s.experts-s.experts_actifs)} en veille`}],'Experts actifs'));
  if(e.params_total_b&&e.params_actifs_b)out.push(`<h4>Paramètres : ${md(e.params_actifs_b)} actifs sur ${md(e.params_total_b)}</h4>`+
    barre([{n:e.params_actifs_b,c:'--s2',l:`${md(e.params_actifs_b)} actifs`},{n:Math.max(e.params_total_b-e.params_actifs_b,0),c:'--grid',l:'le reste'}],'Paramètres actifs'));
  return [dg.join(''),out.join('')];}
function structureBloc(e){const s=e.structure;if(!s)return '';
  if(s.statut!=='lu')return `<p class="fn">Le fichier de configuration du dépôt ${esc(s.depot)} n’a pas pu être lu (HTTP ${s.http||'?'}).</p>`;
  return dl([['Type de modèle',esc(s.type||'')],['Couches',s.couches??''],['Taille cachée',s.taille_cachee?nf(s.taille_cachee):''],
    ['Têtes d’attention',s.tetes?`${s.tetes}`+(s.tetes_kv?` (${s.tetes_kv} clé-valeur)`:''):''],
    ['Experts',s.experts?nf(s.experts)+(s.experts_actifs?` dont ${s.experts_actifs} actifs par jeton`:''):''],
    ['Experts partagés',s.experts_partages?s.experts_partages:''],
    ['Fenêtre glissante',s.fenetre_glissante?nf(s.fenetre_glissante):''],
    ['Contexte maximal (config)',s.contexte_max?nf(s.contexte_max):''],
    ['Vocabulaire',s.vocabulaire?nf(s.vocabulaire):''],
    ['Sous-modèles',esc(LST(s.sous_modeles))],
    ['Lu dans',lienExt(s.source,'config.json · '+esc(s.depot))]])+(()=>{const [a,b]=schema(e);
      return `<div class="cols"><div>${a}</div><div>${b}</div></div>`;})();}
// Position d'un score parmi tous ceux du même classement (ticks gris = autres modèles).
const strip=(vals,mine,fmt=nf)=>{const all=vals.concat(mine),lo=Math.min(...all),hi=Math.max(...all);
  const pos=v=>hi>lo?(v-lo)/(hi-lo)*100:50;
  return `<div class="pos" title="${vals.length?'Position parmi les '+(vals.length+1)+' modèles mesurés':'seul modèle mesuré'}"><u></u>${vals.map(v=>`<b style="left:${pos(v)}%"></b>`).join('')}${mine.map(v=>`<em style="left:${pos(v)}%"></em>`).join('')}</div>`+
    `<div class="ends"><span>${fmt(lo)}</span><span></span><span>${fmt(hi)}</span></div>`;};
const srow=(nom,court,val,sub,peers,mine,src,fmt)=>`<div class="sr"><div class="nm"><b>${nom}</b><small>${esc(court||'')}</small></div>`+
  `<div>${peers.length||mine.length?strip(peers,mine,fmt):''}</div><div class="v">${val}<small>${sub}</small>${src?`<small>${lienExt(src,'source')}</small>`:''}</div></div>`;
function scoresEntree(k,id){
  if(k==='slm'){const B=Object.fromEntries(P.benchmarks.map(b=>[b.id,b]));
    const mine=P.scores.filter(s=>s.entry===id);if(!mine.length)return '';
    const PL={officiel:'classement officiel',tiers:'mesuré par un tiers',editeur:'publié par l’éditeur'};
    return mine.map(s=>{const b=B[s.benchmark]||{nom:s.libelle||s.benchmark,court:''};
      const peers=P.scores.filter(x=>x.benchmark===s.benchmark&&!(x.entry===id)).map(x=>x.score);
      return srow(esc(s.libelle||b.nom),b.court,nf(s.score)+(s.ci?` <small>IC95 ${nf(s.ci[0])}–${nf(s.ci[1])}</small>`:''),
        esc((PL[s.prov]||'')+(s.mode?' · '+s.mode:'')),peers,[s.score],s.source||b.classement);}).join('');}
  if(k==='ocr'){const B=Object.fromEntries(O.benchmarks.map(b=>[b.id,b]));
    const mine=O.scores.filter(s=>s.entry===id);if(!mine.length)return '';
    return mine.map(s=>{const b=B[s.benchmark]||{nom:s.benchmark,court:''};
      const peers=O.scores.filter(x=>x.benchmark===s.benchmark&&x.entry!==id).map(x=>x.score);
      return srow(esc(b.nom+(s.type?' · '+s.type:'')),b.court,nf(s.score)+(b.unite&&b.unite!=='/100'?' '+esc(b.unite):''),
        esc(PROVL[s.provenance]||s.provenance)+(s.date?' · '+esc(s.date):''),peers,[s.score],s.source_url);}).join('');}
  if(k==='dm'){const B=Object.fromEntries(DM.benchmarks.map(b=>[b.id,b]));
    const mine=DM.scores.filter(s=>s.e===id);if(!mine.length)return '';
    return mine.map(s=>{const b=B[s.b]||{nom:s.b,court:''};
      const peers=DM.scores.filter(x=>x.b===s.b&&x.e!==id).map(x=>x.s);
      const dom=s.d?Object.entries(s.d).filter(([,v])=>v!=null).map(([a,v])=>`${esc(DM.domains[a]||a)} ${nf(v)}`).join(' · '):'';
      return srow(esc(b.nom)+(s.n&&s.n!==(DE[id]||{}).nom?` <small>(ligne « ${esc(s.n)} »)</small>`:''),b.court,nf(s.s),
        esc((s.k||'')+(dom?' · '+dom:'')),peers,[s.s],s.u||b.classement);}).join('');}
  return '';}
function scoresLLM(id){
  const R=D.scores.filter(s=>(s.mb||s.m)===id);if(!R.length)return {html:'',n:0};
  const bybench=new Map();R.forEach(s=>{(bybench.get(s.b)||bybench.set(s.b,[]).get(s.b)).push(s);});
  const out=[];
  [...bybench.entries()].sort((a,c)=>a[0].localeCompare(c[0],'fr')).forEach(([b,L])=>{
    const best=L.reduce((a,c)=>c.s>a.s?c:a);const meta=D.benchmarks.find(x=>x.name===b)||{x:{}};
    const top=new Map();D.scores.filter(x=>x.b===b&&(x.mb||x.m)!==id).forEach(x=>{const k=x.mb||x.m;if(!top.has(k)||x.s>top.get(k))top.set(k,x.s);});
    const sub=`${PROV_LLM[best.p]||best.p||''}${best.h?' · harnais '+esc(best.h):''}${best.ef?' · effort '+esc(best.ef):''}`;
    out.push(srow(esc(b),(meta.x||{}).court||meta.measures,pct(best.s)+(best.e?` <small>± ${(1.96*best.e*100).toFixed(1)} pts</small>`:''),
      sub+(L.length>1?` · ${L.length} configurations mesurées`:''),[...top.values()],[best.s],best.u,v=>(v*100).toFixed(0)+'%'));});
  const det=`<details class="det"><summary>Toutes les mesures (${R.length})</summary><div class="tw ot"><table><thead><tr><th>Classement</th><th>Version</th><th>Harnais</th><th>Effort</th><th class="n">Score</th><th class="n">Coût</th><th>Provenance</th><th>Preuve</th></tr></thead><tbody>`+
    R.sort((a,c)=>a.b.localeCompare(c.b,'fr')||c.s-a.s).map(s=>`<tr><td>${esc(s.b)}</td><td>${esc(s.m)}</td><td>${esc(s.h||'—')}</td><td>${esc(s.ef||'—')}</td>`+
      `<td class="n">${pct(s.s)}</td><td class="n">${s.c!=null?'$'+nf(s.c):'—'}</td><td>${esc(PROV_LLM[s.p]||s.p||'')}</td>`+
      `<td>${s.v?lienExt(s.v,'journal'):''} ${s.u?lienExt(s.u,'source'):''}</td></tr>`).join('')+'</tbody></table></div></details>';
  return {html:out.join('')+det,n:bybench.size};}
function ficheHTML(k,id){
  const KD=KINDS[k];let nom,ent,rub=[],liens=[],sous='',main='',third='',chips=[];
  if(k==='llm'){
    const pm=D.priced_models.find(x=>x.id===id),R=D.scores.filter(s=>(s.mb||s.m)===id),lab=D.labs.find(l=>l.id===(pm&&pm.lab||(R[0]||{}).l));
    if(!pm&&!R.length)return null;
    nom=esc(pm?pm.name:((R.find(s=>s.d&&s.d!==s.m)||R[0]||{}).d||id));
    const r0=R.map(s=>s.r).filter(Boolean).sort()[0],a=(R[0]||{}).a,pr=D.prices[id];
    sous=[lab&&lab.name,(R[0]||{}).o&&!lab?R[0].o:'',r0?'sorti le '+r0:''].filter(Boolean).map(esc).join(' · ');
    rub.push(['En bref',dl([['Laboratoire',esc(lab?lab.name:(R[0]||{}).o||'')],['Poids',a==='ouvert'?'ouverts':a==='ferme'?'fermés (accès par API)':''],
      ['Rôle',esc(pm?pm.role||'':'')],['Identifiant API',pm&&pm.api_id?`<code>${esc(pm.api_id)}</code>`:''],
      ['Fenêtre de contexte',pm&&pm.ctx?fenetre(pm.ctx):''],
      ['Tarif API (par million de jetons)',pr?`entrée <b>$${pr.in}</b> · cache ${pr.cached!=null?'$'+pr.cached:'—'} · sortie <b>${pr.out!=null?'$'+pr.out:'—'}</b>`:'aucun tarif éditeur'],
      ['Précisions de tarif',esc([pm&&pm.tier,pm&&pm.promo].filter(Boolean).join(' · '))],
      ['Tarif relevé le',pr&&pr.on?esc(pr.on):'']])]);
    const sc=scoresLLM(id);
    rub.push(['Scores'+(sc.n?` (${sc.n})`:''),sc.html||'<p class="fn">Aucune mesure indépendante rattachée à ce modèle.</p>']);
    const hf=D.hf[id];
    if(hf){const e2={structure:hf.structure,url:hf.url},st=structureBloc(e2);
      if(st)rub.push(['Structure',st]);
      main=hf.url;}
    third=lab?lab.pricing_url:'';
    chips=[lab?esc(lab.name):'',a==='ouvert'?'poids ouverts':a==='ferme'?'poids fermés':'',pr?`$${pr.in} / $${pr.out??'—'} par million`:'',pm&&pm.ctx?'contexte '+fenetre(pm.ctx):'',r0?'sorti le '+esc(r0):''].filter(Boolean);
    if(pr&&pr.src)liens.push(['Source du tarif',pr.src]);
    if(pm&&pm.ctx_src)liens.push(['Source de la fenêtre de contexte',pm.ctx_src]);
  }else{
    ent=KD.E[id];if(!ent)return null;nom=esc(ent.nom);
    sous=[ent.editeur,ent.sortie].filter(Boolean).map(esc).join(' · ');
    rub.push(['En bref',dl(FACTS.map(([l,f])=>[l,f(ent)]))]);
    const st=structureBloc(ent);if(st)rub.push(['Structure',st]);
    const sc=scoresEntree(k,id);
    rub.push(['Scores'+(sc?` (${(sc.match(/class="sr"/g)||[]).length})`:''),sc||'<p class="fn">Aucun score rattaché à ce modèle.</p>']);
    const nv=[].concat(ent.nv||[]).filter(Boolean);
    if(nv.length)rub.push(['Réserves ('+nv.length+')',`<ul class="nv">${nv.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`
      +(ent.vo?`<p class="fn">Fiche relevée le ${esc(ent.vo)}.</p>`:'')]);
    main=ent.url;third=ent.url_annonce;if(ent.url_code)liens.push(['Code',ent.url_code]);
    chips=[ent.editeur?esc(ent.editeur.replace(/\s*\(.*$/,'')):'',ent.params_total_b!=null?taille(ent):esc(ent.parametres||ent.tailles||''),ent.licence_classe?lchip(ent.licence_classe):'',ent.sortie?esc(ent.sortie):''].filter(Boolean);
  }
  // Entête : nom, mots-clés, trois liens pour sortir. Le reste est rangé en onglets.
  const btn=(l,u)=>u?`<a class="lb" href="${esc(u)}" target="_blank" rel="noopener noreferrer">${l} ↗</a>`:'';
  const lk=[btn('Model card',main),btn(k==='llm'?'Tarifs':'Annonce',third),btn('Graphe d’architecture',hfv(main))].join('');
  const autres=liens.length?`<p class="fn">Autres liens : ${liens.map(([l,u])=>lienExt(u,esc(l))).join(' · ')}</p>`:'';
  rub[0][1]+=autres;
  // Deux colonnes sur un écran : à gauche En bref / Réserves, à droite Structure / Scores.
  const col=t=>/^(En bref|Réserves)/.test(t)||(k==='llm'&&t==='Structure')?0:1;
  const colonne=n=>{const L=rub.filter(([t])=>col(t)===n);if(!L.length)return '';
    return `<div class="fcol"><div class="tabs" role="tablist">${L.map(([t],i)=>`<button class="tb" role="tab" data-i="${i}" aria-selected="${i===0}">${t}</button>`).join('')}</div>`+
      L.map(([,h],i)=>`<div class="panel fp" role="tabpanel"${i?' hidden':''}>${h}</div>`).join('')+'</div>';};
  return `<p class="back"><a href="#" id="fback">← Retour</a></p><header class="fh"><div class="ft"><div><span class="kd">${KD.nom}</span><h2>${nom}</h2></div>`+
    `<div class="chips">${chips.map(c=>`<span class="chip">${c}</span>`).join('')}</div><div class="lks">${lk}</div></div></header>`+
    `<div class="g2">${colonne(0)}${colonne(1)}</div>`;}
function route(){
  const m=/^#fiche\/(slm|ocr|dm|llm)\/(.+)$/.exec(location.hash||'');
  const el=$('#s-fiche');
  if(!m){if(!el.hidden){showSection(FROM,false);window.scrollTo(0,SCR);document.title='Tandem';}return;}
  const id=decodeURIComponent(m[2]),h=ficheHTML(m[1],id);
  if(h===null){location.hash='';return;}
  if(el.hidden){FROM=CUR==='fiche'?FROM:CUR;SCR=window.scrollY;}
  el.innerHTML=h;showSection('fiche',false);window.scrollTo(0,0);
  document.title=`${el.querySelector('h2').textContent} — Tandem`;}
$('#s-fiche').addEventListener('click',e=>{if(e.target.id==='fback'){e.preventDefault();location.hash='';return;}
  const b=e.target.closest('.tb');if(!b)return;const c=b.closest('.fcol');
  c.querySelectorAll('.tb').forEach(x=>x.setAttribute('aria-selected',String(x===b)));
  c.querySelectorAll('.fp').forEach((x,i)=>x.hidden=(i!==+b.dataset.i));});
window.addEventListener('hashchange',route);


cmpPas();
try{const m=localStorage.getItem('tandem.section');
  showSection(SEC.includes(m)&&m!=='fiche'?m:'mesures',false);}catch(e){showSection('mesures',false);}
INIT=true;route();INIT=false;
</script>
"""


def main() -> int:
    SITE.mkdir(exist_ok=True)
    p = build_payload()
    out = HTML.replace("__DATA__", embarquer(p))
    (SITE / "index.html").write_text(out, encoding="utf-8")
    kb = (SITE / "index.html").stat().st_size / 1024
    print(f"✓ site/index.html — {kb:.0f} Ko · {p['counts']['scores']} mesures · "
          f"{p['counts']['benchmarks']} benchmarks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
