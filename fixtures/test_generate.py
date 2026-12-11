import datetime
import subprocess
import tempfile
import unittest
from pathlib import Path

import generate as g


def check_shape(case, node, der, where):
    """der 開頭那個元素的標籤、長度和子元素順序要和範本相同；回傳剩下的位元組。"""
    first = der[0]
    case.assertEqual((first >> 6, bool(first & 0x20), first & 0x1F),
                     (g.CLASSES[node["class"]], node["constructed"], node["tag"]), where)
    content, rest = g.read_tlv(der)
    case.assertEqual(len(content), node["length"], where)
    case.assertEqual(len(der) - len(rest) - len(content), node["headerLength"], where)
    if "children" in node:
        if node["tag"] == 3 and not node["constructed"]:
            content = content[1:]
        for c in node["children"]:
            content = check_shape(case, c, content, f"{where}/{c['name']}")
        case.assertEqual(content, b"", where)
    return rest


def verify(paths):
    with tempfile.TemporaryDirectory() as d:
        pem = {}
        for n, p in paths.items():
            pem[n] = Path(d) / f"{n}.pem"
            pem[n].write_bytes(g.openssl("x509", "-inform", "der", "-in", str(p)))
        return [subprocess.run(["openssl", "verify", "-x509_strict", "-CAfile", str(pem["root"]),
                                "-untrusted", str(pem["ca"]), str(pem[n])], capture_output=True, text=True)
                for n in ("user-signing", "user-encryption")]


class Fixtures(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def test_same_shape_as_templates(self):
        paths = g.generate(self.dir.name)
        for name, template in [("root", "root-grca-g3"), ("ca", "ca-moica-g3"),
                               ("user-signing", "user-signing"), ("user-encryption", "user-encryption")]:
            rest = check_shape(self, g.load(template)["root"], paths[name].read_bytes(), name)
            self.assertEqual(rest, b"")

    def test_chain_verifies(self):
        for result in verify(g.generate(self.dir.name)):
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_longer_name_still_verifies(self):
        paths = g.generate(self.dir.name, name="歐陽測試範例")
        self.assertIn("歐陽測試範例".encode(), paths["user-signing"].read_bytes())
        for result in verify(paths):
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_expired(self):
        paths = g.generate(self.dir.name, not_before=datetime.date(2015, 1, 1))
        for result in verify(paths):
            self.assertIn("expired", result.stderr)


if __name__ == "__main__":
    unittest.main()
