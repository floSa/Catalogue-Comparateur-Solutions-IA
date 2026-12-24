"""La page publiée : ce qu'un navigateur doit trouver en tête pour l'afficher correctement."""
import unittest
from pathlib import Path

PAGE = Path(__file__).resolve().parent.parent / "site" / "index.html"


class TestPage(unittest.TestCase):
    def test_lisible_sur_telephone(self):
        """Sans `viewport`, un téléphone dessine la page sur 980 px puis la réduit."""
        tete = PAGE.read_text(encoding="utf-8")[:300].lower()
        for attendu in ("<!doctype html>", '<meta charset="utf-8">', 'name="viewport"'):
            self.assertIn(attendu, tete)


if __name__ == "__main__":
    unittest.main()
