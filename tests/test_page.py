"""La page publiée : ce qu'un navigateur doit trouver en tête pour l'afficher correctement."""
import json
import sys
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "site" / "index.html"
sys.path.insert(0, str(ROOT / "pipeline"))

import build_site


class TestPage(unittest.TestCase):
    def test_lisible_sur_telephone(self):
        """Sans `viewport`, un téléphone dessine la page sur 980 px puis la réduit."""
        tete = PAGE.read_text(encoding="utf-8")[:300].lower()
        for attendu in ("<!doctype html>", '<meta charset="utf-8">', 'name="viewport"'):
            self.assertIn(attendu, tete)

    def test_la_page_ne_depend_pas_du_jour_ou_on_la_construit(self):
        """Sinon la publication affiche « données du jour » sur un vieux relevé, et le
        contrôle « sorties à jour » de la CI échoue dès le lendemain."""
        class PlusTard(date):
            @classmethod
            def today(cls):
                return cls(2031, 1, 1)

        avant = build_site.build_payload()
        with mock.patch.object(build_site, "date", PlusTard):
            apres = build_site.build_payload()
        self.assertEqual(avant, apres)

    def test_une_source_tierce_ne_peut_pas_injecter_de_code(self):
        """Les noms et liens du Jev Decision Index et de JevBench sont saisis par des tiers."""
        piege = {"n": "</script><img src=x onerror=alert(1)>"}
        texte = build_site.embarquer(piege)
        self.assertNotIn("<", texte)
        self.assertEqual(json.loads(texte), piege)
        self.assertIsNone(build_site.web("javascript:alert(1)"))
        self.assertEqual(build_site.web("https://exemple.test"), "https://exemple.test")

    def test_les_classements_ingeres_affichent_la_date_du_releve(self):
        charge = build_site.build_payload()
        gen = build_site.load("dm_scores.yaml")["_generated"]
        b = {x["id"]: x for x in charge["dm"]["benchmarks"]}
        self.assertEqual(b["jev-decision-index"]["mis_a_jour"], gen["upstream_generated_utc"][:10])
        self.assertEqual(b["jevbench"]["edition"], gen["jevbench"]["revision"])

    def test_un_harnais_na_qu_un_seul_nom(self):
        """« claude-code » et « Claude Code » comptaient pour deux outils."""
        noms = {s["harness"] for s in build_site.load("scores.yaml")["scores"] if s.get("harness")}
        cles = [n.lower().replace("-", " ").replace(" cli", "") for n in noms - {"devin-cli", "cursor-cli"}]
        self.assertEqual(sorted(cles), sorted(set(cles)), sorted(noms))


if __name__ == "__main__":
    unittest.main()
