#!/usr/bin/env python3
"""用 templates/ 的形狀做一條假的憑證鏈：根、發證、持卡人簽章、持卡人加密。

只用 Python 標準函式庫和 openssl。所有值都是假的。
"""
import argparse
import datetime
import hashlib
import json
import secrets
import subprocess
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent / "templates"
CLASSES = {"universal": 0, "application": 1, "context": 2, "private": 3}
SHA256_RSA = "2a864886f70d01010b"


def load(name):
    return json.loads((TEMPLATES / f"{name}.json").read_text())


def openssl(*args, data=None):
    return subprocess.run(["openssl", *args], input=data, check=True, capture_output=True).stdout


def encode(node, content):
    tag, cls = node["tag"], CLASSES[node["class"]]
    assert tag < 31, "多位元組標籤沒有做"
    first = cls << 6 | (0x20 if node["constructed"] else 0) | tag
    n = len(content)
    if n < 128:
        return bytes([first, n]) + content
    size = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([first, 0x80 | len(size)]) + size + content


def child(node, *names):
    for name in names:
        node = next(c for c in node["children"] if c["name"] == name)
    return node


def read_tlv(der):
    """回傳（內容, 剩下的）。"""
    n, i = der[1], 2
    if n & 0x80:
        i = 2 + (n & 0x7F)
        n = int.from_bytes(der[2:i], "big")
    return der[i:i + n], der[i + n:]


class Key:
    def __init__(self, path, bits):
        self.path = path
        openssl("genrsa", "-out", str(path), str(bits))
        self.public = openssl("rsa", "-in", str(path), "-RSAPublicKey_out", "-outform", "DER")
        self.modulus, _ = read_tlv(read_tlv(self.public)[0])  # 含開頭的 00
        self.id = hashlib.sha1(self.public).digest()

    def sign(self, data):
        return openssl("dgst", "-sha256", "-sign", str(self.path), data=data)


def serial(length):
    if length == 17:  # 最高位元是 1，DER 要補 00
        return b"\x00" + bytes([0x80 | secrets.randbelow(128)]) + secrets.token_bytes(length - 2)
    return bytes([1 + secrets.randbelow(127)]) + secrets.token_bytes(length - 1)


def url(length):
    head = "http://fixture.invalid/"
    assert length >= len(head)
    return (head + "a" * (length - len(head))).encode()


def add_years(day, years):
    return day.replace(year=day.year + years, day=min(day.day, 28))


def time(node, day):
    form = "%y%m%d000000Z" if node["tag"] == 23 else "%Y%m%d000000Z"
    return day.strftime(form).encode()


def certificate(template, *, key, issuer_key, subject, not_before, name, card_serial):
    """subject 是 None 時用範本自己的主體欄位填假值，否則照抄（發證端的名稱）。"""
    root = template["root"]
    values = {
        "serialNumber": serial(child(root, "tbsCertificate", "serialNumber")["length"]),
        "notBefore": not_before,
        "notAfter": add_years(not_before, template["validityYears"]),
    }

    def content(node, path):
        leaf = path[-1]
        if "children" in node:
            unused = b"\x00" if node["tag"] == 3 and not node["constructed"] else b""
            return unused + b"".join(encode(c, content(c, path + (c["name"],))) for c in node["children"])
        if "hex" in node:
            return bytes.fromhex(node["hex"])
        if leaf == "serialNumber" and "subject" in path:
            return card_serial.encode()
        if leaf == "serialNumber":
            return values["serialNumber"]
        if leaf in ("notBefore", "notAfter"):
            return time(node, values[leaf])
        if leaf == "countryName":
            return b"TW"
        if leaf == "commonName":
            return name.encode()
        if leaf == "modulus":
            assert len(key.modulus) == node["hidden"]["bytes"], "金鑰長度和範本不同"
            return key.modulus
        if "authorityKeyIdentifier" in path:
            return issuer_key.id
        if "subjectKeyIdentifier" in path:
            return key.id
        if "subjectDirectoryAttributes" in path:
            return b"0" * node["hidden"]["bytes"]  # 身分證字號末四碼的位置
        if "cRLDistributionPoints" in path or "authorityInfoAccess" in path:
            return url(node["hidden"]["bytes"])
        raise ValueError("範本裡有沒處理的欄位：" + "/".join(path))

    tbs, algorithm, signature = root["children"]
    assert child(algorithm, "OBJECT")["hex"] == SHA256_RSA, "只做了 sha256WithRSAEncryption"
    if subject is not None:
        tbs = dict(tbs, children=[dict(subject, name="subject") if c["name"] == "subject" else c
                                  for c in tbs["children"]])
    body = encode(tbs, content(tbs, ("tbsCertificate",)))
    return encode(root, body
                  + encode(algorithm, content(algorithm, ("signatureAlgorithm",)))
                  + encode(signature, b"\x00" + issuer_key.sign(body)))


def generate(out, *, name="王小明", not_before=datetime.date(2024, 6, 1), card_serial="0000000000000001"):
    """寫出四張憑證（DER）和四把私鑰到 out/，回傳憑證路徑。"""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    templates = {n: load(n) for n in ("root-grca-g3", "ca-moica-g3", "user-signing", "user-encryption")}

    def issuer(n):
        return child(templates[n]["root"], "tbsCertificate", "issuer")

    def key(n, bits):
        return Key(out / f"{n}.key.pem", bits)

    root_key, ca_key = key("root", 4096), key("ca", 4096)
    users = {n: key(n, 2048) for n in ("user-signing", "user-encryption")}
    certs = {
        "root": certificate(templates["root-grca-g3"], key=root_key, issuer_key=root_key,
                            subject=issuer("root-grca-g3"), not_before=datetime.date(2020, 1, 1),
                            name=None, card_serial=None),
        "ca": certificate(templates["ca-moica-g3"], key=ca_key, issuer_key=root_key,
                          subject=issuer("user-signing"), not_before=datetime.date(2024, 1, 1),
                          name=None, card_serial=None),
    }
    for n, k in users.items():
        certs[n] = certificate(templates[n], key=k, issuer_key=ca_key, subject=None,
                               not_before=not_before, name=name, card_serial=card_serial)
    paths = {}
    for n, der in certs.items():
        paths[n] = out / f"{n}.der"
        paths[n].write_bytes(der)
    return paths


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="out", help="輸出資料夾（預設 out）")
    parser.add_argument("--name", default="王小明", help="持卡人姓名；長度不同，後面的欄位位置跟著移動")
    parser.add_argument("--not-before", type=datetime.date.fromisoformat, default=datetime.date(2024, 6, 1),
                        help="持卡人憑證的生效日 YYYY-MM-DD；設早於五年前就是過期憑證")
    args = parser.parse_args()
    for path in generate(args.out, name=args.name, not_before=args.not_before).values():
        print(path)
