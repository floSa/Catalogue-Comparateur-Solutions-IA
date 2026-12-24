"""Une source en panne ne doit ni abîmer le cache ni effacer le catalogue."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))

import dm_ingest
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

    def test_lien_vers_un_compte_ne_fait_pas_tomber_l_ingestion(self):
        """Vu le 24/12 : la source donne aussi des pages de compte et des liens « /tree/ »."""
        vus = []

        def faux(url, timeout):
            vus.append(url)
            raise dm_ingest.urllib.error.HTTPError(url, 404, "absent", {}, None)

        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(dm_ingest, "LIC_RAW", Path(d) / "lic.json"), \
                mock.patch.object(dm_ingest.urllib.request, "urlopen", faux):
            dm_ingest.licences({"https://huggingface.co/compte",
                                "https://huggingface.co/org/depot/tree/v1"}, False)
        self.assertEqual(vus, ["https://huggingface.co/api/models/org/depot"])


if __name__ == "__main__":
    unittest.main()
