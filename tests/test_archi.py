#!/usr/bin/env python3
"""Structure des modèles : lue dans le config.json de l'éditeur, jamais inventée."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import hf_config_ingest as h  # noqa: E402

load = lambda n: yaml.safe_load((ROOT / "catalog" / n).read_text(encoding="utf-8")) or {}
CHAMPS_NUM = ("couches", "taille_cachee", "tetes", "tetes_kv", "vocabulaire", "contexte_max",
              "experts", "experts_actifs", "experts_partages", "fenetre_glissante")


class TestAnalyse(unittest.TestCase):
    def test_une_cle_absente_reste_vide(self):
        r = h.parse({"model_type": "x", "num_hidden_layers": 12})
        self.assertEqual(r["couches"], 12)
        self.assertIsNone(r["experts"])
        self.assertIsNone(r["vocabulaire"])
        self.assertIsNone(r["types_de_couches"])

    def test_la_sous_section_langage_prime(self):
        r = h.parse({"model_type": "mm", "vision_config": {"num_hidden_layers": 27},
                     "text_config": {"num_hidden_layers": 40, "hidden_size": 2048}})
        self.assertEqual((r["couches"], r["taille_cachee"]), (40, 2048))
        self.assertEqual(r["sous_modeles"], ["vision"])

    def test_noms_alternatifs_et_comptage_des_couches(self):
        r = h.parse({"n_routed_experts": 64, "top_k_experts": 6,
                     "layer_types": ["full_attention", "linear_attention", "linear_attention"]})
        self.assertEqual((r["experts"], r["experts_actifs"]), (64, 6))
        self.assertEqual(r["types_de_couches"], {"full_attention": 1, "linear_attention": 2})

    def test_une_valeur_non_numerique_n_est_pas_reprise(self):
        # Certaines configs donnent une liste (un nombre d'experts par étage) : on ne l'interprète pas.
        self.assertIsNone(h.parse({"moe_num_experts": [64, 64]})["experts"])
        self.assertIsNone(h.parse({"num_hidden_layers": True})["couches"])

    def test_depot(self):
        self.assertEqual(h.depot("https://huggingface.co/Qwen/Qwen4-35B-A3B"), ("Qwen", "Qwen4-35B-A3B"))
        for u in (None, "https://github.com/a/b", "https://huggingface.co/datasets/a/b",
                  "https://huggingface.co/a/b/blob/main/x", "https://huggingface.co/a/b?x=1"):
            self.assertIsNone(h.depot(u), u)


class TestCatalogueGenere(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = load("archi.yaml")

    def test_chaque_fiche_existe_et_cite_sa_source(self):
        for sec, fichier in h.SECTIONS.items():
            ids = {e["id"] for e in load(fichier)["entries"]}
            for eid, v in self.a[sec].items():
                self.assertIn(eid, ids, f"{sec}/{eid} absent du catalogue")
                self.assertTrue(v["source"].endswith("/config.json"), eid)
                self.assertIn(v["statut"], {"lu", "indisponible"}, eid)

    def test_valeurs_numeriques_positives_ou_nulles_ou_vides(self):
        for sec in h.SECTIONS:
            for eid, v in self.a[sec].items():
                if v["statut"] != "lu":
                    continue
                for c in CHAMPS_NUM:
                    x = v.get(c)
                    self.assertTrue(x is None or (isinstance(x, (int, float)) and x >= 0), f"{eid}.{c}={x!r}")

    def test_la_page_embarque_la_structure(self):
        page = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        self.assertIn('"structure"', page)
        self.assertIn("config.json", page)


if __name__ == "__main__":
    unittest.main()


class TestOrdreDesCouches(unittest.TestCase):
    def test_ordre_lu_tel_quel_et_somme_egale_couches(self):
        cfg = {"model_type": "x", "num_hidden_layers": 6,
               "layer_types": ["sliding_attention"] * 2 + ["full_attention"] + ["sliding_attention"] * 2 + ["full_attention"]}
        r = h.parse(cfg)
        self.assertEqual(r["ordre_couches"], [["sliding_attention", 2], ["full_attention", 1],
                                              ["sliding_attention", 2], ["full_attention", 1]])
        self.assertEqual(sum(n for _, n in r["ordre_couches"]), r["couches"])

    def test_sans_layer_types_rien_n_est_invente(self):
        self.assertIsNone(h.parse({"num_hidden_layers": 4})["ordre_couches"])

    def test_catalogue_ordre_coherent(self):
        a = yaml.safe_load((ROOT / "catalog" / "archi.yaml").read_text(encoding="utf-8"))
        for sec in ("slm", "ocr", "dm"):
            for k, e in a[sec].items():
                if e.get("ordre_couches"):
                    self.assertEqual(sum(n for _, n in e["ordre_couches"]), e["couches"], k)

    def test_page_embarque_le_schema(self):
        page = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        self.assertIn("ordre_couches", page)
        self.assertIn("function diagramme", page)


class TestModelesGeneralistes(unittest.TestCase):
    def test_depots_manuels_lus_et_dans_la_page(self):
        man = yaml.safe_load((ROOT / "catalog" / "hf_depots.yaml").read_text(encoding="utf-8"))["depots"]
        a = yaml.safe_load((ROOT / "catalog" / "archi.yaml").read_text(encoding="utf-8"))["llm"]
        self.assertEqual(set(man), set(a))
        for k, v in man.items():
            self.assertIsNotNone(h.depot(v["url"]), k)
            self.assertTrue(v.get("verified_on"), k)
        page = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        self.assertIn('"hf":{', page)

