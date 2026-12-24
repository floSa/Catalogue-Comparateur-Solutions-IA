#!/usr/bin/env python3
"""
Contrôle de veille : ce qui a bougé hors du dépôt, ou vieilli dedans.

Signale, ne corrige rien : aucun fichier n'est écrit dans catalog/.

  - tarifs et forfaits relevés depuis plus de `freshness.price_review_after_days` ;
  - promotions expirées, bientôt expirées, ou sans date de fin ; arrêts de modèles annoncés ;
  - adresses mortes ou redirigées, dépôts GitHub archivés ou renommés ;
  - nouvelle version d'un classement relevé à la main (Decision Index, Terminal-Bench).

  uv run python pipeline/veille.py                # tout (quelques minutes, réseau requis)
  uv run python pipeline/veille.py --hors-ligne   # dates seulement

Code de sortie 1 s'il y a au moins un point à traiter.
Ne voit pas : une redirection faite en JavaScript, ni un prix qui change à adresse égale.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import http.client
import os
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import yaml

import tbench_ingest

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
AGENT = "Mozilla/5.0 (tandem-veille)"
AA_METHODE = "https://artificialanalysis.ai/methodology/decision-index"
TBENCH = "https://www.tbench.ai/"


def load(n: str) -> dict:
    return yaml.safe_load((CATALOG / n).read_text(encoding="utf-8")) or {}


def jours(d, today: date) -> int | None:
    try:
        return (today - date.fromisoformat(str(d)[:10])).days
    except (TypeError, ValueError):
        return None


# ── dates ─────────────────────────────────────────────────────────────────
def tarifs_anciens(doc: dict, seuil: int, today: date) -> list[str]:
    """Tarifs saisis dont le relevé a plus de `seuil` jours (générations remplacées comprises :
    leur prix reste affiché)."""
    defaut = (doc.get("_meta") or {}).get("verified_on")
    par_lab: dict[str, list[str]] = {}
    for m in doc.get("models", []):
        if not m.get("pricing"):
            continue
        j = jours(m.get("verified_on") or defaut, today)
        if j is None or j > seuil:
            par_lab.setdefault(m["lab"], []).append(f"{m['id']} ({j} j)")
    return [f"tarifs {lab} : {', '.join(v)}" for lab, v in sorted(par_lab.items())]


MOTS_PROMO = re.compile(r"jusqu'au|jusqu’au|remise temporaire|tarif (promotionnel|introductif)|% off", re.I)


def promotions(doc: dict, today: date, horizon: int = 35) -> tuple[list[str], list[str]]:
    """(expirées, donc à traiter ; à garder à l'oeil)."""
    out, infos = [], []
    for m in doc.get("models", []):
        if not m.get("pricing") or m.get("superseded"):
            continue
        fin, note = m.get("promo_until"), m.get("promo_note") or ""
        j = jours(fin, today)
        if j is not None and j > 0:
            out.append(f"{m['id']} : promotion expirée le {fin}, le prix affiché est probablement faux")
        elif j is not None and -j <= horizon:
            infos.append(f"{m['id']} : promotion qui expire le {fin}, à relever après cette date")
        elif fin is None and MOTS_PROMO.search(note):
            infos.append(f"{m['id']} : promotion sans date de fin (`{note[:60]}…`), à relire")
    return out, infos


def retraits(doc: dict, today: date, horizon: int = 35) -> tuple[list[str], list[str]]:
    """Modèles tarifés dont l'arrêt annoncé (`retrait_le`) est passé, ou approche."""
    passes, proches = [], []
    for m in doc.get("models", []):
        j = jours(m.get("retrait_le"), today)
        if not m.get("pricing") or j is None:
            continue
        if j > 0:
            passes.append(f"{m['id']} : arrêt annoncé au {m['retrait_le']}, passé : classer "
                          "en `no_public_price`")
        elif -j <= horizon:
            proches.append(f"{m['id']} : arrêt annoncé le {m['retrait_le']}")
    return passes, proches


def forfaits_anciens(doc: dict, seuil: int, today: date) -> list[str]:
    par_url: dict[str, list[str]] = {}
    for p in doc.get("plans", []):
        src = p.get("source") or {}
        j = jours(src.get("verified_on"), today)
        if j is None or j > seuil:
            par_url.setdefault(src.get("url") or "?", []).append(f"{p['id']} ({j} j)")
    return [f"forfaits {', '.join(v)} : {url}" for url, v in sorted(par_url.items())]


# ── adresses ──────────────────────────────────────────────────────────────
MUETTE = -1   # code de `ouvrir` quand le site existe mais ne répond pas


def domaine(url: str) -> str:
    return ".".join((urllib.parse.urlparse(url).hostname or "").split(".")[-2:])


def chemin(url: str) -> str:
    """Chemin sans les variations qui ne changent pas de page (langue, barre finale)."""
    p = urllib.parse.urlparse(url).path.rstrip("/").lower()
    p = re.sub(r"^/(en|en-us|fr|fr-fr|intl/en)(?=/|$)", "", p)
    return re.sub(r"/index(\.html)?$", "", p)


def juger(url: str, final: str, code: int, corps: str, strict: bool) -> tuple[str, str] | None:
    """(`signal` | `info`, message), ou None si rien à dire.

    `strict` : la page sert de source à un chiffre, un changement de chemin compte.
    Sinon seul un changement de domaine est signalé (les sites réorganisent leurs pages).
    """
    if code in (404, 410) or code == 0:
        return "signal", f"ne répond plus ({code or 'nom de domaine inconnu'})"
    if code == MUETTE:
        return "info", "non vérifiable (aucune réponse, à ouvrir dans un navigateur)"
    if code >= 400:
        return "info", f"non vérifiable ({code})"
    if domaine(url) == "github.com":
        if "This repository was archived by the owner" in corps:
            quand = re.search(r"archived by the owner on ([A-Za-z]+ \d+, \d{4})", corps)
            return "signal", "dépôt archivé" + (f" ({quand.group(1)})" if quand else "")
        if domaine(final) == "github.com" and chemin(final).split("/")[1:3] != chemin(url).split("/")[1:3]:
            return "signal", f"dépôt renommé : {final}"
    if domaine(final) != domaine(url) or (strict and chemin(final) != chemin(url)):
        return "signal", f"redirigé vers {final}"
    return None


def ouvrir(url: str) -> tuple[str, int, str]:
    """(adresse finale, code HTTP, début du corps). Code 0 : le nom de domaine n'existe plus.

    MUETTE : délai dépassé ou connexion coupée. Des sites vivants ignorent les serveurs de
    GitHub (codebuddy.ai, le 24/12/2026) : cela ne prouve pas une adresse morte.
    """
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    code = MUETTE
    for _ in range(2):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.url, r.status, r.read(3_000_000).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.url or url, e.code, ""
        except (OSError, ValueError, http.client.HTTPException) as e:
            cause = getattr(e, "reason", e)
            inconnu = isinstance(cause, socket.gaierror) and cause.errno == socket.EAI_NONAME
            code = 0 if inconnu else MUETTE
    return url, code, ""


def adresses() -> dict[str, tuple[bool, str]]:
    """url -> (stricte, à quoi elle sert)."""
    out: dict[str, tuple[bool, str]] = {}

    def ajoute(url, strict, role):
        if url and str(url).startswith("http") and (url not in out or strict):
            out[url] = (strict, role)

    for lab in load("labs.yaml").get("labs", []):
        ajoute(lab.get("pricing_url"), True, f"grille tarifaire de {lab['id']}")
    for m in load("models.yaml").get("models", []):
        ajoute(((m.get("pricing") or {}).get("source") or {}).get("url"), True, f"tarif de {m['id']}")
    for p in load("plans.yaml").get("plans", []):
        ajoute((p.get("source") or {}).get("url"), True, f"forfait {p['id']}")
    for f in ("ocr_benchmarks.yaml", "dm.yaml", "slm.yaml"):
        for b in load(f).get("benchmarks", []):
            ajoute(b.get("classement"), False, f"classement {b['id']}")
    for t in load("tools.yaml").get("tools", []):
        if t.get("status") == "retired":
            continue
        for cle in ("url", "repo_url", "pricing_url"):
            ajoute(t.get(cle), False, f"harnais {t['id']}")
    return out


def liens() -> tuple[list[str], list[str]]:
    cibles = adresses()
    # Hugging Face limite les requêtes anonymes : ses dépôts sont lus par les ingestions.
    urls = [u for u in cibles if domaine(u) != "huggingface.co"]
    signaux, infos = [], []
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        for url, (final, code, corps) in zip(urls, ex.map(ouvrir, urls)):
            strict, role = cibles[url]
            avis = juger(url, final, code, corps, strict)
            if avis:
                (signaux if avis[0] == "signal" else infos).append(f"{role} : {url} {avis[1]}")
    return sorted(signaux), sorted(infos)


# ── versions des classements relevés à la main ────────────────────────────
def version(texte: str, motif: str) -> str | None:
    v = re.findall(motif, texte)
    return max(v, key=lambda x: [int(n) for n in x.split(".")]) if v else None


def versions() -> tuple[list[str], list[str]]:
    edition = next(b for b in load("dm.yaml")["benchmarks"] if b["id"] == "aa-decision-index")["edition"]
    suivis = [
        ("Artificial Analysis Decision Index", AA_METHODE, r"Version (\d+\.\d+) combines",
         edition.lstrip("v")),
        ("Terminal-Bench", TBENCH, r"Terminal-Bench (\d+\.\d+)", tbench_ingest.NAME.split()[-1]),
    ]
    signaux, infos = [], []
    for nom, url, motif, connue in suivis:
        _, code, corps = ouvrir(url)
        vue = version(corps, motif)
        if vue is None:
            infos.append(f"{nom} : version illisible sur {url} (code {code}), à vérifier à la main")
        elif vue != connue:
            signaux.append(f"{nom} : la source publie la version {vue}, le catalogue relève la "
                           f"{connue} ({url})")
    return signaux, infos


# ── sortie ────────────────────────────────────────────────────────────────
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--hors-ligne", action="store_true", help="dates seulement, sans réseau")
    a = ap.parse_args()

    today = date.today()
    seuil = load("_meta.yaml")["freshness"]["price_review_after_days"]
    prix = load("pricing_verified.yaml")
    expirees, infos = promotions(prix, today)
    arretes, proches = retraits(prix, today)
    infos += proches
    rubriques = [
        ("Promotions expirées", expirees),
        ("Modèles arrêtés", arretes),
        (f"Tarifs relevés depuis plus de {seuil} jours", tarifs_anciens(prix, seuil, today)),
        (f"Forfaits relevés depuis plus de {seuil} jours",
         forfaits_anciens(load("plans.yaml"), seuil, today)),
    ]
    if not a.hors_ligne:
        for titre, (signaux, avis) in (("Adresses et dépôts", liens()),
                                       ("Versions des classements", versions())):
            rubriques.append((titre, signaux))
            infos += avis

    L = [f"# Veille du {today.isoformat()}", ""]
    for titre, lignes in rubriques:
        L += [f"## {titre} ({len(lignes)})", ""] + [f"- {x}" for x in lignes] + [""]
    if infos:
        L += [f"## Pour information, rien ne bloque ({len(infos)})", ""] + [f"- {x}" for x in infos]
    texte = "\n".join(L)
    print(texte)

    n = sum(len(lignes) for _, lignes in rubriques)
    if resume := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(resume, "a", encoding="utf-8") as f:
            f.write(texte + "\n")
        for _, lignes in rubriques:
            for x in lignes:
                print(f"::warning::{x}")
    print(f"\n{n} point(s) à traiter. Procédure : protocol/06_protocole_operatoire.md")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
