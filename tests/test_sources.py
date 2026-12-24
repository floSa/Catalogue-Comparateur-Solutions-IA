"""Une source en panne ne doit ni abîmer le cache ni effacer le catalogue."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))

import hf_config_ingest
import net


class TestPanne(unittest.TestCase):
    def test_reponse_inattendue_laisse_le_cache_intact(self):
        with tempfile.TemporaryDirectory() as d:
            cache = Path(d) / "source.json"
            cache.write_text('{"ancien": 1}')
            with mock.patch.object(net, "lire", return_value=b"<html>maintenance</html>"):
                with self.assertRaises(ValueError):
                    net.telecharger("https://exemple.test", cache, json.loads)
            with mock.patch.object(net, "lire", return_value=b""):
                with self.assertRaises(ValueError):
                    net.telecharger("https://exemple.test", cache)
            self.assertEqual(cache.read_text(), '{"ancien": 1}')

    def test_config_injoignables_ne_reecrivent_pas_les_structures(self):
        avant = (ROOT / "catalog" / "archi.yaml").read_bytes()
        for code in (0, 429, 503):
            with mock.patch.object(hf_config_ingest, "fetch", return_value=(code, None)), \
                    mock.patch.object(sys, "argv", ["x", "--force-download"]), \
                    mock.patch("builtins.print"):
                self.assertEqual(hf_config_ingest.main(), 1)
        self.assertEqual((ROOT / "catalog" / "archi.yaml").read_bytes(), avant)


if __name__ == "__main__":
    unittest.main()
