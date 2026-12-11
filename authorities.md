# 發證金鑰

下表的指紋、金鑰長度和效期抄自 iamreal 的 [發證者規格](https://github.com/iamreal-tw/iamreal/blob/main/spec/issuers.md)（**轉述**，本文件沒有下載憑證重算）。

| 代 | 憑證 | SHA-256 | 金鑰 | 效期 | 完整廢止清冊 |
|---|---|---|---|---|---|
| G2 | [MOICA2.cer](https://moica.nat.gov.tw/repository/Certs/MOICA2.cer) | `c4c462de463f856804dc898338d2cecb55fba74155851599d8fb7d70218fd1be` | RSA 2048，e = 65537 | 2014-01-02 到 2034-01-02 | `http://moica.nat.gov.tw/repository/MOICA/CRL2/complete.crl` |
| G3 | [MOICA-G3.cer](https://moica.nat.gov.tw/repository/Certs/MOICA-G3.cer) | `ed793fd0d50a2a398049d598982cf01e75f873b532066caec238f800a06ca9da` | RSA 4096，e = 65537 | 2024-01-23 到 2044-01-23 | `http://crl-moica.moi.gov.tw/crl/MOICA-G3-complete.crl` |

MOICA 自己的憑證由政府憑證總管理中心簽發。相關行為見 [CA-01](behaviours.md)。
