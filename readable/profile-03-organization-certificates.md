# 組織憑證格式（政府機關、公司、商業、學校、醫事機構等 14 種）

> 這是官方文件的改寫整理，不是原文，可能有誤；以官方 PDF 為準（見 [來源](../sources.md)）。

本檔涵蓋《政府機關公開金鑰基礎建設憑證及憑證廢止清冊格式剖繪》第 2.4 版的 §1.3.4 到 §1.3.17（頁 37–160），也就是 14 種組織用戶憑證的 To-Be-Signed 格式。這 14 節的表格結構幾乎一樣，所以本檔分成兩部分：先寫一份共同的欄位結構表，再用差異表列出每種憑證不同的地方。

重點：

- 14 種憑證都是 X.509 v3、sha256WithRSAEncryption 簽章、rsaEncryption 公開金鑰，欄位、擴充欄位與編碼規則相同。
- 我把 14 節逐字比對過，內容上的差異只出現在四處：subject 的 X.500 Name、subjectType 的 OID、cardHolderRank 的可填值、以及識別碼屬性（entityOID／uniformOrganizationID／medicalOrganizationID）。
- 其餘文字差異只是斷行不同，或是把「Subject」「政府機關」換成各類別名稱（見 §3.4）。
- 識別碼屬性有三種：政府機關／政府單位／社團法人／財團法人／學校／自由職業事務所／行政法人／其他組織或團體用 entityOID；公司、分公司、商業、有限合夥、有限合夥分支機構用 uniformOrganizationID（8 位數統一編號）；醫事機構用 medicalOrganizationID。
- 只有公司、分公司、商業、有限合夥的 cardHolderRank 可填 `mobile`。
- 醫事機構的 subject X.500 Name 不在本文件定義，由衛生福利部醫事管理系統提供。

---

## 1. 14 種憑證與原文位置

| 原文節 | 憑證種類 | 原文頁範圍 | subject 欄位所在頁 | subjectDirectoryAttributes 所在頁 |
|---|---|---|---|---|
| §1.3.4 | 政府機關 | 37–44 | 38 | 42–43 |
| §1.3.5 | 政府單位 | 45–53 | 47 | 51–52 |
| §1.3.6 | 公司 | 54–62 | 56 | 59–61 |
| §1.3.7 | 分公司 | 63–71 | 64–65 | 68–69 |
| §1.3.8 | 商業 | 72–80 | 73–74 | 77–78 |
| §1.3.9 | 有限合夥 | 81–89 | 82 | 86–87 |
| §1.3.10 | 有限合夥分支機構 | 90–98 | 91 | 95–96 |
| §1.3.11 | 社團法人 | 99–106 | 100 | 104–105 |
| §1.3.12 | 財團法人 | 107–115 | 109 | 113–114 |
| §1.3.13 | 學校 | 116–124 | 118 | 122–123 |
| §1.3.14 | 醫事機構 | 125–133 | 127 | 130–132 |
| §1.3.15 | 自由職業事務所 | 134–142 | 136 | 140–141 |
| §1.3.16 | 行政法人 | 143–151 | 145 | 148–149 |
| §1.3.17 | 其他組織或團體 | 152–160 | 153–154 | 157–158 |

每一節最後的 authorityInfoAccess 欄位會從該節最後一頁接到下一節的第一頁（例如 §1.3.4 的 AIA 從頁 44 接到頁 45）。

---

## 2. 共同欄位結構

以下以 §1.3.4（政府機關）為底本；§1.3.5–§1.3.17 的同名欄位內容相同（subject 與 subjectDirectoryAttributes 例外，見 §3）。

### 2.1 基本欄位

| 欄位 | 內容 | 說明／限制 |
|---|---|---|
| version | v3(2) | GPKI 憑證格式使用 X.509 V3 憑證格式（注意 V3 的值是 2 而不是 3） |
| serialNumber | 憑證序號（Certificate Serial Number） | GPKI 中所使用之憑證序號是一個長度為 16 Bytes 的正整數。根據 DER 編碼對正數所使用的 2's Compliment 規則，有些序號可能會在前面補上 0x00，而使 16 Bytes 的正整數實際上佔用 17 Bytes 的空間 |
| signature | CA 簽發所用之簽章演算法之 AlgorithmIdentifier | 此欄的值必須與外層 SIGNED 憑證之 algorithmIdentifier 欄的值相同 |
| 　.algorithm | sha256WithRSAEncryption (1.2.840.113549.1.1.11) | 簽章演算法之 OID，GPKI 可使用簽章演算法 sha256WithRSAEncryption |
| 　.parameters | NULL | GPKI 使用的簽章演算法不需要 parameters，但其 parameters 必須填上 NULL，不可省略；NULL 之 DER 編碼為 0x0500 |
| issuer | 憑證簽發者（CA）之 X.500 Name | CA 本身的 DN（將由 CA 主管機關訂定之）。依 PKIX 規定，所有 ASN.1 DirectoryString 文字編碼一律使用 UTF-8 編碼 |
| validity | 憑證啟用時間與憑證失效時間 | 憑證效期長度視憑證政策而定 |
| 　.notBefore | 憑證啟用的格林威治時間（GMT），在此時間之前憑證無效 | 見下方「時間編碼」 |
| 　.notAfter | 憑證失效的格林威治時間（GMT），在此時間之後憑證無效 | 見下方「時間編碼」 |
| subject | 憑證簽發對象（Subject）之 X.500 Name | **各種憑證不同，見 §3.1** |
| subjectPublicKeyInfo | 憑證主體的 Public Key Info | 記載 Subject 的 Public Key 類別及 Public Key 的值 |
| 　.algorithm | 代表 subjectPublicKey 類別的 AlgorithmIdentifier | |
| 　　.algorithm | OID rsaEncryption (1.2.840.113549.1.1.1) | Public Key 類別之 OID，GPKI 目前可使用 rsaEncryption 之 Public Key |
| 　　.parameters | NULL | rsaEncryption 演算法雖然不需要 parameters，但其 parameters 必須填上 NULL，不可省略；NULL 之 DER 編碼為 0x0500 |
| 　.subjectPublicKey | BIT STRING，此 BIT STRING 內含 Subject Public Key 的 DER 編碼值 | GPKI 目前可採用 RSA Public Key，其 BIT STRING 的值內含 `RSAPublicKey ::= SEQUENCE { modulus INTEGER, publicExponent INTEGER }` 的 DER 編碼 |
| extensions | SEQUENCE OF Extensions，內容為一串擴充欄位 | 實際在憑證中的順序可能不是照下表的順序 |

**時間編碼**（notBefore、notAfter 相同）：依 PKIX 規定，在 2049/12/31 23:59:59（含）之前使用 UTCTime，格式為 YYMMDDHHMMSSZ；在 2050/01/01 00:00:00（含）之後使用 GeneralizedTime，格式為 YYYYMMDDHHMMSSZ。兩種格式中，即使秒數 SS 為 00 也不可省略，最後的 Z（表示 GMT 時間）也不可省略。

（原文 §1.3.4，頁 37–39；其餘各節的對應頁見 §1 表）

### 2.2 擴充欄位（extensions）

所有擴充欄位的 `.extnValue` 都是 OCTET STRING，其值為該擴充欄位資料結構的 DER 編碼。`critical` 為 FALSE 的欄位，因 FALSE 是 DEFAULT VALUE，DER 編碼中此欄位會被省略；`critical` 為 TRUE 的 keyUsage 則不可省略。

| 擴充欄位 | extnId | critical | 內容與限制 |
|---|---|---|---|
| authorityKeyIdentifier | id-ce-authorityKeyIdentifier (2.5.29.35) | FALSE（non-critical，必定） | 標示 CA 用來簽發本憑證的金鑰是哪一把，以便在 CA 更換金鑰及其本身憑證時判斷應使用哪一張 CA 憑證來檢驗此憑證。AuthorityKeyIdentifier 有三個 Optional 欄位，GPKI 憑證依據 PKIX 只採用 `keyIdentifier`，不使用 `authorityCertIssuer` 與 `authorityCertSerialNumber`。keyIdentifier 依 PKIX 標準，取 Issuing CA 的 Public Key 的 SHA-1 Hash 值（原文另有一處寫「取 Subject 的 Public Key 的 SHA-1 Hash 值」，照原文列出）作為 OCTET STRING 值 |
| subjectKeyIdentifier | id-ce-subjectKeyIdentifier (2.5.29.14) | FALSE（non-critical，必定） | 標示 Subject 所使用的金鑰是哪一把。KeyIdentifier 依 PKIX 標準，取 Subject 的 Public Key 的 SHA-1 Hash 值 |
| keyUsage | id-ce-keyUsage (2.5.29.15) | **TRUE**（critical，必定） | 記載 Subject Public Key 相對應之 Private Key 的用途限制。GPKI 建議每個 Subject 使用的私密金鑰為雙金鑰對（Dual Key Pairs）系統，分為簽章及加解密兩對。驗簽章用憑證：KeyUsage 的 `digitalSignature (0)` bit 設為 1。加密用憑證：`keyEncipherment (2)` 與 `dataEncipherment (3)` 兩個 bit 設為 1。KeyUsage 為 Named BIT STRING |
| certificatePolicies | id-ce-certificatePolicies (2.5.29.32) | FALSE（為了相容性起見設為 non-critical） | 填入 CA 簽發此憑證時所依據的 GPKI Certificate Policy 之 OID。EE Certificate 只能含有 1 個 PolicyInformation；只使用 `policyIdentifier`，不使用 `policyQualifiers`。policyIdentifier 依 CA 簽發時採用的保證等級（Assurance Level），填上代表該保證等級之 GPKI Certificate Policy OID |
| subjectAltName | id-ce-subjectAltName (2.5.29.17) | FALSE（non-critical，必定） | 此欄位為 Optional：若憑證的 Subject 沒有 Email Address，或不希望將 Email Address 公佈在憑證中，可省略。GeneralNames 只含 1 個 GeneralName，選用 CHOICE 中的 `rfc822Name`，記載 Subject 的 Email Address |
| subjectDirectoryAttributes | id-ce-subjectDirectoryAttributes (2.5.29.9) | FALSE（non-critical，必定） | 記錄 Subject 特有的屬性資料；不同憑證種類所使用的屬性欄位會有所不同。**各種憑證不同，見 §3.2、§3.3** |
| cRLDistributionPoints | id-ce-cRLDistributionPoints (2.5.29.31) | FALSE（non-critical，必定） | 提供憑證應用軟體取得相關 CRL 的指引。含 1 至 2 個 DistributionPoint：含兩個時，第 1 個為 Partitioned CRL 的 URL，第 2 個為 Complete CRL 的 URL；只含 1 個時，為 Complete CRL 的 URL。只使用 `distributionPoint`，不使用 `reasons` 與 `cRLIssuer`；distributionPoint 採用 `fullName`，只含 1 個 GeneralName，選用 `uniformResourceIdentifier`。若該 CRL 為 Partitioned CRL，此 URL 必須與該 CRL 之 issuingDistributionPoint 擴充欄位中所記載的 URL 完全相同 |
| authorityInfoAccess | id-pe-authorityInfoAccess (1.3.6.1.5.5.7.1.1) | FALSE（non-critical，必定） | 記載簽發本憑證之 CA 憑證資訊存取位置，並可視需要提供 OCSP 的存取資訊。authorityInfoAccess 是 PKIX 所定義的 Private Extension。AuthorityInfoAccessSyntax 為 SEQUENCE SIZE (1..MAX) OF AccessDescription，至少包含 1 個 caIssuers 這種 AccessDescription，並可視需要加上 ocsp 的 AccessDescription（細節見下表） |

critical 用字：keyUsage 原文為「必定是 critical extension，所以 critical 的值必定是 TRUE」；authorityInfoAccess 原文為「應為 non-critical extension，所以 critical 的值必定是 FALSE」；其餘為「被設定為 non-critical extension」或「必定是 non-critical extension」。

（原文 §1.3.4，頁 39–45）

**authorityInfoAccess 的 AccessDescription**

| accessMethod（OID） | accessLocation | 用途 |
|---|---|---|
| id-ad-caIssuers (1.3.6.1.5.5.7.48.2)，為 PKIX RFC 5280 所定義 | GeneralName 選用 `uniformResourceIdentifier`，記載一個 caIssuers 的 URL | 指向與簽發本憑證之 CA 相關之憑證資訊。該資訊得以單一 DER 編碼之憑證，或 BER/DER 編碼之 CMS (PKCS#7) 憑證串列 (certs-only) 提供；亦可為指向 LDAP 中 CA Entry 之 cACertificate 或 crossCertificatePair Attribute 的 URL 網址 |
| id-ad-ocsp (1.3.6.1.5.5.7.48.1)，為 PKIX RFC 5280 所定義 | GeneralName 選用 `uniformResourceIdentifier`，記載一個 OCSP 服務的 URL | 指向 OCSP 伺服器，可提供本憑證的狀態資訊 |

（原文 §1.3.4，頁 44–45）

---

## 3. 各憑證的差異

### 3.1 subject 的 X.500 Name

所有種類都在 subject 之後加註：依 PKIX 規定，所有 ASN.1 DirectoryString 文字編碼一律使用 UTF-8 編碼。除醫事機構外，每種都有 `C=TW`。

| 節 | 憑證種類 | subject 的格式（原文值） |
|---|---|---|
| §1.3.4 | 政府機關 | `C=TW`<br>`L=縣市名稱`（選擇性欄位，只適用於地方政府）<br>`L=鄉鎮市區名稱`（選擇性欄位，只適用於地方政府）<br>`O=機關(構)的法定名稱`<br>`OU=附屬機關(構)的法定名稱`（選擇性欄位，可以有多層） |
| §1.3.5 | 政府單位 | `C=TW`<br>`L=縣市名稱`（選擇性欄位，只適用於地方政府）<br>`L=鄉鎮市區名稱`（選擇性欄位，只適用於地方政府）<br>`O=機關(構)的法定名稱`<br>`OU=附屬機關(構)或單位的法定名稱`（選擇性欄位，可以有多層）<br>`OU=附屬單位的法定名稱` |
| §1.3.6 | 公司 | `C=TW`<br>`O=公司的正式登記名稱`<br>`serialNumber=憑證管理中心自動給定公司之唯一序號` |
| §1.3.7 | 分公司 | `C=TW`<br>`O=公司的正式登記名稱`<br>`serialNumber=憑證管理中心自動給定公司之唯一序號`<br>`OU=分公司的正式登記名稱` |
| §1.3.8 | 商業 | `C=TW`<br>`L=縣市名稱`（原文此行沒有「選擇性欄位」註記）<br>`O=商業的正式登記名稱`<br>`serialNumber=憑證管理中心自動給定商業之唯一序號`（用以區分同名的商業，從民國 99 年 12 月 25 日起簽發的憑證皆包含 serialNumber 欄位） |
| §1.3.9 | 有限合夥 | `C=TW`<br>`O=有限合夥的正式登記名稱` |
| §1.3.10 | 有限合夥分支機構 | `C=TW`<br>`O=有限合夥的正式登記名稱`<br>`OU=有限合夥分支機構的正式登記名稱` |
| §1.3.11 | 社團法人 | `C=TW`<br>`L=縣市名稱`（選擇性欄位，只適用於地方性社團法人）<br>`L=鄉鎮市區名稱`（選擇性欄位，只適用於地方性社團法人）<br>`O=社團法人的正式登記名稱` |
| §1.3.12 | 財團法人 | `C=TW`<br>`L=縣市名稱`（選擇性欄位，只適用於地方性財團法人）<br>`L=鄉鎮市區名稱`（選擇性欄位，只適用於地方性財團法人）<br>`O=財團法人的正式登記名稱` |
| §1.3.13 | 學校 | 格式一：<br>`C=TW`<br>`L=縣市名稱`（選擇性欄位，只適用於地區性學校）<br>`L=鄉鎮市區名稱`（選擇性欄位，只適用於地區性學校）<br>`O=學校的正式登記名稱`<br>`OU=附屬學校的名稱`（選擇性欄位，只適用於附屬學校）<br>如為學校財團法人所設私立學校時，其 X.500 Name 格式亦可為：<br>`C=TW`<br>`O=學校財團法人的正式登記名稱`<br>`OU=學校的正式登記名稱`<br>`OU=附屬學校的名稱`（選擇性欄位，只適用於附屬學校） |
| §1.3.14 | 醫事機構 | 由衛生福利部醫事管理系統提供（原文未列出格式） |
| §1.3.15 | 自由職業事務所 | `C=TW`<br>`L=縣市名稱`（選擇性欄位，只適用於地區性自由職業事務所）<br>`O=自由職業事務所的正式登記名稱`<br>`serialNumber=自由職業事務所的 OID 識別碼`（用以區分同名的自由職業事務所，此為 option 值） |
| §1.3.16 | 行政法人 | `C=TW`<br>`L=縣市名稱`（選擇性欄位，只適用於地區性行政法人）<br>`O=行政法人的正式登記名稱` |
| §1.3.17 | 其他組織或團體 | `C=TW`<br>`L=縣市名稱`（選擇性欄位，只適用於地區性組織或團體）<br>`L=鄉鎮市名稱`（選擇性欄位，只適用於地區性組織或團體）<br>`O=組織或團體的正式登記名稱`<br>`serialNumber=其他組織或團體的 OID 識別碼`（用以區分同名的組織或團體，此為 option 值） |

幾點可以直接看出的對照（皆來自上表）：

- 有 `serialNumber` 的種類：公司、分公司、商業、自由職業事務所、其他組織或團體。公司／分公司／商業的 serialNumber 是「憑證管理中心自動給定…之唯一序號」；自由職業事務所與其他組織或團體的是「OID 識別碼」，且標為 option 值。
- 鄉鎮層級的 L 欄位：政府機關、政府單位、社團法人、財團法人、學校、其他組織或團體有「縣市」與「鄉鎮市區（其他組織或團體寫「鄉鎮市名稱」）」兩個 L；自由職業事務所、行政法人只有縣市一個 L；商業有縣市 L（原文未標選擇性）；公司、分公司、有限合夥、有限合夥分支機構沒有 L。
- 政府機關的 OU 可以有多層；學校（附屬學校）、分公司、有限合夥分支機構各有自己的 OU。

（原文各節 subject 列，頁碼見 §1 表）

### 3.2 subjectType（Subject 類別屬性）

每種憑證的 subjectDirectoryAttributes 都先有 subjectType 屬性，用來區分此憑證 Subject 的類別。

- `.type` 都是 OID id-chtpki-at-subjectType (2.16.886.1.100.2.1)（代表 Subject Type Attribute 之 OID）。
- `.values` 是 OID `id-chtpki-et-<名稱>`，各種憑證如下。

| 節 | 憑證種類 | `.values`（id-chtpki-et-…） | OID |
|---|---|---|---|
| §1.3.4 | 政府機關 | GovernmentAgency | 2.16.886.1.100.3.2.1.1 |
| §1.3.5 | 政府單位 | governmentUnit | 2.16.886.1.100.3.2.1.2 |
| §1.3.6 | 公司 | company | 2.16.886.1.100.3.2.2.1.1 |
| §1.3.7 | 分公司 | companyBranch | 2.16.886.1.100.3.2.3.3.1 |
| §1.3.8 | 商業 | proprietorship | 2.16.886.1.100.3.2.3.1 |
| §1.3.9 | 有限合夥 | limitedPartnership | 2.16.886.1.100.3.2.2.1.3 |
| §1.3.10 | 有限合夥分支機構 | limitedPartnershipBranch | 2.16.886.1.100.3.2.3.3.2 |
| §1.3.11 | 社團法人 | nonprofitSocietyBasedCorporation | 2.16.886.1.100.3.2.2.2.1 |
| §1.3.12 | 財團法人 | nonprofitFoundationBasedCorporation | 2.16.886.1.100.3.2.2.2.2 |
| §1.3.13 | 學校 | school | 2.16.886.1.100.3.2.11 |
| §1.3.14 | 醫事機構 | medicalOrganization | 2.16.886.1.100.3.2.21 |
| §1.3.15 | 自由職業事務所 | professionalFirm | 2.16.886.1.100.3.2.3.4 |
| §1.3.16 | 行政法人 | publicCorporation | 2.16.886.1.100.3.2.2.3 |
| §1.3.17 | 其他組織或團體 | otherOrganization | 2.16.886.1.100.3.2.49 |

（原文各節 .subjectType，頁：§1.3.4 頁 42；§1.3.5 頁 51；§1.3.6 頁 60；§1.3.7 頁 69；§1.3.8 頁 78；§1.3.9 頁 87；§1.3.10 頁 95–96；§1.3.11 頁 104；§1.3.12 頁 113；§1.3.13 頁 122；§1.3.14 頁 131；§1.3.15 頁 140；§1.3.16 頁 149；§1.3.17 頁 158）

### 3.3 cardHolderRank 與識別碼屬性

#### cardHolderRank（持卡人的正附卡等級）

- `.type`：OID id-chtpki-at-cardHolderRank (2.16.886.1.100.2.2)，代表 Card Holder Rank Attribute 之 OID。
- `.values`：填入 printable 字串，說明「用來區分此憑證 Subject 之卡片持有人是正卡或附卡持有人」。

| 可填值 | 適用的憑證 | 意義 |
|---|---|---|
| `primary`、`secondary` | §1.3.4、§1.3.5、§1.3.10–§1.3.17 | `primary` 表示卡片持有人是正卡持有人；`secondary` 表示卡片持有人是附卡持有人 |
| `primary`、`secondary`、`mobile` | §1.3.6 公司、§1.3.7 分公司、§1.3.8 商業、§1.3.9 有限合夥 | 同上，另 `mobile` 表示持有人使用行動載具，行動載具視為附卡的一種 |

§1.3.14（醫事機構）在 cardHolderRank 的說明欄多了一段註，原文如下：

> （註：正卡的私密金鑰載體一定是 IC 卡，而附卡的私密金鑰載體則可能是 IC 卡，也可能是非 IC 卡類的 Token，例如軟體密碼模組、硬體密碼模組或是其他型態的 Token；凡是使用非 IC 卡的 Token，則其憑證格式將與 IC 卡類的憑證格式相同，唯其 cardHolderRank 一定註記為附卡，以便與正卡有所區別）

#### 識別碼屬性（每種憑證會有其中一種）

| 屬性 | `.type` OID | `.values` | 適用的憑證 |
|---|---|---|---|
| entityOID（個體 OID 屬性，記載此憑證 Subject 的 OID） | id-chtpki-at-entityOID (2.16.886.1.100.2.102)，代表 Entity OID Attribute | 填入該類別之 OID，由 GPKI Naming Authority 統一編配（見下表） | §1.3.4 政府機關、§1.3.5 政府單位、§1.3.11 社團法人、§1.3.12 財團法人、§1.3.13 學校、§1.3.15 自由職業事務所、§1.3.16 行政法人、§1.3.17 其他組織或團體 |
| uniformOrganizationID（統一編號屬性，記載此憑證 Subject 的統一編號） | id-chtpki-at-uniformOrganizationID (2.16.886.1.100.2.101)，代表 Uniform Organization ID Attribute | 填入該 Subject 的統一編號；國內所使用的統一編號有 8 個位數 | §1.3.6 公司、§1.3.7 分公司、§1.3.8 商業、§1.3.9 有限合夥、§1.3.10 有限合夥分支機構 |
| medicalOrganizationID（醫事機構代碼屬性，記載此憑證 Subject 的醫事機構代碼） | id-chtpki-at-medicalOrganizationID (2.16.886.1.100.2.111)，代表 Medical Organization ID Attribute | 填入該醫事機構的醫事機構代碼；此欄位值為一個 ASN.1 UTF8String 格式的字串 | §1.3.14 醫事機構 |

各節 `.values` 的原文措辭：

| 節 | 憑證種類 | 屬性 | `.values` 原文 |
|---|---|---|---|
| §1.3.4 | 政府機關 | entityOID | 填入政府機關之 OID；由 GPKI Naming Authority 統一編配之政府機關 OID |
| §1.3.5 | 政府單位 | entityOID | 填入政府單位 OID；由 GPKI Naming Authority 統一編配之政府單位 OID |
| §1.3.6 | 公司 | uniformOrganizationID | 填入該公司的統一編號；國內所使用的統一編號有 8 個位數 |
| §1.3.7 | 分公司 | uniformOrganizationID | 填入該分公司的統一編號；同上 |
| §1.3.8 | 商業 | uniformOrganizationID | 填入該商業的統一編號；同上 |
| §1.3.9 | 有限合夥 | uniformOrganizationID | 填入該有限合夥的統一編號；同上 |
| §1.3.10 | 有限合夥分支機構 | uniformOrganizationID | 填入該有限合夥分支機構的統一編號；同上 |
| §1.3.11 | 社團法人 | entityOID | 填入社團法人之 OID；由 GPKI Naming Authority 統一編配之社團法人 OID |
| §1.3.12 | 財團法人 | entityOID | 填入財團法人之 OID；由 GPKI Naming Authority 統一編配之財團法人 OID |
| §1.3.13 | 學校 | entityOID | 填入學校之 OID；由 GPKI Naming Authority 統一編配之學校 OID |
| §1.3.14 | 醫事機構 | medicalOrganizationID | 填入該醫事機構的醫事機構代碼；此欄位值為一個 ASN.1 UTF8String 格式的字串 |
| §1.3.15 | 自由職業事務所 | entityOID | 填入自由職業事務所之 OID；由 GPKI Naming Authority 統一編配之自由職業事務所 OID |
| §1.3.16 | 行政法人 | entityOID | 填入行政法人之 OID；由 GPKI Naming Authority 統一編配之行政法人 OID |
| §1.3.17 | 其他組織或團體 | entityOID | 填入組織或團體之 OID；由 GPKI Naming Authority 統一編配之組織或團體 OID |

（原文各節 .cardHolderRank 及其後屬性，頁：§1.3.4 頁 42–43；§1.3.5 頁 51–52；§1.3.6 頁 60–61；§1.3.7 頁 69；§1.3.8 頁 78；§1.3.9 頁 87；§1.3.10 頁 96；§1.3.11 頁 104–105；§1.3.12 頁 113–114；§1.3.13 頁 122–123；§1.3.14 頁 131–132；§1.3.15 頁 140–141；§1.3.16 頁 149；§1.3.17 頁 158）

### 3.4 其他只是用字不同的地方

下列不影響格式內容，列出來是為了說明比對結果：

- **類別名稱代入**：keyUsage 的說明「GPKI 每個 Subject 建議使用…」、subjectAltName 的說明「在 GPKI 政府機關憑證中此欄位只用於記載 Subject 的 Email Address」、subjectDirectoryAttributes 的說明「…憑證會記錄下列屬性」，在各節分別寫成「每個公司」「公司憑證」「分公司憑證」「有限合夥分支機構憑證」等。意思相同。
- **統一編號屬性的說明欄**（§1.3.6–§1.3.10）：「此屬性用來記載此憑證 Subject（公司／分公司／商業／有限合夥／有限合夥分支機構）的統一編號」。
- **§1.3.14 的錯字**：原文 medicalOrganizationID 說明欄寫「Subject（醫事機購）的醫事機構代碼」，「醫事機購」照原文。
- **§1.3.5 的小處**：CRL Distribution Points 說明欄末尾多一個「網址」（「可包含 1 至 2 個 URL 網址」）；entityOID 的 `.values` 寫「填入政府單位 OID」，少一個「之」。
- **欄位名稱大小寫**：§1.3.4 表頭第一列為 `Version`，其他節為 `version`。
- **共同的原文措辭**：14 節的 cRLDistributionPoints 說明欄都寫「記載簽發此交互憑證之 CA 公佈此憑證相關之 CRL 的網址」，其中「交互憑證」照原文（這一句看起來是從交互憑證格式沿用過來的，但我不推論其意義）。

---

## 4. 沒有確定與略過的地方

- 本檔的「共同欄位結構」以 §1.3.4 為底本，其餘 13 節我用逐字（以空白分詞）比對確認同名欄位相同；比對只能發現文字差異，無法看出版面表格的欄位對齊錯誤。
- authorityKeyIdentifier 的 keyIdentifier：原文 §1.3.4 在 `.AuthorityKeyIdentifier` 之下說「取 Subject 的 Public Key 的 SHA-1 Hash 值做為 KeyIdentifier」，而在上一列又說「Key Identifier 的產生方式依照 PKIX 標準，取 Issuing CA 的 Public Key 的 SHA-1 Hash 值」，兩處說法不一致，我在 §2.2 照原文並列，不判斷哪個對。
- 部分欄位的說明欄文字在 PDF 轉出時斷行錯亂（例如 §1.3.11 的 OID 名稱 nonprofitSocietyBasedCorporation、§1.3.17 的 OID 括號被拆成兩行），我依斷行合併；意思沒有疑義，但建議對照 PDF 頁 104、158 確認。
