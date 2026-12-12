# 憑證和清冊的格式

欄位、型別和順序以《格式剖繪》第 2.4 版為準：自然人憑證是 §1.3.18（頁 161–169），外來人口是 §1.3.19（頁 170–178），清冊是第 2 章（頁 243–268）。標「實測」的是一張真卡讀出的四張憑證（G3 這條鏈，見[觀察紀錄](observations/2026-12-11-certificate-shape.md)），完整的樹狀結構在 [`fixtures/templates/`](fixtures/templates/)。只有一張卡，長度不要當成規則。

## 持卡人簽章用憑證

整張 DER 1470 位元組（加密用的 1471，差在序號前面補的 00）。簽章演算法 sha256WithRSAEncryption，`parameters` 必須是 NULL。

| 欄位 | 型別 | 內容長度（位元組） | 因人或因憑證而異 |
|---|---|---|---|
| version | [0] INTEGER | v3 | 否 |
| serialNumber | INTEGER | 16 個位元組的正整數；最高位元為 1 時前面補 `00`，DER 佔 17（實測：簽章用 16、加密用 17） | 是 |
| issuer | C、O、OU | O 9、OU 27 | 否。TW、行政院、內政部憑證管理中心（UTF8String） |
| notBefore、notAfter | UTCTime（2050 年起 GeneralizedTime） | 各 13 | 是 |
| subject C | PrintableString | 2 | 否 |
| subject CN（姓名） | UTF8String | 9（三個中文字） | 是。長度也會變 |
| subject serialNumber | PrintableString | 16（十六個數字） | 是 |
| modulus | INTEGER | 257（RSA 2048，含開頭的 00） | 是 |
| publicExponent | INTEGER | 3（65537） | 否 |
| signatureValue | BIT STRING | 513（RSA 4096） | 是 |

subject 的 CN 是戶籍登記的中文姓名，serialNumber 是個人序號（流水號，用來區分同名的人）。姓名之後的每個欄位，位置都跟著姓名長度移動；序號長度也會讓它後面的欄位移動。

## 延伸欄位和順序

格式剖繪列的順序（並註明實際順序可能不同），持卡人憑證：authorityKeyIdentifier、subjectKeyIdentifier、keyUsage（critical）、certificatePolicies、subjectAltName（選用）、subjectDirectoryAttributes、cRLDistributionPoints、authorityInfoAccess。

| 憑證（實測） | 順序 |
|---|---|
| 持卡人（簽章、加密相同） | authorityKeyIdentifier、subjectKeyIdentifier、keyUsage（critical）、certificatePolicies、subjectDirectoryAttributes、cRLDistributionPoints、authorityInfoAccess |
| MOICA 發證憑證 | authorityKeyIdentifier、subjectKeyIdentifier、keyUsage（critical）、cRLDistributionPoints、authorityInfoAccess、basicConstraints（critical）、certificatePolicies |
| GRCA 根憑證 | basicConstraints（critical）、subjectKeyIdentifier、keyUsage（critical） |

### 持卡人憑證的內容

- **keyUsage**：簽章用是 `digitalSignature`；加密用是 `keyEncipherment`、`dataEncipherment`（格式剖繪頁 163–165，實測一致）。
- **certificatePolicies**：只有一個 policyIdentifier，沒有 qualifiers。實測是 `2.16.886.101.0.3.3`。
- **subjectAltName**：選用，只放電子郵件（rfc822Name）；沒有信箱或不願公布時省略（頁 165）。實測：沒有。
- **subjectDirectoryAttributes**（頁 166–167）：
  - `subjectType`（`2.16.886.1.100.2.1`）：國民是 OID `2.16.886.1.100.3.1.1`，外來人口是 `2.16.886.1.100.3.1.9`。
  - `cardHolderRank`（`2.16.886.1.100.2.2`）：選用，printable 字串。沒有就是正卡；國民憑證有的話只可是 `secondary`（附卡）或 `mobile`（行動載具）；外來人口另外可以是 `primary`。
  - `tailOfPersonalID`（`2.16.886.1.100.2.51`）：身分證字號末 4 碼。
  - 實測：兩個屬性，`subjectType` 和 `tailOfPersonalID`（四個數字）。附卡和行動憑證會多一個 `cardHolderRank`，沒有實物可核對。
- **cRLDistributionPoints**：1 或 2 個網址；兩個時第 1 個是部分清冊，第 2 個是完整清冊（頁 167–168）。實測：兩個，50 和 53 位元組。
- **authorityInfoAccess**：發證憑證和 OCSP 兩個網址（實測 59、33 位元組）。

## 清冊

第 2 章（頁 243–268）定義三種：完整清冊、異動清冊（Delta）、部分清冊（Partitioned，有 `issuingDistributionPoint`）。使用的原因碼和移除規則見[行為](behaviours.md)的 REV-02、REV-05、REV-06。欄位的逐項整理還沒做；真實清冊也還沒有人解析過。
