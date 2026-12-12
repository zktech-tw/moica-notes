# 格式剖繪 2.4（五）：伺服器／應用軟體類憑證與憑證廢止清冊（CRL）

> 這是官方文件的改寫整理，不是原文，可能有誤；以官方 PDF 為準（見 [來源](../sources.md)）。

## 本檔涵蓋範圍

來源是「政府公開金鑰基礎建設（GPKI）憑證及憑證廢止清冊格式剖繪」第 2.4 版的後半部，頁 188–270：

| 原文章節 | 內容 | 頁 |
|---|---|---|
| 1.3.21 | To-Be-Signed 伺服器應用軟體憑證（TLS 類、專屬類、時戳伺服器） | 188–217 |
| 1.3.22 | To-Be-Signed OCSP 伺服器憑證 | 217–224 |
| 1.3.23 | To-Be-Signed 一站式專屬授權憑證 | 224–233 |
| 1.3.24 | To-Be-Signed 應用軟體客戶端專屬憑證 | 233–242 |
| 2 | 憑證廢止清冊格式剖繪（Complete／Delta／Partitioned CRL，完整保留） | 243–268 |
| 3 | 參考文獻 | 269–270 |

這五種憑證都不是自然人憑證，而是給機關、機構、公司等主體的伺服器、OCSP、授權、應用軟體用的憑證。放在這裡是因為它們和 CRL 共用同一套欄位規則（簽章演算法、時間格式、擴充欄位寫法），一起讀比較省事。

## 重點

- 五種憑證的骨架一樣：X.509 v3、sha256WithRSAEncryption、RSA 公開金鑰、序號 16 Bytes、SHA-1 的 Key Identifier。差別主要在 subject 格式、keyUsage、extKeyUsage、subjectAltName、subjectDirectoryAttributes 五處（見第一部分的總表）。
- critical 規則固定：keyUsage 與 extKeyUsage 必為 critical（TRUE），其餘擴充欄位一律 non-critical（FALSE）。
- CRL 分三類：Complete CRL、Delta CRL、Partitioned CRL。外層 SIGNED 格式相同，差別在 To-Be-Signed 內容與 CRL 擴充欄位：Complete 可含 freshestCRL；Delta 必含 deltaCRLIndicator；Partitioned 必含 issuingDistributionPoint。
- CRL Entry 只使用 reasonCode（non-critical）；invalidityDate 等其他 Entry 擴充欄位不使用。removeFromCRL(8) 只能出現在 Delta CRL。
- 憑證的 CRLDistributionPoints 若有兩個 URL，第 1 個是 Partitioned CRL、第 2 個是 Complete CRL；只有一個時是 Complete CRL。Partitioned CRL 的 URL 必須與該 CRL 的 issuingDistributionPoint 內的 URL 完全相同。
- 此版文件另有附錄 A 規範 PQC 演算法與對應的憑證／CRL 格式，不在本檔範圍。

---

# 第一部分　伺服器／應用軟體類憑證

## 1. 五類憑證與用途

（原文 §1.3.21 開頭，頁 188；§1.3.23，頁 224；§1.3.24，頁 233）

| 憑證 | 簽發對象 | 原文章節 |
|---|---|---|
| TLS 類伺服器應用軟體憑證 | 政府機關（構）、政府單位所建置的 TLS 伺服器 | §1.3.21.1 |
| 專屬類伺服器應用軟體憑證 | 政府機關（構）、政府單位、或醫事機構所建置的特殊用途伺服器應用軟體（例如提供身分識別服務的伺服器） | §1.3.21.2 |
| 時戳伺服器應用軟體憑證 | 政府機關（構）、政府單位、或醫事機構所建置的時戳伺服器（Timestamp Server） | §1.3.21.3 |
| OCSP 伺服器憑證 | 政府機關（構）、政府單位建置之伺服器應用軟體，或醫事機構建置的伺服器應用軟體（原文 subject 格式分這兩種） | §1.3.22 |
| 一站式專屬授權憑證 | 「公司、商業及有限合夥一站式線上申請作業網站」的授權使用者（公司、商業或有限合夥），持卡人限定為附卡持有人 | §1.3.23 |
| 應用軟體客戶端專屬憑證 | 組織及團體建置的服務軟體應用；或用於一站式網站辦理新公司、新商業、新有限合夥設立登記的應用 | §1.3.24 |

§1.3.21 總說明：簽發對象為政府機關（構）及政府單位的伺服器應用軟體，或由醫事機構建置而用於醫療、健保或公共衛生等相關醫事服務用途的伺服器應用軟體。

## 2. 五類憑證共通的規則

以下在 §1.3.21.1–§1.3.24 的各節表格中逐字重複，除非第 3 節另有說明，否則各類相同。

### 2.1 基本欄位

（原文 §1.3.21.1，頁 188–191；其餘各節同）

| 欄位 | 值／規則 |
|---|---|
| version | v3(2)。X.509 V3 的值是 2 不是 3 |
| serialNumber | 長度 16 Bytes 的正整數。依 DER 對正數的 2's complement 規則，有些序號前面會補 0x00，使 16 Bytes 的正整數實際佔 17 Bytes。TLS 類另說明此序號由 CSPRNG（Cryptographically Secure Pseudorandom Number Generator）產生 |
| signature | 值必須與外層 SIGNED 憑證的 algorithmIdentifier 相同 |
| signature.algorithm | sha256WithRSAEncryption（1.2.840.113549.1.1.11） |
| signature.parameters | 必須填 NULL，不可省略；NULL 的 DER 編碼為 0x0500 |
| issuer | CA 本身的 DN（由 CA 主管機關訂定）。所有 ASN.1 DirectoryString 一律使用 UTF-8 編碼（依 PKIX） |
| validity | 效期長度視憑證政策而定 |
| validity.notBefore／notAfter | 2049/12/31 23:59:59（含）之前用 UTCTime，格式 YYMMDDHHMMSSZ；2050/01/01 00:00:00（含）之後用 GeneralizedTime，格式 YYYYMMDDHHMMSSZ。秒數 SS 即使是 00 也不可省略，結尾 Z（GMT）也不可省略 |
| subjectPublicKeyInfo.algorithm.algorithm | rsaEncryption（1.2.840.113549.1.1.1），GPKI 目前可使用 |
| subjectPublicKeyInfo.algorithm.parameters | 必須填 NULL，不可省略（0x0500） |
| subjectPublicKey | BIT STRING，內含 DER 編碼的 RSAPublicKey ::= SEQUENCE { modulus INTEGER, publicExponent INTEGER } |

### 2.2 各類都有、規則相同的擴充欄位

（原文 §1.3.21.1，頁 191–197；其餘各節同）

擴充欄位在憑證中的順序不一定照表中順序。每個擴充欄位的 extnValue 都是 OCTET STRING，內容是該擴充欄位資料結構的 DER 編碼。

| 擴充欄位 | OID | critical | 規則 |
|---|---|---|---|
| authorityKeyIdentifier | id-ce-authorityKeyIdentifier（2.5.29.35） | FALSE | 標示 CA 簽發本憑證所用的是哪一把金鑰（CA 換金鑰或換 CA 憑證時，用來判斷用哪張 CA 憑證驗證）。Key Identifier 依 PKIX，取 Issuing CA 的 Public Key 的 SHA-1 Hash 值。只採用 keyIdentifier 欄位，不使用 authorityCertIssuer 與 authorityCertSerialNumber |
| subjectKeyIdentifier | id-ce-subjectKeyIdentifier（2.5.29.14） | FALSE | 標示 Subject 使用的金鑰是哪一把。KeyIdentifier 取 Subject 的 Public Key 的 SHA-1 Hash 值 |
| keyUsage | id-ce-keyUsage（2.5.29.15） | **TRUE** | 內容因憑證類別而異（見第 3 節）。KeyUsage 是 Named BIT STRING |
| certificatePolicies | id-ce-certificatePolicies（2.5.29.32） | FALSE（為了相容性） | 只能含 1 個 PolicyInformation；只使用 policyIdentifier，不使用 policyQualifiers。policyIdentifier 填 CA 簽發時所採保證等級（Assurance Level）對應的 GPKI Certificate Policy OID |
| subjectDirectoryAttributes | id-ce-subjectDirectoryAttributes（2.5.29.9） | FALSE | 記錄 Subject 特有屬性；不同憑證種類所用屬性不同（見第 3 節）。OCSP 伺服器憑證一節未列此欄位 |
| cRLDistributionPoints | id-ce-cRLDistributionPoints（2.5.29.31） | FALSE | 見下方 2.3 |
| authorityInfoAccess | id-pe-authorityInfoAccess（1.3.6.1.5.5.7.1.1，PKIX 定義的 Private Extension） | FALSE | 見下方 2.4 |

關於 critical 的 DER 編碼：FALSE 是 DEFAULT VALUE，DER 編碼中該欄位會被省略；TRUE 不是 DEFAULT VALUE，DER 編碼中不可省略。

原文小註：在 authorityKeyIdentifier 的 keyIdentifier 子欄位處，原文寫的是「取 Subject 的 Public Key 的 SHA-1 Hash 值」，與上一層寫的「取 Issuing CA 的 Public Key」不一致。此處照原文抄錄，未自行修正（原文 §1.3.21.1，頁 191）。

### 2.3 cRLDistributionPoints 的寫法

（原文 §1.3.21.1，頁 195–196；§1.3.21.2，頁 205–206；其餘各節同）

- 目前 GPKI 的 CRL Distribution Points 含 1 至 2 個 DistributionPoint。
- 含兩個時：第 1 個是 Partitioned CRL 的 URL，第 2 個是 Complete CRL 的 URL。只含 1 個時：該 URL 是 Complete CRL。
- DistributionPoint 只使用 distributionPoint 欄位，不使用 reasons 與 cRLIssuer。
- distributionPoint 採用 fullName（不用 nameRelativeToCRLIssuer）；fullName 只含 1 個 GeneralName，選用 uniformResourceIdentifier，填 CA 公佈 CRL 檔的 URL。
- 若該 CRL 是 Partitioned CRL，這裡的 URL 必須與該 CRL 的 issuingDistributionPoint 擴充欄位中所記載的 URL 完全相同。

### 2.4 authorityInfoAccess 的寫法

（原文 §1.3.21.1，頁 196–198；其餘各節同）

AuthorityInfoAccessSyntax 是 SEQUENCE SIZE (1..MAX) OF AccessDescription。至少含 1 個 caIssuers 的 AccessDescription，並視需要加上 ocsp 的 AccessDescription（OCSP 伺服器憑證例外，見第 3.4 節）。

| accessMethod | OID | accessLocation（uniformResourceIdentifier） |
|---|---|---|
| id-ad-caIssuers | 1.3.6.1.5.5.7.48.2 | 指向簽發本憑證之 CA 的相關憑證資訊。該資訊可以是單一 DER 編碼的憑證，或 BER/DER 編碼的 CMS（PKCS#7）certs-only 憑證串列；亦可為指向 LDAP 中 CA Entry 的 cACertificate 或 crossCertificatePair Attribute 的 URL |
| id-ad-ocsp | 1.3.6.1.5.5.7.48.1 | 指向 OCSP 伺服器，可提供本憑證的狀態資訊；填一個 OCSP 服務的 URL |

## 3. 各類憑證的差異

### 3.1 一覽表

| 項目 | TLS 類 | 專屬類 | 時戳伺服器 | OCSP 伺服器 | 一站式專屬授權 | 應用軟體客戶端專屬 |
|---|---|---|---|---|---|---|
| keyUsage（critical） | digitalSignature、keyEncipherment | 依單／雙金鑰對而定（見 3.3） | 只有 digitalSignature | 只有 digitalSignature | 只有 digitalSignature | 依單／雙金鑰對而定（同專屬類） |
| extKeyUsage（critical，TRUE） | serverAuth + clientAuth（2 個） | 原文未列 | timeStamping（1 個） | OCSPSigning（1 個） | 原文未列 | 原文未列 |
| subjectAltName | **Required**：dNSName 或 iPAddress，可含 1 個或多個 GeneralName | Optional：URL，只含 1 個 GeneralName | Optional：URL，只含 1 個 GeneralName | 原文未列 | 原文未列 | Optional：URL，只含 1 個 GeneralName |
| subjectDirectoryAttributes | subjectType = applicationProcess | subjectType = applicationProcess | subjectType = applicationProcess | 原文未列 | subjectType、cardHolderRank、uniformOrganizationID | subjectType = applicationProcess |
| authorityInfoAccess | 至少 1 個 caIssuers，可加 ocsp | 同左 | 同左 | **只有 1 個 caIssuers**，原文未提 ocsp | 同 TLS 類 | 同 TLS 類 |
| certificatePolicies | 只能 1 個 PolicyInformation | 同左 | 同左 | 同左 | 同左 | 同左 |

### 3.2 TLS 類伺服器應用軟體憑證（原文 §1.3.21.1，頁 188–198）

**Subject**（政府機關（構）或政府單位建置 TLS 伺服器）：

| RDN | 內容 |
|---|---|
| C | TW |
| L | 主體所在管轄區域（例如地方政府用縣市名稱，中央機關用「台灣」等方式表示） |
| L | 主體所在管轄區域，選擇性欄位（例如地方政府用鄉鎮區名稱） |
| O | 機關（構）的法定名稱 |
| OU | 附屬機關（構）或單位的法定名稱，選擇性欄位，可有多層 |
| CN | 伺服器的網域名稱（Domain Name）或網路位址（IP Address） |
| serialNumber | 伺服器應用軟體的識別代號（用以區分同一網域名稱或網路位址上不同的伺服器應用軟體） |

**keyUsage**（critical）：因 TLS 憑證的金鑰可作為數位簽章、金鑰加密用途，digitalSignature(0) 與 keyEncipherment(2) 兩個 bit 設為 1。

**extKeyUsage**（critical，TRUE，用以強制應用系統識別憑證的特殊用途；ExtKeyUsageSyntax 含 2 個 KeyPurposeId）：

| KeyPurposeId | OID |
|---|---|
| id-kp-serverAuth | 1.3.6.1.5.5.7.3.1 |
| id-kp-clientAuth | 1.3.6.1.5.5.7.3.2 |

**subjectAltName**（id-ce-subjectAltName，2.5.29.17，non-critical，Required）：記錄 Subject 的完全吻合網域名稱（Fully Qualified Domain Name）或網路位址（IP Address）。GeneralNames 可含 1 個或多個 GeneralName，選用 CHOICE 中的 dNSName 或 iPAddress。

**subjectDirectoryAttributes**：

| 屬性 | 欄位 | 值 |
|---|---|---|
| subjectType | type | id-chtpki-at-subjectType（2.16.886.1.100.2.1） |
| | values | id-chtpki-et-applicationProcess（2.16.886.1.100.3.3.1），表示 Subject 類別為伺服器應用軟體 |

### 3.3 專屬類伺服器應用軟體憑證（原文 §1.3.21.2，頁 198–207）

**Subject**：分兩種格式。

政府機關（構）或政府單位建置：

| RDN | 內容 |
|---|---|
| C | TW |
| L | 縣市名稱，選擇性欄位，只適用於地方政府 |
| L | 鄉鎮市區名稱，選擇性欄位，只適用於地方政府 |
| O | 機關（構）的法定名稱 |
| OU | 附屬機關（構）或單位的法定名稱，選擇性欄位，可有多層 |
| CN | 伺服器應用軟體的名稱（可能是伺服器應用軟體之中文名稱） |
| serialNumber | 伺服器應用軟體的識別代號（用以區分同一網域名稱或網路位址上不同的伺服器應用軟體） |

醫事機構建置：醫事機構的 X.500 Name（格式同醫事機構憑證的 Subject Name），再加上 CN（伺服器應用軟體的名稱，可能是中文名稱）與 serialNumber（識別代號，用途同上）。

**keyUsage**（critical）：可依伺服器應用軟體之需求採用單金鑰對（Single Key Pair）或雙金鑰對（Dual Key Pairs）。

| 情形 | 憑證用途 | 設為 1 的 bit |
|---|---|---|
| 單金鑰對 | 驗簽章用憑證 | digitalSignature(0) |
| 單金鑰對 | 加密用憑證 | keyEncipherment(2)、dataEncipherment(3) |
| 單金鑰對 | 驗簽章與加解密共用一對 | digitalSignature(0)、keyEncipherment(2)、dataEncipherment(3) |
| 雙金鑰對（原文：「建議」將金鑰對分為簽章及加解密兩對） | 簽章用憑證 | digitalSignature(0) |
| 雙金鑰對 | 加解密用憑證 | keyEncipherment(2)、dataEncipherment(3) |

**subjectAltName**：Optional；若伺服器應用軟體沒有 URL，可省略。使用時只記錄 Subject 的 URL 位址，GeneralNames 只含 1 個 GeneralName，選用 uniformResourceIdentifier，記載該伺服器應用軟體的 URL。

**subjectDirectoryAttributes**：subjectType 同 TLS 類（type = 2.16.886.1.100.2.1；values = id-chtpki-et-applicationProcess，2.16.886.1.100.3.3.1）。

### 3.4 時戳伺服器應用軟體憑證（原文 §1.3.21.3，頁 208–217）

**Subject**：格式與專屬類相同（政府機關版有兩個選擇性的 L 和多層 OU；醫事機構版以醫事機構 X.500 Name 開頭），差別在 CN 的說明：「伺服器應用軟體的名稱（可能是伺服器應用軟體之網域名稱、網路位址或其他文字名稱）」。serialNumber 同為伺服器應用軟體的識別代號。

**keyUsage**（critical）：金鑰限定為簽章用途，只含 digitalSignature(0)。

**extKeyUsage**（critical，TRUE）：依 RFC 3161，時戳伺服器的憑證必須含有此擴充欄位。ExtKeyUsageSyntax 只含 1 個 KeyPurposeId：id-kp-timeStamping（1.3.6.1.5.5.7.3.8，PKIX RFC 5280 及 RFC 3161 定義）。

**subjectAltName**：Optional（無 URL 時可省略），只含 1 個 uniformResourceIdentifier 型 GeneralName，記載該伺服器應用軟體的 URL。

**subjectDirectoryAttributes**：subjectType = applicationProcess（同上）。

### 3.5 OCSP 伺服器憑證（原文 §1.3.22，頁 217–224）

**Subject**：格式與專屬類相同（政府機關版 C、選擇性 L、O、選擇性 OU、CN、serialNumber；醫事機構版以醫事機構 X.500 Name 開頭）。CN 說明為「伺服器應用軟體的名稱（可能是伺服器應用軟體之中文名稱）」。

**keyUsage**（critical）：金鑰限定為簽章用途，只含 digitalSignature(0)。

**extKeyUsage**（critical，TRUE）：只含 1 個 KeyPurposeId：id-kp-OCSPSigning（1.3.6.1.5.5.7.3.9，PKIX RFC 5280 定義）。

**authorityInfoAccess**：此憑證的 AIA 說明為「記載簽發本憑證之 CA 憑證資訊存取位置」，只包含 1 個 caIssuers 的 AccessDescription（寫法同 2.4），原文沒有提供 ocsp 的 AccessDescription。

**其他**：本節原文沒有列出 subjectAltName 與 subjectDirectoryAttributes。其餘欄位同第 2 節共通規則。

### 3.6 一站式專屬授權憑證（原文 §1.3.23，頁 224–233）

**Subject**：依申請者種類有三種格式，CN 都是「公司、商業及有限合夥一站式線上申請作業網站授權使用者」：

| 申請者 | C | L | O | serialNumber | CN |
|---|---|---|---|---|---|
| 公司 | TW | 無 | 公司的正式登記名稱 | 憑證管理中心自動給定公司之唯一序號 | 上述固定字串 |
| 商業 | TW | 縣市名稱 | 商業的正式登記名稱 | 憑證管理中心自動給定商業之唯一序號 | 上述固定字串 |
| 有限合夥 | TW | 無 | 有限合夥的正式登記名稱 | 無（原文此格式未列 serialNumber） | 上述固定字串 |

**keyUsage**（critical）：金鑰限定為簽章用途，只含 digitalSignature(0)。

**subjectDirectoryAttributes**：

| 屬性 | type | values |
|---|---|---|
| subjectType | id-chtpki-at-subjectType（2.16.886.1.100.2.1） | id-chtpki-et-enterpriseUserForOnestopService（2.16.886.1.100.3.3.3），表示 Subject 類別為一站式線上申請作業網站授權使用者 |
| cardHolderRank | id-chtpki-at-cardHolderRank（2.16.886.1.100.2.2） | printable 字串 `secondary`，表示卡片持有人是附卡持有人。原文說明：一站式專屬授權憑證的 Subject 之卡片持有人限定為附卡持有人，所以 values 只能填 `secondary` |
| uniformOrganizationID | id-chtpki-at-uniformOrganizationID（2.16.886.1.100.2.101） | 該公司、商業或有限合夥的統一編號（原文：國內所使用的統一編號有 8 個位數） |

**其他**：本節原文沒有列出 extKeyUsage 與 subjectAltName。

### 3.7 應用軟體客戶端專屬憑證（原文 §1.3.24，頁 233–242）

**Subject**：兩種格式。

(a) 組織及團體建置的服務軟體之應用：

| RDN | 內容 |
|---|---|
| C | TW |
| L | 縣市名稱，選擇性欄位，只適用於地區性組織或團體 |
| L | 鄉鎮市名稱，選擇性欄位，只適用於地區性組織或團體 |
| O | 組織或團體的正式登記名稱 |
| serialNumber | 此組織或團體的 OID 識別碼 |
| CN | 某應用軟體的名稱 |

(b) 「公司與商業及有限合夥一站式線上申請作業網站」辦理新公司、新商業或新有限合夥設立登記之應用：

| RDN | 內容 |
|---|---|
| C | TW |
| L | 縣市名稱，選擇性欄位，只適用於辦理新商業設立登記之應用 |
| O | 名稱預查核准之公司、商業或有限合夥的名稱 |
| CN | 準公司、準商業及準有限合夥設立一站式線上申請專屬使用者 |
| serialNumber | 憑證管理中心自動給定準公司、準商業或準有限合夥之唯一序號 |

**keyUsage**（critical）：與專屬類（3.3）相同的單金鑰對／雙金鑰對規則，bit 的設定也相同。原文此處的說明文字仍寫「伺服器應用軟體」，照原文保留。

**subjectAltName**：Optional（無 URL 時可省略），只含 1 個 uniformResourceIdentifier 型 GeneralName，記載「該伺服器應用軟體」的 URL（原文用語如此）。

**subjectDirectoryAttributes**：subjectType 的 values 為 id-chtpki-et-applicationProcess（2.16.886.1.100.3.3.1），表示 Subject 類別為伺服器應用軟體。原文本節此處說明文字寫「專屬類伺服器應用軟體憑證會記錄下列屬性」，照原文保留。

**其他**：本節原文沒有列出 extKeyUsage。

### 3.8 本部分原文轉換的小疑點

- 1.3.21 的頁 188 開頭、1.3.22 的頁 217 開頭、1.3.23 的頁 224 開頭、1.3.24 的頁 233 開頭，都有上一節 AIA 表格尾端的殘句（OCSP URL、caIssuers 說明等）。這些屬於上一節，沒有另外整理。
- OCSP 伺服器憑證的 AIA 說明跨頁 223–224，已合併成 3.5 所述。

---

# 第二部分　憑證廢止清冊（CRL）格式

## 4. CRL 種類與設計原則

（原文 §2.1–§2.2，頁 243）

GPKI 的 CRL 共三類：

| 類別 | 英文 |
|---|---|
| 完整憑證廢止清冊 | Complete CRL |
| 異動憑證廢止清冊 | Delta CRL（原文 §2.1 此處寫成「動憑證廢止清冊」，§2.4.2 標題寫「異動憑證廢止清冊」） |
| 部分憑證廢止清冊 | Partitioned CRL |

設計原則：除遵循 X.509 標準[1]之外，GPKI CRL 欄位的設計並遵循：

- 符合 IETF PKIX Certificate and CRL Profile（RFC 5280）的 CRL 規格[2]
- 與 Asia PKI Consortium 的 CRL 規格[4]相容
- 與 FPKI 的 CRL 規格[5]相容
- 與歐盟的 CRL 規格[6]相容
- 與 Web Browser 相容

主管機關公告採用 PQC 演算法及其因應之 CRL 格式時，相關 CRL 欄位的設計與值的選用，應依本文件附錄 A 辦理；GPKI 已規劃支援相關 CRL 格式與演算法（原文 §2.2，頁 243；§2.4，頁 246）。

## 5. 欄位與擴充欄位的使用表

（原文 §2.3，頁 243–245）

符號說明：✓ 表示必要（Required）；原文另有「選擇性（Optional）」與「不使用」兩種標記符號，但在轉換後的文字中這兩種符號已遺失，因此下表只能保留 ✓ 與可確認的內容（原文轉換不清處已標出，請對照 PDF 頁 244–245）。

「Critical」欄：TRUE 表示若使用此擴充欄位則必須標示為 critical；FALSE（原文拼成 FLASE）表示若使用則必須標示為 non-critical；N/A 表示 GPKI 不在 CRL 中使用該擴充欄位，所以無所謂 critical 或 non-critical。

### 5.1 CRL 本體欄位

| 欄位 | Complete CRL | Delta CRL | Partitioned CRL |
|---|---|---|---|
| version | ✓ | ✓ | ✓ |
| signature | ✓ | ✓ | ✓ |
| issuer | ✓ | ✓ | ✓ |
| thisUpdate | ✓ | ✓ | ✓ |
| nextUpdate | ✓ | ✓ | ✓ |
| revokedCertificates | ✓ | ✓ | ✓ |
| crlExtensions | ✓ | ✓ | ✓ |

### 5.2 CRL Entry 擴充欄位（revokedCertificates 內每筆）

| CRL Entry 擴充欄位 | Complete | Delta | Partitioned | Critical |
|---|---|---|---|---|
| reasonCode | ✓ | ✓ | ✓ | FALSE |
| holdInstructionCode | 不使用（符號遺失） | 同左 | 同左 | N/A |
| invalidityDate | 不使用（符號遺失） | 同左 | 同左 | N/A |
| certificateIssuer | 不使用（符號遺失） | 同左 | 同左 | N/A |

說明：Critical 欄為 N/A，依原文定義即「GPKI 不使用」。另外原文 §2.4.1 內文明言「基於安全理由 GPKI 並不使用 invalidityDate」，以及「GPKI 只使用 reasonCode 這個 CRLEntryExtension」。

### 5.3 CRL 擴充欄位

| CRL 擴充欄位 | Complete | Delta | Partitioned | Critical |
|---|---|---|---|---|
| authorityKeyIdentifier | ✓ | ✓ | ✓ | FALSE |
| issuerAltName | 不使用 | 不使用 | 不使用 | N/A |
| cRLNumber | ✓ | ✓ | ✓ | FALSE |
| deltaCRLIndicator | 否 | ✓ | 否 | TRUE |
| issuingDistributionPoint | 否 | 否 | ✓ | TRUE |
| freshestCRL | 選擇性（見 §2.4.1 內文，僅在 CA 有提供 Delta CRL 時使用） | 內文未列（表中符號遺失） | 內文未列（表中符號遺失） | FALSE |

註：deltaCRLIndicator 與 issuingDistributionPoint 的 ✓ 位於哪一欄，表中符號的位置在轉換後有些偏移，這裡依各類 CRL 內文實際列出的擴充欄位為準（Delta CRL 內文有 deltaCRLIndicator；Partitioned CRL 內文有 issuingDistributionPoint）。其餘「否」「不使用」的格子，是依內文沒有列出而填的，原表符號已遺失，請對照 PDF 頁 245。

## 6. CRL 的外層結構（三類相同）

（原文 §2.4，頁 245–246）

GPKI 採用 X.509 CRL，是一種 SIGNED 資料：

| 欄位 | 內容 | 說明 |
|---|---|---|
| toBeSigned | To-Be-Signed CRL（尚未簽章的 CRL） | 格式遵循 X.509 標準，內容因 Complete／Delta／Partitioned 而異（見第 7–10 節） |
| algorithmIdentifier | CA 對此 CRL 簽章所用之簽章演算法 | 值必須與 toBeSigned CRL 內的 signature 欄相同 |
| algorithmIdentifier.algorithm | sha256WithRSAEncryption（1.2.840.113549.1.1.11） | |
| algorithmIdentifier.parameters | NULL | 不可省略；NULL 的 DER 編碼為 0x0500 |
| signature | CA 對 CRL 的簽章 | 是 CA 對 toBeSigned 欄位中的 To-Be-Signed CRL 所做的簽章 |

## 7. 三類 To-Be-Signed CRL 的差異對照

### 7.1 欄位逐項對照

（原文 §2.4.1 頁 246–249；§2.4.2 頁 254–257；§2.4.3 頁 261–264）

| 欄位 | Complete CRL | Delta CRL | Partitioned CRL |
|---|---|---|---|
| version | v2(1)（V2 的值是 1，不是 2） | 同左 | 同左 |
| signature | 值必須與外層 SIGNED 的 algorithmIdentifier 相同；algorithm = sha256WithRSAEncryption；parameters = NULL（0x0500，不可省略） | 同左 | 同左 |
| issuer | CA 的 DN；必須與 CA cRLSign Certificate 的 issuer 欄位 DN 相同（註：GPKI 中 keyCertSign Certificate 與 cRLSign Certificate 是同一張） | 同左 | 同左 |
| thisUpdate 的時間格式 | 2049/12/31 23:59:59 之前使用 UTCTime，格式 YYMMDDHHMMSSZ；SS 為 00 也不可省略，結尾 Z 不可省略 | 同左 | 同左 |
| thisUpdate 的保證範圍 | CA 保證 thisUpdate 之前發生的所有廢止（Revocation）與暫停使用（Suspension）事件都記錄在此 CRL（細節見 7.2） | CA 保證 Base CRL 的 thisUpdate 到此 Delta CRL 的 thisUpdate 之間發生的所有廢止、暫停使用與**恢復使用（Resumption）**事件都記錄在此 Delta CRL（細節見 7.3） | 與 Complete CRL 相同寫法（細節見 7.2） |
| nextUpdate | 見 7.4 | 見 7.4 | 見 7.4 |
| revokedCertificates | 見 7.5 | 見 7.5 | 見 7.5 |
| crlExtensions | AKI、cRLNumber、freshestCRL（選擇性） | AKI、cRLNumber、deltaCRLIndicator | AKI、cRLNumber、issuingDistributionPoint |

### 7.2 Complete CRL 與 Partitioned CRL 的 thisUpdate 保證

（原文 §2.4.1，頁 247–248；§2.4.3，頁 262–263）

原文用四點說明，兩類 CRL 的措辭完全相同（Partitioned CRL 的條列編號在原文延續為 5–8，轉換結果如此，內容與 Complete CRL 的 1–4 對應）：

1. 時間格式：依 PKIX，2049/12/31 23:59:59 之前使用 UTCTime，格式 YYMMDDHHMMSSZ，SS 為 00 也不可省略，結尾 Z（GMT）也不可省略。
2. CA 保證在 thisUpdate 之前發生的所有憑證廢止（Revocation）與暫停使用（Suspension）事件，都記錄在此 CRL 中。
3. 產生 CRL 時，若有憑證原本被暫停使用，但在 thisUpdate 之前被恢復使用（Resumption），則該憑證的暫停使用紀錄會被移除，不記錄在此 CRL 或後續的 CRL 中，除非此憑證又再次被廢止或暫停使用。
4. 產生 CRL 時，若有憑證原本被廢止或暫停使用，但在 thisUpdate 之前憑證過期（Expiration，即 thisUpdate 時間已超過憑證的 notAfter 時間），則該憑證的廢止或暫停使用紀錄會被移除，不記錄在此 CRL 中。

### 7.3 Delta CRL 的 thisUpdate 保證

（原文 §2.4.2，頁 254–255）

1. 時間格式同上（UTCTime，2049/12/31 23:59:59 之前，SS 與 Z 不可省略）。
2. CA 保證在 Base CRL 的 thisUpdate 到此 Delta CRL 的 thisUpdate 之間發生的所有憑證廢止、暫停使用與恢復使用事件，都記錄在此 Delta CRL 中。
3. CA 保證：若在此 Delta CRL 的 thisUpdate 之前有憑證原本被廢止或暫停使用，但在 Base CRL 的 thisUpdate 到此 Delta CRL 的 thisUpdate 之間發生過期（Expiration，即已過憑證的 notAfter 時間）事件，則此事件會記錄在此 Delta CRL 中（具體記法見 removeFromCRL，第 9 節）。

### 7.4 nextUpdate

（原文 §2.4.1，頁 248；§2.4.2，頁 255；§2.4.3，頁 263）

1. 預計下次 CRL 更新的 GMT 時間；依 PKIX，2049/12/31 23:59:59 之前使用 UTCTime，格式 YYMMDDHHMMSSZ，SS 為 00 也不可省略，結尾 Z 不可省略。
2. 如果沒有意外，此 nextUpdate 時間將變成下次產生之同類 CRL（Complete／Delta／Partitioned）的 thisUpdate 時間。

（Partitioned CRL 在原文的編號延續為 3、4，內容同上。）

### 7.5 revokedCertificates 與每筆 RevokedCertificate

（原文 §2.4.1，頁 248–249；§2.4.2，頁 255–257；§2.4.3，頁 263–264）

| 項目 | Complete CRL／Partitioned CRL | Delta CRL |
|---|---|---|
| 收錄範圍 | thisUpdate 之前發生的所有**有效（Effective）**的憑證廢止與暫停使用事件。「有效」指該憑證尚未過期，或暫停使用的憑證沒有被恢復使用 | 1. Base CRL 的 thisUpdate 到此 Delta CRL 的 thisUpdate 之間發生的所有廢止、暫停使用與恢復使用事件。<br>2. 此 Delta CRL 的 thisUpdate 之前原本被廢止或暫停使用，但在 Base CRL 的 thisUpdate 到此 Delta CRL 的 thisUpdate 之間過期（Expiration）的憑證，其事件也記錄在此 Delta CRL |
| 每筆內容 | 一連串 RevokedCertificate 紀錄 | 同左 |

每筆 RevokedCertificate 的欄位（三類相同）：

| 欄位 | 內容與規則 |
|---|---|
| userCertificate | 被廢止憑證的 CertificateSerialNumber。GPKI 的憑證序號是長度 16 Bytes 的正整數；依 DER 對正數的 2's complement 規則，前面可能補 0x00，使 16 Bytes 的正整數實際佔 17 Bytes |
| revocationDate | 憑證被廢止或暫停使用的 GMT 時間。(1) 依 PKIX，2049/12/31 23:59:59 之前使用 UTCTime，格式 YYMMDDHHMMSSZ，SS 與 Z 不可省略。(2) 此時間是 CA 收到廢止或暫停使用申告的時間，不要與 invalidityDate 這個 CRLEntryExtension 混淆（註：基於安全理由 GPKI 並不使用 invalidityDate）。(3) 此時間是憑證第一次進入 CRL 紀錄的時間；若有一張憑證原本被暫停使用，在沒恢復使用前就因其他理由（例如確定私密金鑰失竊）被改為廢止，則該憑證的 CRLReason 會改變，但 revocationDate 應沿用原來暫停使用時所記錄的 revocationDate 時間 |
| crlEntryExtensions | SEQUENCE OF CRLEntryExtension；GPKI 只使用 reasonCode（CRLEntryExtension 的資料型態格式與 Public-Key Certificate 的 Extension 資料型態格式完全相同） |

## 8. CRL Entry：reasonCode 擴充欄位

（原文 §2.4.1，頁 249–251；§2.4.2，頁 257–259；§2.4.3，頁 264–266）

| 項目 | 規則 |
|---|---|
| extnId | id-ce-reasonCode（2.5.29.21） |
| critical | 必定是 non-critical（FALSE）；FALSE 是 DEFAULT VALUE，DER 編碼中此欄位會被省略 |
| extnValue | OCTET STRING，內容是 CRLReason（ENUMERATED）的 DER 編碼 |

原文註：下列所指的「憑證」，如無特別聲明，包含 Public-Key Certificate 與 Attribute Certificate 兩種。

### 8.1 CRLReason 值表

| 值 | 名稱 | 何時使用 |
|---|---|---|
| 0 | unused | 遵照 PKIX 規定，GPKI 中不得使用 |
| 1 | keyCompromise | EE 的私密金鑰遺失，或懷疑被竊取或破解，而欲廢止憑證 |
| 2 | caCompromise | 懷疑或確定 CA 的 keyCertSign 或 cRLSign 私密金鑰遭竊或被破解時使用。**不得**用於廢止 EE Certificate，只能用於廢止 CA Certificate。註：若懷疑或確定 CA keyCertSign 私密金鑰遭竊或被破解，必須廢止已簽發的所有 EE 憑證、重新產製 CA 金鑰對並重新簽發所有 EE 憑證，則 EE 憑證廢止的 CRLReason 應使用 superseded |
| 3 | affiliationChanged | EE 與憑證內容相關的身分資料改變（例如改名、遷移戶籍、換工作）而必須廢止憑證 |
| 4 | superseded | EE 因某種需要而更新憑證，必須廢止原憑證。例如：更換新卡、CA Hand-Over 而重發所有憑證、CA 為了更新憑證格式而重發所有憑證、或因密碼破解方法的突破而必須改用更安全的金鑰種類或長度 |
| 5 | cessationOfOperation | EE 憑證沒有任何特殊理由、純粹不想再繼續使用（例如「剪卡」），或不得不作廢時 |
| 6 | certificateHold | EE 憑證暫停使用（Suspension）時（例如「掛失」） |
| 7 | （原文未列） | |
| 8 | removeFromCRL | **只能出現在 Delta CRL，不得使用於 Complete CRL。** 用法見 8.3 |
| 9 | privilegeWithdrawn（註：X.509 4th Edition） | 1. EE 的 privilege 被取消（例如遭撤銷登記或褫奪公權）時使用。2. 通常不是由 EE 主動發起，而通常是在 CA/RA 或 AA「逕行廢止」EE 憑證時才使用。3. 通常用於廢止 Attribute Certificate，但也可能用於廢止 Public-Key Certificate |
| 10 | aACompromise（註：X.509 4th Edition） | 懷疑 AA 簽發 Attribute Certificate 用的私密金鑰遭竊或被破解時使用。**不得**用於廢止 Public-Key Certificate（Delta CRL 一節寫「EE Public-Key Certificate」），只能用於廢止 AA 本身的 Public-Key Certificate 與 EE 的 Attribute Certificate |

### 8.2 各類 CRL 對 reasonCode 的限制

| CRL 類別 | 原文導言 | 備註 |
|---|---|---|
| Complete CRL（§2.4.1） | 「GPKI 中規定有些 CRLReason 不得使用於 Complete CRL 中」 | removeFromCRL(8) 明確不得使用；unused(0) 不得使用 |
| Delta CRL（§2.4.2） | 「GPKI 中規定有些 CRLReason 不得使用於 Delta CRL 中」 | 該節的值表中只有 unused(0) 不得使用；removeFromCRL(8) 在此類 CRL 使用 |
| Partitioned CRL（§2.4.3） | 導言與值表逐字沿用 Complete CRL 的寫法，仍寫「不得使用於 Complete CRL 中」 | 原文如此，照錄；removeFromCRL(8) 同樣註明只能出現在 Delta CRL |

### 8.3 removeFromCRL(8) 在 Delta CRL 中的用法

（原文 §2.4.2，頁 258–259）

1. 憑證原本在此 Delta CRL 的 Base CRL 中被記為暫停使用，但在 Base CRL 的 thisUpdate 到此 Delta CRL 的 thisUpdate 之間被恢復使用（Resumption）：在 Delta CRL 加一筆 CRLReason = removeFromCRL 的 RevokedCertificate 紀錄，其 revocationDate 表示該憑證被恢復使用的時間。
2. 憑證原本在 Base CRL 中被記為廢止或暫停使用，但在 Base CRL 的 thisUpdate 到此 Delta CRL 的 thisUpdate 之間過期（即在 Delta CRL 的 thisUpdate 之前已過憑證的 notAfter 時間）：CA 會主動在此 Delta CRL 加一筆 RevokedCertificate，CRLReason 為 removeFromCRL，revocationDate 為該憑證的 notAfter 時間。
3. 此 CRLReason 只能出現在 Delta CRL，不得用於 Complete CRL。

## 9. CRL 擴充欄位（crlExtensions）

CRLExtension 資料型態的格式與 Public-Key Certificate 的 Extension 資料型態格式完全相同；順序不一定照下表。

### 9.1 各擴充欄位規則

| 擴充欄位 | OID | critical | 出現在 | 規則 |
|---|---|---|---|---|
| authorityKeyIdentifier | id-ce-authorityKeyIdentifier（2.5.29.35） | FALSE | 三類 | 標示 CA 簽發本 CRL 所用的金鑰是哪一把（CA 換金鑰或換 CA 憑證時，用來判斷用哪張 CA 憑證驗證）。依 PKIX，CRL 只採用 keyIdentifier，值為 Issuing CA 的 Public Key 的 SHA-1 Hash；不使用 authorityCertIssuer 與 authorityCertSerialNumber |
| cRLNumber | id-ce-cRLNumber（2.5.29.20） | FALSE | 三類 | 記錄此 CRL 的序號。依 X.509，必須是 monotonically increasing sequence number；GPKI 規定 CRLNumber 值為長度小於或等於 7 bytes 的正整數（INTEGER (0..MAX)） |
| freshestCRL | id-ce-freshestCRL（2.5.29.46） | FALSE | Complete CRL，選擇性 | 只有在 CA 有提供 Delta CRL 時才需要在 Complete CRL 使用，用來提供憑證應用軟體取得 Delta CRL 的指引。extnValue 為 CRLDistributionPoints 的 DER 編碼，只含 1 個 DistributionPoint；只用 distributionPoint 欄位（不用 reasons 與 cRLIssuer）；distributionPoint 用 fullName，只含 1 個 GeneralName，選用 uniformResourceIdentifier，填 CA 公佈 Delta CRL 檔的 URL |
| deltaCRLIndicator | id-ce-deltaCRLIndicator（2.5.29.27） | **TRUE** | Delta CRL | extnValue 為 BaseCRLNumber 的 DER 編碼（INTEGER (0..MAX)），即 Base CRL 的 CRLNumber 值，用來指明此 Delta CRL 以哪一個 Complete CRL 為 Base CRL（BaseCRLNumber = CRLNumber of the Complete CRL used as the Base CRL for this Delta CRL）。TRUE 不是 DEFAULT VALUE，DER 中不可省略，且 TRUE 的 DER Value 必須編為 0xFF |
| issuingDistributionPoint | id-ce-issuingDistributionPoint（2.5.29.28） | **TRUE** | Partitioned CRL | 讓憑證應用軟體比對此 CRL 是否與要驗證憑證的 CRL 位址相符。目前 Partitioned CRL 的 Issuing Distribution Point 為一個 URL，即此 CRL 的發佈點位址。見 9.2 |

critical 的 DER 編碼規則同憑證：FALSE 是 DEFAULT VALUE，DER 中省略；TRUE 不可省略。

### 9.2 issuingDistributionPoint 細節

（原文 §2.4.3，頁 267–269）

- IssuingDistributionPoint 是 SEQUENCE，原有 distributionPoint、onlyContainsUserCerts、onlyContainsCACerts、onlySomeReasons、indirectCRL 五欄；GPKI 的 Partitioned CRL 只使用 distributionPoint，不使用其他四欄。
- distributionPoint 採用 fullName（不用 nameRelativeToCRLIssuer）；fullName 只含 1 個 GeneralName，選用 uniformResourceIdentifier，記載本 CRL 的發佈點 URL。
- 驗證用途：若使用此 Partitioned CRL 驗證憑證有效性，被驗憑證 cRLDistributionPoints 欄位所記載的各個 URL，必須至少有一個與此欄所記載的 URL 完全相同（原文此句跨頁 268–269，頁 269 開頭的殘句即此段結尾）。

### 9.3 Delta CRL 的 cRLNumber 說明

Delta CRL 的 cRLNumber 在原文少了一行「記錄此 CRL 的序號」的說明文字，但 OID（2.5.29.20）、critical（FALSE）、7 bytes 以內的正整數等規則與 Complete／Partitioned 相同（原文 §2.4.2，頁 260–261）。

## 10. 三類 CRL 一頁對照

| 項目 | Complete CRL | Delta CRL | Partitioned CRL |
|---|---|---|---|
| 內容範圍 | thisUpdate 以前所有有效的廢止與暫停 | Base CRL thisUpdate 到本 Delta thisUpdate 之間的廢止、暫停、恢復、過期事件 | thisUpdate 以前所有有效的廢止與暫停（範圍由發佈點切分，切分方式原文未說明） |
| 暫停後被恢復 | 從 CRL 移除 | 記一筆 removeFromCRL，revocationDate = 恢復時間 | 從 CRL 移除 |
| 已過期的憑證 | 從 CRL 移除 | 記一筆 removeFromCRL，revocationDate = 憑證 notAfter | 從 CRL 移除 |
| removeFromCRL(8) | 不得使用 | 使用 | 不得使用（原文如此寫） |
| 專屬擴充欄位 | freshestCRL（選擇性，有 Delta CRL 才用） | deltaCRLIndicator（TRUE） | issuingDistributionPoint（TRUE） |
| 憑證 cRLDistributionPoints 的位置 | 只有 1 個 DP 時為此 URL；有 2 個時為第 2 個 | 原文未提；Complete CRL 的 freshestCRL 提供 Delta CRL 的 URL | 有 2 個 DP 時為第 1 個 |

---

# 第三部分　參考文獻

（原文 §3，頁 269–270）

| 編號 | 文獻 |
|---|---|
| [1] | Recommendation ITU-T X.509 (2019) \| ISO/IEC 9594-8:2020, "Information technology – Open Systems Interconnection – The Directory: Public-key and attribute certificate frameworks" |
| [2] | Cooper, D., Santesson, S., Farrell, S., Boeyen, S., Housley, R. and Polk, W., "Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile", IETF RFC 5280, May 2008 |
| [3] | Santesson, S., Nystrom, M., Polk, T., "Internet X.509 Public Key Infrastructure: Qualified Certificates Profile", IETF RFC 3739, March 2004 |
| [4] | Japan PKI Forum, Korea PKI Forum, PKI Forum Singapore, Chinese Taipei PKI Forum, "Achieving PKI Interoperability 2003 – Results of the JKST-IWG Interoperability project", July 2003 |
| [5] | Federal Public Key Infrastructure Policy Authority (FPKIPA), "Federal Bridge Certification Authority (FBCA) X.509 Certificate and CRL Extensions Profile", October 2022 |
| [6] | ETSI EN 319 412-2, "Electronic Signatures and Trust Infrastructures (ESI); Certificate Profiles; Part 2: Certificate profile for certificates issued to natural persons", June 2025 |
| [7] | Dierks, T., Rescorla, E., "The Transport Layer Security (TLS) Protocol Version 1.2", IETF RFC 5246, August 2008 |
| [8] | Rescorla, E., "The Transport Layer Security (TLS) Protocol Version 1.3", IETF RFC 8446, August 2018 |
| [9] | Korver, B., "The Internet IP Security PKI Profile of IKEv1/ISAKMP, IKEv2, and PKIX", IETF RFC 4945, August 2007 |

---

## 附：OID 速查

| 名稱 | OID |
|---|---|
| sha256WithRSAEncryption | 1.2.840.113549.1.1.11 |
| rsaEncryption | 1.2.840.113549.1.1.1 |
| id-ce-subjectDirectoryAttributes | 2.5.29.9 |
| id-ce-subjectKeyIdentifier | 2.5.29.14 |
| id-ce-keyUsage | 2.5.29.15 |
| id-ce-subjectAltName | 2.5.29.17 |
| id-ce-cRLNumber | 2.5.29.20 |
| id-ce-reasonCode | 2.5.29.21 |
| id-ce-deltaCRLIndicator | 2.5.29.27 |
| id-ce-issuingDistributionPoint | 2.5.29.28 |
| id-ce-cRLDistributionPoints | 2.5.29.31 |
| id-ce-certificatePolicies | 2.5.29.32 |
| id-ce-authorityKeyIdentifier | 2.5.29.35 |
| id-ce-extKeyUsage | 2.5.29.37 |
| id-ce-freshestCRL | 2.5.29.46 |
| id-pe-authorityInfoAccess | 1.3.6.1.5.5.7.1.1 |
| id-kp-serverAuth | 1.3.6.1.5.5.7.3.1 |
| id-kp-clientAuth | 1.3.6.1.5.5.7.3.2 |
| id-kp-timeStamping | 1.3.6.1.5.5.7.3.8 |
| id-kp-OCSPSigning | 1.3.6.1.5.5.7.3.9 |
| id-ad-ocsp | 1.3.6.1.5.5.7.48.1 |
| id-ad-caIssuers | 1.3.6.1.5.5.7.48.2 |
| id-chtpki-at-subjectType | 2.16.886.1.100.2.1 |
| id-chtpki-at-cardHolderRank | 2.16.886.1.100.2.2 |
| id-chtpki-at-uniformOrganizationID | 2.16.886.1.100.2.101 |
| id-chtpki-et-applicationProcess | 2.16.886.1.100.3.3.1 |
| id-chtpki-et-enterpriseUserForOnestopService | 2.16.886.1.100.3.3.3 |
