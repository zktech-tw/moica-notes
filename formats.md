# 憑證和清冊的格式

欄位依照《政府機關公開金鑰基礎建設憑證及憑證廢止清冊格式剖繪》（作業基準 §7.1，頁 62）。**這份剖繪還沒有人讀過原文**。

下面是**實測**：一張真卡讀出的四張憑證（G3 這條鏈，見[觀察紀錄](observations/2026-12-11-certificate-shape.md)）。完整的樹狀結構在 [`fixtures/templates/`](fixtures/templates/)。只有一張卡，長度不要當成規則。

## 持卡人簽章用憑證

整張 DER 1470 位元組（加密用的是 1471）。簽章演算法 sha256WithRSAEncryption。

| 欄位 | 型別 | 內容長度（位元組） | 因人或因憑證而異 |
|---|---|---|---|
| version | [0] INTEGER | v3 | 否 |
| serialNumber | INTEGER | 16（加密用的 17） | 是。長度也會變，最高位元是 1 時前面補 00 |
| issuer | C、O、OU | O 9、OU 27 | 否。TW、行政院、內政部憑證管理中心（UTF8String） |
| notBefore、notAfter | UTCTime | 各 13 | 是 |
| subject C | PrintableString | 2 | 否 |
| subject CN（姓名） | UTF8String | 9（三個中文字） | 是。長度也會變 |
| subject serialNumber | PrintableString | 16（十六個數字） | 是 |
| modulus | INTEGER | 257（RSA 2048，含開頭的 00） | 是 |
| publicExponent | INTEGER | 3（65537） | 否 |
| signatureValue | BIT STRING | 513（RSA 4096） | 是 |

姓名之後的每個欄位，位置都跟著姓名長度移動；序號長度也會讓它後面的欄位移動。

## 延伸欄位和順序

| 憑證 | 順序 |
|---|---|
| 持卡人（簽章、加密相同） | authorityKeyIdentifier、subjectKeyIdentifier、keyUsage（critical）、certificatePolicies、subjectDirectoryAttributes、cRLDistributionPoints、authorityInfoAccess |
| MOICA 發證憑證 | authorityKeyIdentifier、subjectKeyIdentifier、keyUsage（critical）、cRLDistributionPoints、authorityInfoAccess、basicConstraints（critical）、certificatePolicies |
| GRCA 根憑證 | basicConstraints（critical）、subjectKeyIdentifier、keyUsage（critical） |

### 持卡人憑證的內容

- **keyUsage**：簽章用是 `digitalSignature`；加密用是 `keyEncipherment`、`dataEncipherment`。
- **certificatePolicies**：`2.16.886.101.0.3.3`。
- **subjectDirectoryAttributes**：兩個屬性。第一個 `2.16.886.1.100.2.1`，值是 OID `2.16.886.1.100.3.1.1`；第二個 `2.16.886.1.100.2.51`，值是四個數字的 UTF8String。意思依 iamreal [ADR-0011](https://github.com/iamreal-tw/iamreal/blob/main/docs/adr/0011-accept-only-citizen-primary-card-certificates.md)（**轉述**）是身分類別（國民）和身分證字號末四碼。
- **cRLDistributionPoints**：兩個網址（50、53 位元組）。
- **authorityInfoAccess**：發證憑證和 OCSP 兩個網址（59、33 位元組）。
- 沒有 subjectAltName，也就沒有電子郵件。

## 清冊

還沒整理。卡片上讀不到，要解析公開的清冊。
