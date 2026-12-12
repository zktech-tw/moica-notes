> 這是官方文件的改寫整理，不是原文，可能有誤；以官方 PDF 為準（見 [來源](../sources.md)）。

# 格式剖繪 2.4：自然人憑證、外來人口自然人憑證、醫事人員憑證的欄位表

## 涵蓋範圍

本檔整理「憑證及憑證撤銷清冊格式剖繪」第 2.4 版的三節 To-Be-Signed（TBS）憑證格式：

| 原文節 | 憑證種類 | 頁碼 | 本檔寫法 |
|---|---|---|---|
| 1.3.18 | 自然人憑證 | 161–169（結尾接 170） | 逐欄位完整表格（第 1–7 章） |
| 1.3.19 | 外來人口自然人憑證 | 170–178（結尾接 179） | 與 1.3.18 的差異（第 8 章） |
| 1.3.20 | 醫事人員憑證 | 179–187（結尾接 188） | 與 1.3.18 的差異（第 9 章） |

原文三節的欄位結構幾乎相同，故 19、20 只寫差異。原文的表格有三欄：欄位、內容、說明；本檔把同一欄位的內容與說明併在一起。原文中的 GPKI 指政府公開金鑰基礎建設，本檔保留原文用語。

## 重點

- 憑證為 X.509 v3（version 欄的值是 2），簽章演算法 sha256WithRSAEncryption，公開金鑰類別 rsaEncryption；兩者的 parameters 都必須填 NULL（DER 0x0500），不可省略。
- 主體（subject）只有三個屬性：`C=TW`、`CN=戶籍登記之中文姓名`、`serialNumber=個人序號`（用來區分同名的人）。
- 每個人使用雙金鑰對（Dual Key Pairs）：驗簽章用憑證的 keyUsage 含 `digitalSignature`；加密用憑證含 `keyEncipherment` 與 `dataEncipherment`。keyUsage 是唯一 critical 為 TRUE 的擴充欄位，其餘擴充欄位一律 non-critical。
- subjectDirectoryAttributes 放三個屬性：`subjectType`（國民為 `2.16.886.1.100.3.1.1`）、可選的 `cardHolderRank`（`secondary` 或 `mobile`；沒有此屬性即正卡）、`tailOfPersonalID`（身分證字號末 4 碼）。
- 外來人口憑證差在 subjectType OID、CN 來源、cardHolderRank 多了 `primary`、尾碼取居留證；醫事人員憑證沒有 cardHolderRank 與 tailOfPersonalID，改用 `medicalPersonID`（格式 `XX-YYYY`）。

---

## 1. 基本欄位（自然人憑證）

| 欄位 | 值 | 說明 |
|---|---|---|
| version | `v3(2)` | 使用 X.509 V3 憑證格式；注意 V3 的值是 2 而不是 3。 |
| serialNumber | 憑證序號（Certificate Serial Number） | 長度為 16 Bytes 的正整數。依 DER 對正數使用的 2's Complement 規則，有些序號前面會補 `0x00`，使 16 Bytes 的正整數實際佔用 17 Bytes。 |
| signature | CA 簽發所用之簽章演算法的 AlgorithmIdentifier | 此欄的值必須與外層 SIGNED 憑證的 algorithmIdentifier 欄的值相同。 |
| signature.algorithm | `sha256WithRSAEncryption`（1.2.840.113549.1.1.11） | GPKI 可使用的簽章演算法。 |
| signature.parameters | `NULL` | 此簽章演算法不需要 parameters，但必須填上 NULL，不可省略；NULL 的 DER 編碼為 `0x0500`。 |
| issuer | 憑證簽發者（CA）的 X.500 Name | CA 本身的 DN，將由 CA 主管機關訂定。 |
| validity | 憑證啟用時間與失效時間 | 憑證效期長度視憑證政策而定。 |
| validity.notBefore | 憑證啟用的格林威治時間（GMT），在此時間之前憑證無效 | 時間格式見下方。 |
| validity.notAfter | 憑證失效的格林威治時間（GMT），在此時間之後憑證無效 | 時間格式見下方。 |

（原文 §1.3.18，頁 161–162）

**文字編碼**：依 PKIX 規定，所有 ASN.1 DirectoryString 文字編碼一律使用 UTF-8（issuer、subject 皆適用）。

**notBefore / notAfter 的時間型態**（兩欄規則相同）：

| 時間範圍 | 資料型態 | 格式 |
|---|---|---|
| 2049/12/31 23:59:59（含）之前 | UTCTime | `YYMMDDHHMMSSZ` |
| 2050/01/01 00:00:00（含）之後 | GeneralizedTime | `YYYYMMDDHHMMSSZ` |

兩種格式中，即使秒數 SS 為 00 也不可省略；最後的 Z 表示 GMT 時間，也不可省略。

（原文 §1.3.18，頁 162）

## 2. 主體名稱（subject）的組成

| 屬性 | 內容 | 說明 |
|---|---|---|
| `C` | `TW` | 固定值。 |
| `CN` | 戶籍登記之中文姓名 | 以戶籍登記的中文姓名為準。 |
| `serialNumber` | 個人序號 | 流水號，用以區分同名的人。 |

注意：此處 subject 的 `serialNumber` 是主體名稱中的個人序號，與第 1 章的憑證序號（Certificate Serial Number，16 Bytes）是不同的東西。

（原文 §1.3.18，頁 162）

## 3. 公開金鑰（subjectPublicKeyInfo）

| 欄位 | 值 | 說明 |
|---|---|---|
| algorithm | AlgorithmIdentifier | 代表 subjectPublicKey 的類別。 |
| algorithm.algorithm | `rsaEncryption`（1.2.840.113549.1.1.1） | GPKI 目前可使用 rsaEncryption 的 Public Key。 |
| algorithm.parameters | `NULL` | rsaEncryption 演算法雖然不需要 parameters，但必須填上 NULL，不可省略；DER 編碼為 `0x0500`。 |
| subjectPublicKey | BIT STRING，內含 Subject Public Key 的 DER 編碼值 | GPKI 目前可採用 RSA Public Key；BIT STRING 的值內含 `RSAPublicKey ::= SEQUENCE { modulus INTEGER, publicExponent INTEGER }` 的 DER 編碼。 |

（原文 §1.3.18，頁 162–163）

## 4. 擴充欄位總表（自然人憑證）

`extensions` 是一串擴充欄位（SEQUENCE OF Extensions）。實際在憑證中的順序可能不是照下表的順序。

| 擴充欄位 | extnId（OID） | critical | 必要性（依原文） | extnValue 內容 |
|---|---|---|---|---|
| authorityKeyIdentifier | id-ce-authorityKeyIdentifier（2.5.29.35） | FALSE（DER 中省略） | 原文未註明可省略 | AuthorityKeyIdentifier 的 DER 編碼，只用 keyIdentifier |
| subjectKeyIdentifier | id-ce-subjectKeyIdentifier（2.5.29.14） | FALSE（DER 中省略） | 原文未註明可省略 | KeyIdentifier 的 DER 編碼 |
| keyUsage | id-ce-keyUsage（2.5.29.15） | **TRUE**（DER 中不可省略） | 原文未註明可省略 | KeyUsage（Named BIT STRING）的 DER 編碼 |
| certificatePolicies | id-ce-certificatePolicies（2.5.29.32） | FALSE（DER 中省略） | 原文未註明可省略 | CertificatePolicies 的 DER 編碼，僅 1 個 PolicyInformation |
| subjectAltName | id-ce-subjectAltName（2.5.29.17） | FALSE（DER 中省略） | Optional | SubjectAltName 的 DER 編碼，僅 1 個 rfc822Name |
| subjectDirectoryAttributes | id-ce-subjectDirectoryAttributes（2.5.29.9） | FALSE（DER 中省略） | 原文未註明可省略 | SubjectDirectoryAttributes 的 DER 編碼 |
| cRLDistributionPoints | id-ce-cRLDistributionPoints（2.5.29.31） | FALSE（DER 中省略） | 原文未註明可省略 | CRLDistributionPoints 的 DER 編碼，1 至 2 個 DistributionPoint |
| authorityInfoAccess | id-pe-authorityInfoAccess（1.3.6.1.5.5.7.1.1） | FALSE（DER 中省略） | 原文未註明可省略 | AuthorityInfoAccessSyntax 的 DER 編碼 |

所有擴充欄位的 extnValue 資料型態都是 OCTET STRING，內容為各擴充欄位資料結構的 DER 編碼。

**critical 的 DER 規則**：FALSE 是 DEFAULT VALUE，所以 critical 為 FALSE 時 DER 編碼會省略此欄位；TRUE 不是 DEFAULT VALUE，所以 keyUsage 的 critical 欄位不可被省略。

**critical 的理由**：原文只對 certificatePolicies 說明「為了相容性起見」設為 non-critical；authorityInfoAccess 的原文措辭是「應為 non-critical extension」，其餘各欄是「必定是 / 被設定為 non-critical」。

（原文 §1.3.18，頁 163–169）

## 5. 各擴充欄位的內容

### 5.1 authorityKeyIdentifier

- 目的：標示 CA 用來簽發本憑證的金鑰是哪一把，以便在 CA 更換金鑰及其本身憑證時，判斷應該使用 CA 的哪一張 CA 憑證來檢驗此憑證。
- Key Identifier 的產生方式依 PKIX 標準：取 Issuing CA 的 Public Key 的 SHA-1 Hash 值。
- AuthorityKeyIdentifier 結構有三個 Optional 欄位（keyIdentifier、authorityCertIssuer、authorityCertSerialNumber）。GPKI 憑證依據 PKIX，**只採用 keyIdentifier**，不使用 authorityCertIssuer 與 authorityCertSerialNumber。
- keyIdentifier 的資料型態是 KeyIdentifier（本身為 OCTET STRING）。

（原文 §1.3.18，頁 163）

關於原文此處的一個措辭：keyIdentifier 一列的說明寫「取 Subject 的 Public Key 的 SHA-1 Hash 值做為 KeyIdentifier」，而上一列（擴充欄位本身）寫「取 Issuing CA 的 Public Key 的 SHA-1 Hash 值」。兩處原文不一致，此處照原文並列，不另行判斷（原文 §1.3.18，頁 163）。

### 5.2 subjectKeyIdentifier

- 目的：標示 Subject 所使用的金鑰是哪一把。
- Key Identifier 的產生方式依 PKIX 標準：取 Subject 的 Public Key 的 SHA-1 Hash 值，做為 KeyIdentifier 的 OCTET STRING 值。

（原文 §1.3.18，頁 164）

### 5.3 keyUsage（簽章用與加密用的差異）

每個 Subject 建議使用的私密金鑰為雙金鑰對（Dual Key Pairs）系統，分為簽章及加解密兩對，因此有兩種憑證：

| 憑證用途 | 設為 1 的 bit | 說明 |
|---|---|---|
| 驗簽章用憑證 | `digitalSignature (0)` | Key Usage 將包含 digitalSignature。 |
| 加密用憑證 | `keyEncipherment (2)` 與 `dataEncipherment (3)` | 兩個 bit 都設為 1。 |

- KeyUsage 本身是 Named BIT STRING。
- critical 必定是 TRUE，DER 編碼中此欄位不可被省略。

除 keyUsage 以外，原文沒有寫簽章用憑證與加密用憑證在其他欄位上的差異。

（原文 §1.3.18，頁 164–165）

### 5.4 certificatePolicies

- 內容：填入 CA 簽發此憑證時所依據的 GPKI Certificate Policy 的 OID。
- EE Certificate（終端實體憑證）只能含有 **1 個** PolicyInformation。
- PolicyInformation 只使用 `policyIdentifier`，**不使用** `policyQualifiers`。
- policyIdentifier（CertPolicyId，OBJECT IDENTIFIER）：依 CA 簽發此憑證時所採用的保證等級（Assurance Level），填上代表該保證等級的 GPKI Certificate Policy OID。原文此處未列出具體 OID 值。

（原文 §1.3.18，頁 165）

### 5.5 subjectAltName

- 此欄位為 Optional。若憑證的 Subject 沒有 Email Address，或是不希望將 Email Address 公佈在憑證中，則本擴充欄位可省略。
- 在自然人憑證中，此欄位只用於記載 Subject 的 Email Address。
- GeneralNames 只會包含 **1 個** GeneralName，選用 CHOICE 中的 `rfc822Name`，記載 Subject 的 Email Address。

（原文 §1.3.18，頁 165–166）

### 5.6 subjectDirectoryAttributes

用來記錄 Subject 特有的屬性資料；不同憑證種類所使用的屬性欄位會有所不同。資料型態為 `SEQUENCE SIZE (1..MAX) OF Attribute`。自然人憑證會記錄下列三個屬性。

| 屬性 | type（OID） | values | 必要性 | 說明 |
|---|---|---|---|---|
| subjectType | id-chtpki-at-subjectType（2.16.886.1.100.2.1） | OID id-chtpki-et-citizen（2.16.886.1.100.3.1.1） | 原文列為此憑證記錄的屬性（未標 Optional） | 區分此憑證 Subject 的類別；此 OID 表示類別為國民。 |
| cardHolderRank | id-chtpki-at-cardHolderRank（2.16.886.1.100.2.2） | printable 字串 `secondary` 或 `mobile` | **Optional** | 持卡人的載具等級。見下方。 |
| tailOfPersonalID | id-chtpki-at-tailOfPersonalID（2.16.886.1.100.2.51） | Subject 的中華民國國民身分證字號末 4 碼 | 原文列為此憑證記錄的屬性（未標 Optional） | 見下方。 |

**cardHolderRank 的規則**：

| 憑證含 cardHolderRank？ | 意義 |
|---|---|
| 不含 | 視為正卡憑證。 |
| 含，值為 `secondary` | 卡片持有人是附卡持有人。 |
| 含，值為 `mobile` | 卡片持有人是行動載具持有人。 |

若憑證含此屬性，則此憑證 Subject 之卡片持有人**只可**為附卡或行動載具持有人（也就是自然人憑證的 cardHolderRank 沒有 `primary` 這個值）。

**tailOfPersonalID 的規則**：

- 記載此憑證 Subject 的身分識別證號尾碼。自然人的身分識別證為中華民國國民身分證，取其末 4 碼。
- 原文註：由於國民身分證字號為個人隱私資料，故不於憑證中公佈其全部的號碼，只取末幾碼。
- 範例：身分證字號為 `A123456789`，此欄填入 `6789`。

（原文 §1.3.18，頁 166–167）

### 5.7 cRLDistributionPoints

- 目的：提供憑證應用軟體取得相關 CRL 的指引。原文說明為「記載簽發此交互憑證之 CA 公佈此憑證相關之 CRL 的網址」，原文用語如此。
- 目前 GPKI 所使用之 CRL Distribution Points 可包含 1 至 2 個 URL。

| DistributionPoint 數量 | 順序與意義 |
|---|---|
| 2 個 | 第 1 個為 Partitioned CRL 的 URL，第 2 個為 Complete CRL 的 URL。 |
| 1 個 | 為 Complete CRL 的 URL。 |

- DistributionPoint 結構有 distributionPoint、reasons、cRLIssuer 三欄；GPKI 只使用 `distributionPoint`，**不使用** reasons 與 cRLIssuer。
- distributionPoint（DistributionPointName，是 CHOICE，可選 fullName 或 nameRelativeToCRLIssuer）：GPKI 採用 `fullName`。
- fullName（GeneralNames）只會包含 **1 個** GeneralName，選用 `uniformResourceIdentifier`，記載 CA 公佈 CRL 檔的 URL。
- 若該 CRL 為 Partitioned CRL，則此欄位記載的 URL 必須與該 CRL 的 `issuingDistributionPoint` 擴充欄位中所記載的 URL **完全相同**。

（原文 §1.3.18，頁 167–168）

### 5.8 authorityInfoAccess

- 用途：記載簽發本憑證之 CA 憑證資訊的存取位置，並可視需要提供 OCSP 的存取資訊。authorityInfoAccess 是 PKIX 所定義的 Private Extension。
- AuthorityInfoAccessSyntax 是 `SEQUENCE SIZE (1..MAX) OF AccessDescription`。此擴充欄位**至少包含 1 個** caIssuers 這種 AccessDescription，並**可視需要**加上 ocsp 的 AccessDescription。
- AccessDescription 含 accessMethod 與 accessLocation 兩欄，提供憑證應用軟體取得與本憑證驗證相關的指引資訊。
- accessLocation 的資料型態是 GeneralName（CHOICE），GPKI 選用 `uniformResourceIdentifier`。

| accessMethod | OID | accessLocation 指向 | 必要性 |
|---|---|---|---|
| id-ad-caIssuers（PKIX RFC 5280 所定義） | 1.3.6.1.5.5.7.48.2 | 與簽發本憑證之 CA 相關的憑證資訊。該資訊得以單一 DER 編碼之憑證，或 BER/DER 編碼之 CMS (PKCS#7) 憑證串列（certs-only）提供；亦可為指向 LDAP 中 CA Entry 之 cACertificate 或 crossCertificatePair Attribute 的 URL。 | 至少 1 個 |
| id-ad-ocsp（PKIX RFC 5280 所定義） | 1.3.6.1.5.5.7.48.1 | OCSP 伺服器的 URL，可提供本憑證的狀態資訊。 | 可視需要加上 |

（原文 §1.3.18，頁 168–169；id-ad-ocsp 的 OID 與 accessLocation 續於頁 170 開頭）

---

## 6. 速查：自然人憑證各欄位的固定規則

| 項目 | 規則 |
|---|---|
| 憑證版本 | X.509 v3，值為 2 |
| 憑證序號 | 16 Bytes 正整數，DER 編碼可能佔 17 Bytes（前補 `0x00`） |
| 簽章演算法 | sha256WithRSAEncryption，parameters = NULL（0x0500） |
| 公開金鑰 | rsaEncryption，parameters = NULL（0x0500），RSAPublicKey |
| 字串編碼 | DirectoryString 一律 UTF-8 |
| 時間 | 2049/12/31 23:59:59（含）前用 UTCTime，2050/01/01 00:00:00（含）後用 GeneralizedTime；SS 與 Z 不可省略 |
| critical = TRUE 的擴充欄位 | 只有 keyUsage |
| 簽章用憑證 keyUsage | digitalSignature (0) |
| 加密用憑證 keyUsage | keyEncipherment (2)、dataEncipherment (3) |
| EE 憑證的 PolicyInformation 數量 | 1 個，只用 policyIdentifier |
| subjectAltName | Optional，只放 1 個 rfc822Name |
| CRL distribution points | 1 至 2 個；2 個時第 1 個 Partitioned、第 2 個 Complete |
| AIA | 至少 1 個 caIssuers，ocsp 視需要 |

---

## 7. 原文轉換品質備註

- 原文表格為 PDF 轉出的純文字，欄位對齊混亂，上述內容已逐欄對照；沒有發現無法判讀的欄位。
- 頁 161 開頭的 OCSP accessLocation 文字屬於前一節（1.3.17）的尾端，本檔不採用。
- 1.3.18 的 AIA 區段在頁 169 結束於 id-ad-ocsp 的 accessMethod，其 OID 與 accessLocation 見頁 170 開頭（該段文字收在 1.3.19 的來源檔開頭），內容在本檔第 5.8 節已併入。

---

## 8. 外來人口自然人憑證（1.3.19）與 1.3.18 的差異

涵蓋原文 §1.3.19，頁 170–178。除下表列出的項目外，version、serialNumber、signature、issuer、validity、subjectPublicKeyInfo，以及 authorityKeyIdentifier、subjectKeyIdentifier、keyUsage、certificatePolicies、subjectAltName、cRLDistributionPoints、authorityInfoAccess 各擴充欄位的內容、OID、critical 值與說明，原文與 1.3.18 相同（subjectAltName 的說明僅把「自然人憑證」改為「外來人口自然人憑證」）。

| 項目 | 1.3.18 自然人憑證 | 1.3.19 外來人口自然人憑證 | 原文位置 |
|---|---|---|---|
| subject 型態 | 自然人的 X.500 Name | 外來人口自然人的 X.500 Name | 頁 171 |
| subject `C` | `TW` | `TW`（相同） | 頁 171 |
| subject `CN` | 戶籍登記之中文姓名 | 內政部移民署登記之中文/英文姓名 | 頁 171 |
| subject `serialNumber` | 個人序號（流水號，區分同名） | 個人序號（流水號，區分同名）（相同） | 頁 171 |
| subjectType 值（type 仍為 2.16.886.1.100.2.1） | id-chtpki-et-citizen（2.16.886.1.100.3.1.1），類別為國民 | id-chtpki-et-**alienResident**（2.16.886.1.100.3.1.9），類別為外來人口自然人 | 頁 176 |
| cardHolderRank 的可能值 | `secondary`、`mobile` | `primary`、`secondary`、`mobile` | 頁 176 |
| cardHolderRank 的語意 | 不含 = 正卡；含 = 只可為附卡或行動載具持有人 | 不含 = 正卡；含 = 為正卡、附卡或行動載具持有人。`primary` 是正卡持有人，`secondary` 是附卡持有人，`mobile` 是行動載具持有人 | 頁 176 |
| tailOfPersonalID 取自 | 國民身分證字號末 4 碼 | 居留證號末 4 碼（外來人口自然人的身分識別證為居留證） | 頁 176 |
| tailOfPersonalID 範例 | `A123456789` → `6789` | `AA12345678` → `5678` | 頁 176 |
| tailOfPersonalID 的隱私註記 | 國民身分證字號為個人隱私資料，只取末幾碼 | 居留證號為個人隱私資料，只取末幾碼 | 頁 176 |
| tailOfPersonalID 的 OID | 2.16.886.1.100.2.51 | 2.16.886.1.100.2.51（相同） | 頁 176 |
| cardHolderRank 的 type OID | 2.16.886.1.100.2.2 | 2.16.886.1.100.2.2（相同） | 頁 176 |

另外：原文 §1.3.19 與 1.3.18 一樣，cardHolderRank 是 Optional 屬性，subjectDirectoryAttributes 的三個屬性同為 subjectType、cardHolderRank、tailOfPersonalID。

（原文 §1.3.19，頁 170–178；AIA 的 id-ad-ocsp 段落見頁 170 開頭，與 1.3.18 相同）

---

## 9. 醫事人員憑證（1.3.20）與 1.3.18 的差異

涵蓋原文 §1.3.20，頁 179–187。除下表列出的項目外，version、serialNumber、signature、issuer、validity、subjectPublicKeyInfo，以及 authorityKeyIdentifier、subjectKeyIdentifier、keyUsage、certificatePolicies、subjectAltName、cRLDistributionPoints、authorityInfoAccess 各擴充欄位的內容、OID、critical 值與說明，原文與 1.3.18 相同（subjectAltName 的說明僅把「自然人憑證」改為「醫事人員憑證」）。

| 項目 | 1.3.18 自然人憑證 | 1.3.20 醫事人員憑證 | 原文位置 |
|---|---|---|---|
| subject 型態 | 自然人的 X.500 Name | 醫事人員的 X.500 Name | 頁 180 |
| subject `C` | `TW` | `TW`（相同） | 頁 180 |
| subject `CN` | 戶籍登記之中文姓名 | 醫事人員之中文姓名（以衛生福利部醫事管理系統所登記的姓名為準） | 頁 180 |
| subject `serialNumber` | 個人序號（流水號，區分同名） | 個人序號（流水號，區分同名）（相同） | 頁 180 |
| subjectType 值（type 仍為 2.16.886.1.100.2.1） | id-chtpki-et-citizen（2.16.886.1.100.3.1.1），國民 | id-chtpki-et-**medicalPerson**（2.16.886.1.100.3.1.7），醫事人員 | 頁 185 |
| cardHolderRank | Optional 屬性，值 `secondary` / `mobile` | 原文此節的 subjectDirectoryAttributes 沒有列出此屬性 | 頁 184–185 |
| tailOfPersonalID | 有（末 4 碼） | 原文此節沒有列出此屬性 | 頁 184–185 |
| 醫事人員身分識別代號 `medicalPersonID` | 無此屬性 | **新增屬性**，見下表 | 頁 185 |

**medicalPersonID 屬性**（原文頁 185）：

| 項目 | 內容 |
|---|---|
| 用途 | 記載此憑證 Subject 的國民身分證字號頭碼與尾碼 |
| type | id-chtpki-at-medicalPersonID（2.16.886.1.100.2.57） |
| values 型態 | ASN.1 `UTF8String` |
| values 格式 | `XX-YYYY`：XX 為國民身分證字號的頭 2 碼，YYYY 為國民身分證字號的末 4 碼 |
| 範例 | 身分證字號 `A123456789` → `A1-6789` |
| 隱私註記 | 國民身分證字號為個人隱私資料，故不於憑證中公佈其全部的號碼 |

也就是說，醫事人員憑證的 subjectDirectoryAttributes 記錄兩個屬性：subjectType 與 medicalPersonID。

（原文 §1.3.20，頁 179–187；AIA 的 id-ad-ocsp accessLocation 說明在頁 187 末尾被截斷，後續在頁 188，不在本檔的來源範圍內，故此處不補寫）

---

## 10. 三種憑證並排比較

| 項目 | 自然人憑證（1.3.18） | 外來人口自然人憑證（1.3.19） | 醫事人員憑證（1.3.20） |
|---|---|---|---|
| CN 來源 | 戶籍登記之中文姓名 | 內政部移民署登記之中文/英文姓名 | 醫事人員之中文姓名（衛生福利部醫事管理系統登記為準） |
| subjectType 值 | 2.16.886.1.100.3.1.1（citizen） | 2.16.886.1.100.3.1.9（alienResident） | 2.16.886.1.100.3.1.7（medicalPerson） |
| cardHolderRank | Optional；`secondary`、`mobile` | Optional；`primary`、`secondary`、`mobile` | 無 |
| tailOfPersonalID | 國民身分證末 4 碼 | 居留證號末 4 碼 | 無 |
| medicalPersonID | 無 | 無 | 有（`XX-YYYY`，2.16.886.1.100.2.57） |
| 其他欄位與擴充欄位 | （基準） | 與 1.3.18 相同 | 與 1.3.18 相同 |
