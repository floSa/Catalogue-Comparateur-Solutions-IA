#!/usr/bin/env python3
"""Règles de la section Modèles de décision : fiches complètes, rapprochements univoques."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

import yaml

CATALOG = Path(__file__).resolve().parent.parent / "catalog"
load = lambda n: yaml.safe_load((CATALOG / n).read_text(encoding="utf-8")) or {}


class TestDM(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dm, cls.sc = load("dm.yaml"), load("dm_scores.yaml")
        cls.classes = set(load("ocr.yaml")["licence_classes"])

    def test_fiches_completes(self):
        ids = [e["id"] for e in self.dm["entries"]]
        self.assertEqual(len(ids), len(set(ids)), "identifiant de fiche en double")
        for e in self.dm["entries"]:
            self.assertIn(e["licence_classe"], self.classes, e["id"])
            self.assertTrue(e.get("url") and e.get("verified_on") and e.get("motif"), e["id"])

    def test_une_ligne_une_fiche_au_plus(self):
        # Deux motifs qui attrapent la même ligne attribueraient un score à la mauvaise fiche.
        noms = [r["name"] for r in self.sc["scores"]] + [r["model"] for r in self.dm["aa_scores"]]
        for n in noms:
            hits = [e["id"] for e in self.dm["entries"] if re.search(e["motif"], n)]
            self.assertLessEqual(len(hits), 1, f"{n} rattaché à {hits}")

    def test_une_fiche_ne_recoit_pas_le_score_d_un_autre_editeur(self):
        """« Koa Decisions » (Salesforce) tombait sur la fiche OpenAI Decisions."""
        for r in self.dm["aa_scores"]:
            for e in self.dm["entries"]:
                if re.search(e["motif"], r["model"]):
                    self.assertIn(r["creator"].lower(), e["editeur"].lower(),
                                  f"{r['model']} ({r['creator']}) rattaché à {e['id']}")

    def test_scores_sources(self):
        bids = {b["id"] for b in self.dm["benchmarks"]}
        for r in self.sc["scores"] + self.dm["aa_scores"]:
            self.assertIn(r["benchmark"], bids)
            self.assertTrue(0 <= r["score"] <= 100, r)
        for r in self.dm["aa_scores"]:
            self.assertTrue(r.get("source_url") and r.get("verified_on"))


    def test_classe_de_licence(self):
        import sys
        sys.path.insert(0, str(CATALOG.parent / "pipeline"))
        from dm_ingest import classe
        self.assertEqual(classe("apache-2.0"), "libre")
        self.assertEqual(classe("cc-by-nc-4.0"), "non_commercial")
        self.assertEqual(classe("gemma"), "conditions")
        self.assertIsNone(classe("other"))        # licence maison : à lire, pas à deviner
        self.assertEqual(classe(None), "non_declaree")

if __name__ == "__main__":
    unittest.main()
