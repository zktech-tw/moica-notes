> 這是官方文件的改寫整理，不是原文，可能有誤；以官方 PDF 為準（見 [來源](../sources.md)）。

# 憑證格式剖繪 2.4：CA 憑證、用戶憑證、憑證格式總說明

本檔涵蓋《政府機關公開金鑰基礎建設憑證及憑證廢止清冊格式剖繪》第 2.4 版的 §1.1（CA 憑證）、§1.2（用戶憑證）、§1.3（憑證格式，僅總說明部分，頁 12）。各類憑證的 To-Be-Signed 細部格式在 §1.3.1 以後，不在本檔。

## 重點

- CA 憑證分三種：Self-Signed、Self-Issued、Cross Certificate，必要欄位相同，差別在擴充欄位。
- 用戶憑證共 21 種（政府機關到應用軟體客戶端專屬憑證），都歸為「終端個體憑證（EE Certificate）」，用同一張欄位表。
- 憑證是 X.509 SIGNED 資料：`toBeSigned` + `algorithmIdentifier` + `signature`；簽章演算法為 sha256WithRSAEncryption（1.2.840.113549.1.1.11），`parameters` 必須填 NULL（DER `0x0500`），不可省略。
- 擴充欄位的 critical 規則：keyUsage、basicConstraints（CA 憑證）為 TRUE；多數其他使用到的欄位為 FALSE。
- 主管機關公告採用 PQC 演算法與對應憑證格式時，欄位設計與值的選用依附錄 A 辦理。

> 注意：原文表格中「選擇性」「不使用」的符號在轉換時遺失（只剩「✓」＝必要）。下表我依原文圖例和 critical 欄判讀，見各表附註；有疑義請對照 PDF。

---

## 1. CA 憑證

### 1.1 三種 CA 憑證（原文 §1.1.1，頁 1）

依 X.509 | ISO/IEC 9594-8，CA 憑證（CA Certificate）分三類：

| 種類 | 說明 |
|---|---|
| Self-Signed Certificate（自簽憑證） | 通常是階層式架構中 Root CA 自行簽發的 CA Certificate，為階層式 PKI 中的憑證信任起點。有時在網狀 PKI 中，一般 CA 也可能簽發 Self-signed CA Certificate，作為所有直接信任該 CA 之用戶的信任起點。 |
| Self-Issued Certificate（自發憑證） | GRCA 系統在舊金鑰到期、需更換新 CA 金鑰時使用：由舊 CA 金鑰與新 CA 金鑰互相簽署的憑證，作為新舊金鑰所簽發之下屬 CA 憑證及用戶憑證之間相互信任的橋樑。 |
| Cross Certificate（交互憑證） | 簽發對象不是該 CA 本身，而是其他 CA，做為兩 CA 用戶之間信任的橋樑。階層式 PKI 中上層 CA 簽發給下層 CA（Subordinate CA）的憑證屬此類；與其他 PKI 的 CA 交互認證時，一個 CA 簽發給另一 CA 的憑證亦屬此類。 |

### 1.2 設計原則（原文 §1.1.2，頁 2）

除遵循 X.509 之外，GPKI 的 CA 憑證欄位設計遵循：

- 符合 IETF PKIX Certificate and CRL Profile（RFC 5280）[2]
- 符合 IETF PKIX Qualified Certificates Profile（RFC 3739）[3]
- 與 Asia PKI Consortium 憑證規格 [4] 相容
- 與 FPKI 憑證規格 [5] 相容
- 與歐盟憑證規格 [6] 相容
- 與 Web Browser 相容
- 盡量不要使用 X.509 v2 欄位（依 RFC 5280 的建議）

主管機關公告採用 PQC 演算法及其因應的憑證格式時，CA 憑證欄位的設計與值的選用，應依本文件附錄 A 辦理。

### 1.3 CA 憑證的基本欄位（原文 §1.1.3，頁 2–3）

「✓」＝必要欄位（Required Field）；空白＝該類 CA 憑證不使用此欄位。

| 欄位 | Self-Signed | Self-Issued | Cross |
|---|---|---|---|
| version | ✓ | ✓ | ✓ |
| serialNumber | ✓ | ✓ | ✓ |
| signature | ✓ | ✓ | ✓ |
| issuer | ✓ | ✓ | ✓ |
| validity | ✓ | ✓ | ✓ |
| subject | ✓ | ✓ | ✓ |
| subjectPublicKeyInfo | ✓ | ✓ | ✓ |
| issuerUniqueIdentifier | 不使用 | 不使用 | 不使用 |
| subjectUniqueIdentifier | 不使用 | 不使用 | 不使用 |
| extensions | ✓ | ✓ | ✓ |

### 1.4 CA 憑證的擴充欄位（原文 §1.1.3，頁 3–6）

圖例（頁 3）：「✓」＝必要擴充欄位（Required Extension Field）；另有「選擇性」（Optional）與「不使用」兩種符號，轉換後遺失。Critical 欄：

- **TRUE**：若使用此擴充欄位，則須標示為 critical。
- **FALSE**：若使用則必標示為 non-critical。原文誤印為「FLASE」，此處依文意寫 FALSE。
- **N/A**：GPKI 不在 CA 憑證中使用該擴充欄位，無所謂 critical / non-critical。

下表每格格式為「必要與否／critical」。Self-Issued 與 Cross Certificate 兩張原表內容相同，合併為一欄。

| 擴充欄位 | Self-Signed | Self-Issued 與 Cross Certificate |
|---|---|---|
| authorityKeyIdentifier | 不使用／N/A | 必要 ✓／FALSE |
| subjectKeyIdentifier | 必要 ✓／FALSE | 必要 ✓／FALSE |
| keyUsage | 必要 ✓／TRUE | 必要 ✓／TRUE |
| privateKeyUsagePeriod | 不使用／N/A | 不使用／N/A |
| certificatePolicies | 不使用／N/A | 必要 ✓／FALSE |
| policyMappings | 不使用／N/A | 必要 ✓／FALSE |
| subjectAltName | 不使用／N/A | 不使用／N/A |
| issuerAltName | 不使用／N/A | 不使用／N/A |
| subjectDirectoryAttribute | 不使用／N/A | 不使用／N/A |
| basicConstraints | 必要 ✓／TRUE | 必要 ✓／TRUE |
| nameConstraints | 不使用／N/A | 不使用／N/A |
| policyConstraints | 不使用／N/A | 選擇性（見下註）／TRUE |
| extKeyUsage | 不使用／N/A | 不使用／N/A |
| cRLDistributionPoints | 不使用／N/A | 必要 ✓／FALSE |
| inhibitAnyPolicy | 不使用／N/A | 選擇性（見下註）／TRUE |
| freshestCRL | 不使用／N/A | 不使用／N/A |
| authorityInfoAccess | 不使用／N/A | 必要 ✓／FALSE |
| subjectInfoAccess | 不使用／N/A | 不使用／N/A |
| hashedRootKey | 見下註／N/A | 不使用／N/A |

註：

- Self-Signed 的 hashedRootKey 欄原文有備註「（101 年 9 月後不再包含此欄位）」，critical 欄為 N/A。
- Self-Issued / Cross 的 policyConstraints 與 inhibitAnyPolicy：原文該格符號遺失，但 critical 欄為 TRUE（非 N/A），我據此判讀為選擇性欄位。請對照 PDF 頁 5–6 確認。
- Self-Signed 表的「不使用」皆依原文 critical 欄為 N/A 判讀。

（原文 §1.1.3，頁 3–6）

---

## 2. 用戶憑證

### 2.1 用戶憑證的種類與簽發對象（原文 §1.2.1，頁 6–9）

GPKI 用戶憑證目前有下列 21 種：

| # | 憑證 | 簽發對象 |
|---|---|---|
| 1 | 政府機關(構)憑證 | 中央政府機關、地方政府機關、公營事業及公立機構。 |
| 2 | 政府單位憑證 | 上述政府機關(構)之附屬單位，或附屬單位的附屬單位。 |
| 3 | 公司憑證 | 依我國公司法在我國登記設立的本國公司。 |
| 4 | 分公司憑證 | 依我國公司法在我國登記設立的分公司。 |
| 5 | 商業憑證 | 依我國商業登記法在我國登記設立的商業。 |
| 6 | 有限合夥憑證 | 依我國有限合夥法在我國登記設立的有限合夥。 |
| 7 | 有限合夥分支機構憑證 | 依我國有限合夥法在我國登記設立有限合夥之分支機構。 |
| 8 | 社團法人憑證 | 依我國民法在我國登記設立的全國性或地方性社團法人。 |
| 9 | 財團法人憑證 | 依我國民法在我國登記設立的全國性或地方性財團法人。 |
| 10 | 學校憑證 | 依我國教育相關法規在我國登記設立的各級公私立學校。 |
| 11 | 醫事機構憑證 | 依據我國醫事相關法規立案登記之公立、私立、法人醫事機構。 |
| 12 | 自由職業事務所憑證 | 依我國各種專業證照相關法規在我國登記設立的自由職業事務所。 |
| 13 | 行政法人憑證 | 除國家及地方自治團體外，由中央目的事業主管機關，為執行特定公共任務，依法律設立具人事及財務自主性之公法人。 |
| 14 | 其他組織或團體憑證 | 在我國登記設立之上述範圍以外的其他組織或團體。 |
| 15 | **自然人憑證** | 依我國戶籍法在我國設有戶籍的自然人。 |
| 16 | 外來人口自然人憑證 | 依我國移民署相關法規及外國人停留居留及永久居留辦法，在我國申請停留並經許可的外來人口自然人。 |
| 17 | 醫事人員憑證 | 依據我國醫事相關法規取得醫事服務資格之醫事人員。 |
| 18 | 伺服器應用軟體憑證 | 政府機關（構）及政府單位的伺服器應用軟體，或由醫事機構建置、用於醫療、健保或公共衛生等相關醫事服務用途的伺服器應用軟體，包括 TLS 類、專屬類或時戳伺服器應用軟體等。見下註。 |
| 19 | OCSP 伺服器憑證 | 線上憑證狀態通訊協定（OCSP）伺服器所使用的憑證。 |
| 20 | 一站式專屬授權憑證 | 公司、商業及有限合夥之一站式線上申請作業網站授權使用者。 |
| 21 | 應用軟體客戶端專屬憑證 | 組織及團體建置的服務軟體之應用，與「公司與商業及有限合夥一站式線上申請作業網站」辦理新公司、新商業或新有限合夥設立登記之應用。 |

第 18 項註：

- 時戳伺服器應用軟體指提供 RFC 3161 Time-Stamp Protocol（TSP）服務的伺服器。
- 伺服器應用軟體的用途是否合於「用於醫事服務用途」，由衛生福利部認定。

第 20 項「一站式專屬授權憑證」是原文簡稱，全名為「公司與商業及有限合夥一站式線上申請作業網站之專屬授權憑證」。

### 2.2 設計原則（原文 §1.2.2，頁 9–10）

除遵循 X.509 之外，用戶憑證欄位設計遵循：

- RFC 5280 [2]、RFC 3739 [3]
- 與 Asia PKI Consortium [4]、FPKI [5]、歐盟 [6] 憑證規格相容
- 與 Web Browser 相容
- 與 TLS（含 HTTPS）等通訊協定 [7,8] 所使用的憑證規格相容
- 與 Internet IP Security（IPsec）憑證規格 [9] 相容
- 盡量不要使用 X.509 v2 欄位（依 RFC 5280 的建議）

主管機關公告採用 PQC 演算法及其因應的憑證格式時，用戶憑證欄位的設計與值的選用，應依本文件附錄 A 辦理。

### 2.3 用戶憑證的基本欄位（原文 §1.2.3，頁 10–11）

所有用戶憑證共用「終端個體憑證（EE Certificate）」一張欄位表。「✓」＝必要欄位；空白＝該類憑證不需使用。

| 欄位 | EE Certificate |
|---|---|
| version | ✓ |
| serialNumber | ✓ |
| signature | ✓ |
| issuer | ✓ |
| validity | ✓ |
| subject | ✓ |
| subjectPublicKeyInfo | ✓ |
| issuerUniqueIdentifier | 不使用 |
| subjectUniqueIdentifier | 不使用 |
| extensions | ✓ |

### 2.4 用戶憑證的擴充欄位（原文 §1.2.3，頁 11–12）

圖例同 CA 憑證：「✓」＝必要；「選擇性」「不使用」符號遺失。Critical 欄：TRUE＝若使用則必須標示為 critical；FALSE＝若使用則必標示為 non-critical；N/A＝不使用該擴充欄位，無 critical / non-critical 問題。（原文此處寫「在 CA 憑證中不使用」，措辭照原文。）

| 擴充欄位 | 必要與否 | critical |
|---|---|---|
| authorityKeyIdentifier | 必要 ✓ | FALSE |
| subjectKeyIdentifier | 必要 ✓ | FALSE |
| keyUsage | 必要 ✓ | TRUE |
| privateKeyUsagePeriod | 不使用 | N/A |
| certificatePolicies | 必要 ✓ | FALSE |
| policyMappings | 不使用 | N/A |
| subjectAltName | 選擇性（見下註） | FALSE |
| issuerAltName | 不使用 | N/A |
| subjectDirectoryAttribute | 選擇性（見下註） | FALSE |
| basicConstraints | 不使用 | N/A |
| nameConstraints | 不使用 | N/A |
| policyConstraints | 不使用 | N/A |
| extKeyUsage | 不使用 | N/A |
| cRLDistributionPoints | 必要 ✓ | FALSE |
| inhibitAnyPolicy | 不使用 | N/A |
| freshestCRL | 不使用 | N/A |
| authorityInfoAccess | 必要 ✓ | FALSE |
| subjectInfoAccess | 不使用 | N/A |
| hashedRootKey | 不使用 | N/A |

註：subjectAltName 與 subjectDirectoryAttribute 兩列在原文符號遺失，但 critical 欄為 FALSE（非 N/A），我據此判讀為選擇性。請對照 PDF 頁 11 確認。各憑證種類實際用哪些欄位，以 §1.3.x 各類 To-Be-Signed 格式為準（不在本檔）。

---

## 3. 憑證格式總說明（原文 §1.3，頁 12）

GPKI 採用 X.509 公開金鑰憑證 [1]，是一種 SIGNED 資料。格式如下，對各類憑證都相同；各類憑證只有 To-Be-Signed 內容不同。

| 欄位 | 內容 | 說明 |
|---|---|---|
| toBeSigned | To-Be-Signed 憑證（尚未簽章的憑證） | 格式遵循 X.509 標準，內容隨憑證種類而異；各類內容見後面章節。 |
| algorithmIdentifier | CA 對此憑證簽章所用之簽章演算法的 AlgorithmIdentifier | 值必須與 toBeSigned 憑證內的 `signature` 欄的值相同。 |
| &nbsp;&nbsp;.algorithm | 簽章演算法的 OID：sha256WithRSAEncryption（1.2.840.113549.1.1.11） | GPKI 可使用簽章演算法 sha256WithRSAEncryption。 |
| &nbsp;&nbsp;.parameters | NULL | GPKI 使用的簽章演算法不需要 parameters，但 parameters 必須填上 NULL，不可省略；NULL 的 DER 編碼為 0x0500。 |
| signature | CA 對憑證的簽章 | CA 對 toBeSigned 欄位中的 To-Be-Signed 憑證所做的簽章。 |

（原文頁 12 末尾一句「各類憑證內部的 To-Be-…」被頁面截斷，接續內容在下一檔 §1.3.1，不在本檔。）

---

## 轉換不清與略過

- 「選擇性」「不使用」符號遺失，上列判讀見各表附註。
- Cross Certificate 擴充欄位表的標題在頁 5 末，內容在頁 6 開頭；我依相同順序與數值判讀為與 Self-Issued 相同。
- 略過：頁首尾連結、文獻編號 [1]–[9] 的內容（見原文 §3 參考文獻）。
