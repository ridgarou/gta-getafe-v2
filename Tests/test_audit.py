import unittest

from Scripts.audit import check, parse


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.hash = "e" * 64
        self.entry = "Ejemplo_Paquete==1.0 \\\n   --hash=sha256:" + self.hash
        self.response = {
            "info": {"name": "Ejemplo_Paquete", "version": "1.0"},
            "urls": [{"digests": {"sha256": self.hash}, "yanked": False}],
            "vulnerabilities": [],
        }

    def test_hashes_and_canonical_name(self):
        self.assertEqual(parse(self.entry), {"ejemplo-paquete": ("1.0", {self.hash})})
        check("ejemplo-paquete", "1.0", {self.hash}, self.response)

    def test_unknown_checksum_wrong_metadata_and_advisory(self):
        for delta in [
            {"info": {"name": "otro", "version": "1.0"}},
            {"urls": []},
            {"vulnerabilities": [{"id": "PYSEC-demo", "withdrawn": None}]},
        ]:
            with self.assertRaises(ValueError):
                check("ejemplo-paquete", "1.0", {self.hash}, self.response | delta)
        self.response["urls"][0]["yanked"] = True
        with self.assertRaises(ValueError):
            check("ejemplo-paquete", "1.0", {self.hash}, self.response)

    def test_unsupported_lock(self):
        for bad in [
            "",
            "-r otro.txt",
            "test==1",
            "pkg>=2",
            "pkg==2 --hash=sha256:abc",
            self.entry + "\n" + self.entry,
        ]:
            with self.assertRaises(ValueError):
                parse(bad)
