#!/usr/bin/env python3
"""Le contrôle de veille signale ce qui a bougé ou vieilli, sans réseau dans les tests."""
from __future__ import annotations

import contextlib
import io
import socket
import sys
import unittest
import urllib.error
from datetime import date
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import veille  # noqa: E402

JOUR = date(2026, 12, 24)
prix = lambda **kv: {"_meta": {"verified_on": "2026-09-15"}, "models": [
    {"id": "m", "lab": "l", "pricing": {"input_per_1m": 1}, **kv}]}


class TestDates(unittest.TestCase):
    def test_tarif_ancien_et_date_de_campagne_par_defaut(self):
        self.assertEqual(veille.tarifs_anciens(prix(verified_on="2026-12-01"), 35, JOUR), [])
        self.assertIn("m (100 j)", veille.tarifs_anciens(prix(), 35, JOUR)[0])

    def test_promotions(self):
        expirees, infos = veille.promotions(prix(promo_until="2026-11-30"), JOUR)
        self.assertIn("expirée le 2026-11-30", expirees[0])
        self.assertEqual(veille.promotions(prix(promo_until="2026-12-31"), JOUR)[0], [])
        self.assertIn("sans date de fin",
                      veille.promotions(prix(promo_note="Remise temporaire de 20 %"), JOUR)[1][0])

    def test_arret_annonce(self):
        passes, proches = veille.retraits(prix(retrait_le="2026-12-11"), JOUR)
        self.assertIn("2026-12-11", passes[0])
        self.assertEqual(veille.retraits(prix(retrait_le="2026-12-31"), JOUR), ([], ["m : arrêt annoncé le 2026-12-31"]))
        self.assertEqual(veille.retraits(prix(retrait_le="2027-04-01"), JOUR), ([], []))


class TestAdresses(unittest.TestCase):
    def juge(self, url, final=None, code=200, corps="", strict=False):
        return veille.juger(url, final or url, code, corps, strict)

    def test_morte_contre_non_verifiable(self):
        for code in (0, 404, 410):
            self.assertEqual(self.juge("https://a.io/x", code=code)[0], "signal")
        # limite de débit, pare-feu, site muet : ni mort ni vivant
        for code in (403, 429, 503, veille.MUETTE):
            self.assertEqual(self.juge("https://a.io/x", code=code)[0], "info")

    def test_domaine_disparu_contre_site_muet(self):
        cas = [(socket.gaierror(socket.EAI_NONAME, "inconnu"), 0),
               (socket.gaierror(socket.EAI_AGAIN, "résolveur en panne"), veille.MUETTE),
               (TimeoutError("délai"), veille.MUETTE), (ConnectionResetError(), veille.MUETTE)]
        for cause, attendu in cas:
            with mock.patch.object(veille.urllib.request, "urlopen",
                                   side_effect=urllib.error.URLError(cause)) as appel:
                self.assertEqual(veille.ouvrir("https://a.io/x")[1], attendu, repr(cause))
                self.assertEqual(appel.call_count, 2)

    def test_redirections(self):
        u = "https://docs.x.ai/docs/models"
        self.assertIn("redirigé", self.juge(u, "https://docs.grok.com/developers/models")[1])
        # même page : langue, barre finale, port
        for f in (u + "/", "https://docs.x.ai:443/en/docs/models"):
            self.assertIsNone(self.juge(u, f, strict=True), f)
        # même site, autre page : ne compte que pour la source d'un chiffre
        self.assertIsNone(self.juge("https://www.tbench.ai/leaderboard", "https://www.tbench.ai/"))
        self.assertIsNotNone(self.juge("https://www.tbench.ai/leaderboard",
                                       "https://www.tbench.ai/", strict=True))

    def test_depots(self):
        u = "https://github.com/a/b"
        self.assertIn("Dec 9, 2026", self.juge(
            u, corps="This repository was archived by the owner on Dec 9, 2026. It is")[1])
        self.assertIn("renommé", self.juge(u, "https://github.com/c/d")[1])
        self.assertIsNone(self.juge(u, "https://github.com/A/B"))


class TestVersions(unittest.TestCase):
    def test_version_la_plus_haute(self):
        self.assertEqual(veille.version("Version 2.1 Version 2.10 Version 1.0", r"Version (\d+\.\d+)"),
                         "2.10")

    def test_nouvelle_version_signalee(self):
        page = "Version 3.0 combines … Terminal-Bench 4.1"
        with mock.patch.object(veille, "ouvrir", lambda url: (url, 200, page)):
            signaux, infos = veille.versions()
        self.assertEqual((len(signaux), infos), (1, []))
        self.assertIn("3.0", signaux[0])


class TestRapport(unittest.TestCase):
    def test_le_controle_n_ecrit_rien_au_catalogue(self):
        avant = {p.name: p.stat().st_mtime_ns for p in veille.CATALOG.iterdir()}
        with contextlib.redirect_stdout(io.StringIO()) as sortie:
            with mock.patch.object(sys, "argv", ["veille.py", "--hors-ligne"]), \
                    mock.patch.dict("os.environ", {}, clear=True):
                code = veille.main()
        self.assertIn(code, (0, 1))
        self.assertIn("# Veille du", sortie.getvalue())
        self.assertEqual(avant, {p.name: p.stat().st_mtime_ns for p in veille.CATALOG.iterdir()})


if __name__ == "__main__":
    unittest.main()
