> 這是官方文件的改寫整理，不是原文，可能有誤；以官方 PDF 為準（見 [來源](../sources.md)）。

# 格式剖繪 2.4：CA 憑證的三種 To-Be-Signed 格式（自簽、自發、交互）

## 涵蓋範圍

本檔整理 GPKI 憑證格式剖繪第 2.4 版中三種 CA 憑證的 To-Be-Signed（TBS，即 Signed 憑證部分）欄位表：

- §1.3.1 自簽憑證（Self-Signed，頁 13–17）
- §1.3.2 自發憑證（Self-Issued，頁 18–26，表尾延續到頁 27）
- §1.3.3 交互憑證（Cross Certificate，頁 27–36）

三者欄位大量重疊，所以本檔先寫共同結構，再列各自差異。原文每頁欄位表被轉成純文字，這裡依版面還原成表格；原文用「.」縮排表示子欄位（例如 `.algorithm` 屬於上一層的 `Signature`），表中保留這個寫法。

原文說明：Signed 憑證部分會因各類別的主體名稱（Subject Name）與所需填入的屬性資料不同而有不同的內容。為因應後量子密碼（PQC）技術的發展，GPKI 已規劃支援相關憑證格式與演算法，相關說明請參閱附錄 A。（原文 §1.3.1，頁 13）

## 重點

- 三種格式都是 X.509 v3（Version 值為 2）、簽章演算法 sha256WithRSAEncryption、公鑰 rsaEncryption；`parameters` 一律必須填 NULL（DER 0x0500），不可省略。
- 序號是 16 Bytes 正整數；DER 的 2's complement 規則下，前面可能補 0x00，實際佔 17 Bytes。
- 自簽憑證只有四個擴充欄位：subjectKeyIdentifier、keyUsage、basicConstraints、hashedRootKey（hashedRootKey 自 101 年 9 月以後簽發的自簽憑證不再包含）。basicConstraints 只用 `cA`，不用 `pathLenConstraint`。
- 自發與交互憑證的欄位表內容幾乎逐字相同：除自簽的四個擴充外，還有 authorityKeyIdentifier、certificatePolicies、policyMappings、policyConstraints、cRLDistributionPoints、inhibitAnyPolicy、authorityInfoAccess；兩者只在名稱用語（Self-Issued / Cross）上不同，basicConstraints 的 `pathLenConstraint` 為選用。
- critical 旗標是固定的：keyUsage、basicConstraints 必為 TRUE（DER 不可省略）；其餘擴充必為 FALSE（DER 省略）；policyConstraints 與 inhibitAnyPolicy 為 TRUE。
- 對自發／交互憑證，certificatePolicies 標示的是 Subject CA 被允許採用的政策，不是 Issuing CA 簽發時所遵循的政策。

## 一、三種格式的擴充欄位對照

下表只列各格式「有沒有這個擴充欄位」，以及 critical 的固定值（值皆來自各欄位表）。

| 擴充欄位 | OID | critical | 自簽 | 自發 | 交互 | 必選性 |
|---|---|---|---|---|---|---|
| subjectKeyIdentifier | id-ce-subjectKeyIdentifier (2.5.29.14) | FALSE | 有 | 有 | 有 | 原文未標 Optional |
| keyUsage | id-ce-keyUsage (2.5.29.15) | TRUE | 有 | 有 | 有 | 原文未標 Optional |
| basicConstraints | id-ce-basicConstraints (2.5.29.19) | TRUE | 有（僅 cA） | 有（cA，pathLenConstraint 選用） | 有（同自發） | 原文未標 Optional |
| hashedRootKey | id-set-hashedRootKey (2.23.42.7 0) | FALSE | 有（選擇性；101 年 9 月以後簽發者不再包含） | 無 | 無 | 選擇性 |
| authorityKeyIdentifier | id-ce-authorityKeyIdentifier (2.5.29.35) | FALSE | 無 | 有 | 有 | 原文未標 Optional |
| certificatePolicies | id-ce-certificatePolicies (2.5.29.32) | FALSE | 無 | 有 | 有 | 原文未標 Optional |
| policyMappings | id-ce-policyMappings (2.5.29.33) | FALSE | 無 | 有 | 有 | (Optional) |
| policyConstraints | id-ce-policyConstraints (2.5.29.36) | TRUE | 無 | 有 | 有 | (Optional) |
| cRLDistributionPoints | id-ce-cRLDistributionPoints (2.5.29.31) | FALSE | 無 | 有 | 有 | 原文未標 Optional |
| inhibitAnyPolicy | id-ce-inhibitAnyPolicy (2.5.29.54) | TRUE | 無 | 有 | 有 | (Optional) |
| authorityInfoAccess | id-pe-authorityInfoAccess (1.3.6.1.5.5.7.1.1) | FALSE | 無 | 有 | 有 | 原文未標 Optional |

說明：

- 「無」表示該格式的欄位表沒有列出此欄位。
- 原文說明擴充欄位「實際在憑證中的順序可能不是照表列順序」。
- hashedRootKey 的 OID 在原文轉成「(2.23.42.7 0)」，中間的空白是否為點，轉換不清（請對照 PDF 頁 16）。
- 各欄位 critical 旗標的原文說法：FALSE 是 DEFAULT VALUE，所以 DER 編碼中此欄位會被省略；TRUE 不是 DEFAULT VALUE，所以 DER 編碼中此欄位不可被省略。

（原文 §1.3.1 頁 15–17；§1.3.2 頁 19–26；§1.3.3 頁 29–36）

## 二、共同的基本欄位（三種格式）

### Version、serialNumber、Signature

| 欄位 | 內容 | 說明 |
|---|---|---|
| Version | v3(2) | GPKI 憑證格式使用 X.509 V3 憑證格式（注意 V3 的值是 2 而不是 3） |
| SerialNumber（自簽表寫 SerialNumber，自發／交互表寫 serialNumber） | 憑證序號（Certificate Serial Number） | GPKI 中所使用之憑證序號是一個長度為 16 Bytes 的正整數；根據 DER 編碼對正數所使用的 2's Complement 規則，有些序號可能會在前面補上 0x00，而使 16 Bytes 的正整數實際上佔用 17 Bytes 的空間 |
| Signature | 簽章所用之簽章演算法之 AlgorithmIdentifier（各格式「內容」欄的主詞不同，見第三節） | 此欄的值必須與外層 SIGNED 憑證之 algorithmIdentifier 欄的值相同 |
| .algorithm | 簽章演算法的 OID：sha256WithRSAEncryption (1.2.840.113549.1.1.11) | 簽章演算法之 OID，GPKI 可使用簽章演算法 sha256WithRSAEncryption |
| .parameters | NULL | GPKI 使用的簽章演算法不需要 parameters，但其 parameters 必須填上 NULL，不可省略，NULL 之 DER 編碼為 0x0500 |

### Validity

| 欄位 | 內容 | 說明 |
|---|---|---|
| Validity | 憑證啟用時間與憑證失效時間 | 憑證效期長度視憑證政策而定 |
| .notBefore | 憑證啟用的格林威治時間（GMT），在此時間之前憑證無效 | 見下方時間格式規則 |
| .notAfter | 憑證失效的格林威治時間（GMT），在此時間之後憑證無效 | 見下方時間格式規則 |

notBefore 與 notAfter 的說明相同，依 PKIX 規定：

- 在 2049/12/31 23:59:59（含）之前，使用 UTCTime 資料型態，格式為 YYMMDDHHMMSSZ。
- 在 2050/01/01 00:00:00（含）之後，使用 GeneralizedTime 資料型態，格式為 YYYYMMDDHHMMSSZ。
- 以上兩種格式中，即使秒數 SS 為 00 也不可省略，而最後的 Z 表示 GMT 時間也不可省略。

### subjectPublicKeyInfo

| 欄位 | 內容 | 說明 |
|---|---|---|
| subjectPublicKeyInfo（自簽表寫 SubjectPublicKeyInfo） | 憑證主體的 Public Key Info | 記載 Subject 的 Public Key 類別及 Public Key 的值（自簽寫「Subject」，自發／交互寫「Subject CA」） |
| .algorithm | 代表 subjectPublicKey 類別的 AlgorithmIdentifier | （說明欄空白） |
| .algorithm.algorithm | OID rsaEncryption (1.2.840.113549.1.1.1) | Public Key 類別之 OID，GPKI 目前可使用 rsaEncryption 之 Public Key |
| .algorithm.parameters | NULL | rsaEncryption 演算法雖然不需要 parameters，但其 parameters 必須填上 NULL，不可省略，NULL 之 DER 編碼為 0x0500 |
| .subjectPublicKey | BIT STRING，此 BIT STRING 內含 Subject Public Key 的 DER 編碼值 | GPKI 目前可採用 RSA Public Key，其 BIT STRING 的值內含以下資料型態的 DER 編碼：`RSAPublicKey ::= SEQUENCE { modulus INTEGER, publicExponent INTEGER }` |

### extensions

| 欄位 | 內容 | 說明 |
|---|---|---|
| extensions | SEQUENCE OF Extensions | 內容為一串擴充欄位，包含以下的擴充欄位種類（實際在憑證中的順序可能不是照以下的順序） |

（原文 §1.3.1 頁 13–15；§1.3.2 頁 18–19；§1.3.3 頁 27–29）

## 三、Issuer、Subject 與簽發者用語：三種格式的差異

| 項目 | 自簽（§1.3.1） | 自發（§1.3.2） | 交互（§1.3.3） |
|---|---|---|---|
| Signature 的「內容」欄 | CA 對此憑證簽章所用之簽章演算法之 AlgorithmIdentifier | Issuing CA 對此憑證簽章所用之簽章演算法之 AlgorithmIdentifier | 同自發 |
| Issuer 的「內容」欄 | 憑證簽發者（CA）的名稱 | 憑證簽發者（CA）之 X.500 Name | 同自發 |
| Issuer 的「說明」欄 | CA 本身的 X.500 DN（CA 之 DN 將由主管機關訂定之） | 此交互憑證之 Issuing CA 的 DN（將由各 CA 之主管機關訂定之） | 同自發 |
| Subject 的「內容」欄 | 憑證主體（Subject）的名稱 | 憑證主體（Subject）之 X.500 Name | 同自發 |
| Subject 的「說明」欄 | CA 本身的 X.500 DN，此 DN 必須與 issuer 欄位中的 DN 相同（CA 之 DN 將由主管機關訂定之） | 此自發憑證之 Subject CA 的 DN（將由各 CA 之主管機關訂定之） | 此交互憑證之 Subject CA 的 DN（將由各 CA 之主管機關訂定之） |

三者的 Issuer 與 Subject「說明」欄都另有一句：依 PKIX 規定，所有 ASN.1 DirectoryString 文字編碼一律使用 UTF-8 編碼。

注意：自發憑證 Issuer 的說明欄原文寫的是「此交互憑證之 Issuing CA 的 DN」，這是原文用語（自發表中出現「交互憑證」字樣），這裡照錄不改。

（原文 §1.3.1 頁 13–14；§1.3.2 頁 18–19；§1.3.3 頁 27–28）

## 四、共同的擴充欄位

以下擴充欄位在兩種以上格式出現，結構相同。各擴充欄位一律先有 `.extnId`（填入該擴充欄位的 OID）、`.critical`、`.extnValue`（資料型態為 OCTET STRING，必須以該擴充欄位資料型態的 DER 編碼做為 OCTET STRING 的值）。

### 4.1 subjectKeyIdentifier（三種格式皆有）

| 欄位 | 內容 | 說明 |
|---|---|---|
| .subjectKeyIdentifier | Subject Key Identifier 擴充欄位，Key Identifier 的產生方式依照 PKIX 標準，取 Subject 的 Public Key 的 SHA-1 Hash 值做為 Key Identifier | 此擴充欄位的目的是標示 Subject（自發／交互寫「Subject CA」）所使用的金鑰是哪一把 |
| .extnId | 填入代表此擴充欄位的 OID id-ce-subjectKeyIdentifier (2.5.29.14) | （無） |
| .critical | 在 GPKI 中，subjectKeyIdentifier 必定是 non-critical extension，所以 critical 的值必定是 FALSE | 注意由於 FALSE 是 DEFAULT VALUE，所以 DER 編碼中，此欄位會被省略掉 |
| .extnValue | extnValue 的資料型態是 OCTET STRING | 對於 subjectKeyIdentifier 這種 Extension 而言，必須使用 KeyIdentifier 的 DER 編碼做為此 OCTET STRING 的值 |
| .KeyIdentifier | KeyIdentifier 本身為一個 OCTET STRING 資料型態 | KeyIdentifier 的產生方式依照 PKIX 標準，取 Subject 的 Public Key 的 SHA-1 Hash 值做為 KeyIdentifier 的 OCTET STRING 值 |

（原文 §1.3.1 頁 15；§1.3.2 頁 20–21；§1.3.3 頁 30）

### 4.2 keyUsage（三種格式皆有）

| 欄位 | 內容 | 說明 |
|---|---|---|
| .keyUsage | Key Usage 擴充欄位，記載 Subject Public Key 相對應之 Private Key 的用途限制 | 該格式（自簽／自發／交互）憑證之 Key Usage 將至少包含 keyCertSign 與 cRLSign 兩種用途；若其相對應之私密金鑰可用於簽發線上憑證狀態協定回應訊息時，則 Key Usage 將再包含 digitalSignature |
| .extnId | 填入代表此擴充欄位的 OID id-ce-keyUsage (2.5.29.15) | （無） |
| .critical | 在 GPKI 中，keyUsage 必定是 critical extension，所以 critical 的值必定是 TRUE | 注意由於 TRUE 不是 DEFAULT VALUE，所以 DER 編碼中，此欄位不可被省略掉 |
| .extnValue | extnValue 的資料型態是 OCTET STRING | 對於 keyUsage 這種 Extension 而言，必須使用 KeyUsage 的 DER 編碼做為此 OCTET STRING 的值 |
| .KeyUsage | KeyUsage 本身為一個 Named BIT STRING 資料型態 | 該格式憑證的私密金鑰僅用於簽發憑證與 CRL 時，則此 Named BIT STRING 之 keyCertSign(5) 與 cRLSign(6) 這兩個 Bit 將會被設為 1；若該私密金鑰亦可用於簽發線上憑證狀態協定回應訊息時，則此 Named BIT STRING 之 digitalSignature(0)、keyCertSign(5) 及 cRLSign(6) 這三個 Bit 將會被設為 1 |

三種格式的文字僅「自簽憑證／自發憑證／交互憑證」的名稱不同。

（原文 §1.3.1 頁 15–16；§1.3.2 頁 21；§1.3.3 頁 30–31）

### 4.3 basicConstraints（三種格式皆有，pathLenConstraint 用法不同）

共同部分：

| 欄位 | 內容 | 說明 |
|---|---|---|
| .basicConstraints | Basic Constraints 擴充欄位 | 此擴充欄位的目的是標示此憑證為 CA 憑證（自發／交互另加：並可選擇性地用來限制由此憑證以後的 Certification Path 長度） |
| .extnId | 填入代表此擴充欄位的 OID id-ce-basicConstraints (2.5.29.19) | （無） |
| .critical | 在 GPKI 中，basicConstraints 必定是 critical extension，所以 critical 的值必定是 TRUE | 注意由於 TRUE 不是 DEFAULT VALUE，所以 DER 編碼中，此欄位不可被省略掉 |
| .extnValue | extnValue 的資料型態是 OCTET STRING | 對於 basicConstraints 這種 Extension 而言，必須使用 BasicConstraints 的 DER 編碼做為此 OCTET STRING 的值 |
| .BasicConstraints | `BasicConstraints ::= SEQUENCE { cA BOOLEAN DEFAULT FALSE, pathLenConstraint INTEGER (0..MAX) OPTIONAL }` | 見差異表 |
| .cA（自簽表寫 .Ca） | 填入 TRUE，標示此憑證為 CA 憑證 | 注意由於 TRUE 不是 DEFAULT VALUE，所以 DER 編碼中，此欄位不可被省略掉 |

差異：

| 項目 | 自簽 | 自發／交互（兩者文字相同） |
|---|---|---|
| BasicConstraints 說明 | 在 GPKI 中，自簽憑證只會使用 cA 子欄位，而不會使用 pathLenConstraint 子欄位 | 在 GPKI 中，交互憑證必會使用 cA 子欄位；而 pathLenConstraint 子欄位是有需要限制 Certification Path 長度時，才選擇性地使用（自發表此句主詞也寫「交互憑證」，原文如此） |
| .pathLenConstraint | 無此子欄位 | (Optional) 必要時可填入 Certification Path 長度限制的值 |

pathLenConstraint 的值（自發／交互）：

| 值 | 意義 |
|---|---|
| 省略此欄 | 不設 Certification Path 長度限制 |
| 0 | Subject CA 只能簽發 EE 憑證，不能簽發與其他 CA 進行 Cross Certification |
| 1 | Subject CA 除了能簽發 EE 憑證外，只能再與外面 1 層 CA 進行 Cross Certification |
| 2 | Subject CA 除了能簽發 EE 憑證，能再與外面 1 層 CA 進行 Cross Certification，而該外層 CA 又能再與更外面 1 層 CA 進行 Cross Certification |
| 更大的值 | 原文：餘此類推 |

（原文 §1.3.1 頁 16；§1.3.2 頁 23；§1.3.3 頁 32–33）

## 五、自簽憑證專有：hashedRootKey（§1.3.1）

這個擴充欄位只出現在自簽憑證。

| 欄位 | 內容 | 說明 |
|---|---|---|
| .hashedRootKey | Hashed Root Key 擴充欄位，記載 CA 預定使用的下一把公開金鑰的 Hash 值 | 此擴充欄位為 SET 標準所定義的 Private Extension，在 SET 定義中此欄位必須是 critical 的擴充欄位，但是基於相容性的考量，GPKI 將此欄位設為 non-critical 的選擇性擴充欄位。GPKI 自 101 年 9 月以後簽發的自簽憑證將不再包含 hashedRootKey 欄位 |
| .extnId | 填入代表此擴充欄位的 OID id-set-hashedRootKey (2.23.42.7 0) | （無；OID 寫法轉換不清，請對照 PDF 頁 16） |
| .critical | 在 GPKI 中，hashedRootKey 必定是 non-critical extension，所以 critical 的值必定是 FALSE | 注意由於 FALSE 是 DEFAULT VALUE，所以 DER 編碼中，此欄位會被省略掉 |
| .extnValue | extnValue 的資料型態是 OCTET STRING | 對於 hashedRootKey 這種 Extension 而言，必須使用 SET 所定義的 RootKeyThumb 的 DER 編碼做為此 OCTET STRING 的值 |
| .RootKeyThumb | `RootKeyThumb ::= SEQUENCE { rootKeyThumbprint DigestedData }` | RootKeyThumb 是一個 SEQUENCE，裡面只含有一個 PKCS#7 DigestedData 子欄位 |
| .rootKeyThumbprint | rootKeyThumbprint 的資料型態是一個 PKCS#7 DigestedData，其定義：`DigestedData ::= SEQUENCE { version INTEGER, algorithm AlgorithmIdentifier, contentInfo ContentInfo, digest OCTET STRING }`（原文 contentInfo 後缺逗號，照錄） | （無） |
| .version | version 的值為 0 | 參照 SET 中所定義的版本值 ddVer0(0) |
| .algorithm | 標示用來取 Next Root Public Key Thumb 之雜湊函數的 AlgorithmIdentifier | （無） |
| .algorithm.algorithm | OID id-SHA1 (1.3.14.3.2.26) | 參照 SET 之定義，使用 SHA-1 雜湊函數 |
| .algorithm.parameters | NULL | SHA-1 演算法雖然不需要 parameters，但其 parameters 必須填上 NULL，不可省略，NULL 之 DER 編碼為 0x0500 |
| .contentInfo | contentInfo 的資料型態為 ContentInfo，其定義：`ContentInfo ::= SEQUENCE { contentType ContentType, content Content OPTIONAL }` | 參照 SET 之定義，只使用 contentType 子欄位，而省略 content 子欄位 |
| .contentType | OID id-set-rootKeyThumb (2.23.42.3.0.0) | 參照 SET 之定義，標示此 DigestedData 內含 Next Root Public Key Thumb 資料 |
| .digest | OCTET STRING，此 OCTET STRING 內含下一把預計使用之 Root Public Key 的 PublicKeyInfo 的 SHA-1 雜湊值 | 注意依據 SET 之定義，Next Root Public Key Thumb 是針對整個 SubjectPublicKeyInfo 取雜湊值，而非只取 SubjectPublicKey 的雜湊值，此與 PKIX 所定義的 KeyIdentifier 取法不同 |

（原文 §1.3.1 頁 16–17）

## 六、自發與交互憑證共有的擴充欄位（§1.3.2 與 §1.3.3）

以下欄位僅出現在自發與交互憑證，兩份欄位表的內容相同，只差「Self-Issued Certificate」／「Cross Certificate」的用語。

### 6.1 authorityKeyIdentifier

| 欄位 | 內容 | 說明 |
|---|---|---|
| .authorityKeyIdentifier | Authority Key Identifier 擴充欄位，Key Identifier 的產生方式依照 PKIX 標準，取 Issuing CA 的 Public Key 的 SHA-1 Hash 值做為 Key Identifier | 此擴充欄位的目的是標示 Issuing CA 用來簽發本憑證所使用的金鑰是哪一把，以便在 Issuing CA 更換金鑰及其本身憑證時判斷應該使用 Issuing CA 的哪一張 CA 憑證來檢驗此憑證 |
| .extnId | 填入代表此擴充欄位的 OID id-ce-authorityKeyIdentifier (2.5.29.35) | （無） |
| .critical | 在 GPKI 中，authorityKeyIdentifier 必定是 non-critical extension，所以 critical 的值必定是 FALSE | 注意由於 FALSE 是 DEFAULT VALUE，所以 DER 編碼中，此欄位會被省略掉 |
| .extnValue | extnValue 的資料型態是 OCTET STRING | 對於 authorityKeyIdentifier 這種 Extension 而言，必須使用 AuthorityKeyIdentifier 的 DER 編碼做為此 OCTET STRING 的值 |
| .AuthorityKeyIdentifier | `AuthorityKeyIdentifier ::= SEQUENCE { keyIdentifier [0] KeyIdentifier OPTIONAL, authorityCertIssuer [1] GeneralNames OPTIONAL, authorityCertSerialNumber [2] CertificateSerialNumber OPTIONAL }` | GPKI 憑證依據 PKIX，只採用 keyIdentifier 欄位，而不使用 authorityCertIssuer 與 authorityCertSerialNumber 欄位 |
| .keyIdentifier | keyIdentifier 欄位的資料型態是 KeyIdentifier，而 KeyIdentifier 本身為一個 OCTET STRING 資料型態 | KeyIdentifier 的產生方式依照 PKIX 標準，取 Subject 的 Public Key 的 SHA-1 Hash 值做為 KeyIdentifier 的 OCTET STRING 值（原文此處寫「Subject」，與上列 .authorityKeyIdentifier 寫「Issuing CA」不一致，照原文錄出） |

（原文 §1.3.2 頁 19–20；§1.3.3 頁 29–30）

### 6.2 certificatePolicies

| 欄位 | 內容 | 說明 |
|---|---|---|
| .certificatePolicies | Certificate Policies 擴充欄位，記載 CA 簽發此憑證所使用的憑證政策 | 注意：對於 Self-Issued Certificate（交互憑證則寫 Cross Certificate）而言，此擴充欄位是用來標示 Subject CA 所被允許採用的各種 Certificate Policies，而不是標示 Issuing CA 簽發此憑證時所遵循的 Certificate Policies |
| .extnId | 填入代表此擴充欄位的 OID id-ce-certificatePolicies (2.5.29.32) | （無） |
| .critical | 為了相容性起見，在 GPKI 中，certificatePolicies 被設定為 non-critical extension，所以 critical 的值必定是 FALSE | 注意由於 FALSE 是 DEFAULT VALUE，所以 DER 編碼中，此欄位會被省略掉 |
| .extnValue | extnValue 的資料型態是 OCTET STRING | 對於 certificatePolicies 這種 Extension 而言，必須使用 CertificatePolicies 的 DER 編碼做為此 OCTET STRING 的值 |
| .CertificatePolicies | CertificatePolicies 的資料型態是一個 `SEQUENCE SIZE (1..MAX) OF PolicyInformation` | 在 GPKI 憑證中，該憑證（Self-Issued／Cross Certificate）可能含有 1 個或多個 PolicyInformation，每個 PolicyInformation 的內容如下 |
| *.PolicyInformation | PolicyInformation 為一 SEQUENCE，內含 policyIdentifier 與 policyQualifiers 兩欄 | GPKI 憑證只使用 policyIdentifier 欄位，而不使用 policyQualifiers 欄位 |
| .policyIdentifier | policyIdentifier 欄位的資料型態是 CertPolicyId，而 CertPolicyId 本身為一個 OBJECT IDENTIFIER 資料型態 | 根據 Subject CA 被 Issuing CA 認證通過的保證等級（Assurance Level），填上代表該保證等級之 GPKI Certificate Policy OID |

（原文 §1.3.2 頁 21–22；§1.3.3 頁 31）

### 6.3 policyMappings（Optional）

| 欄位 | 內容 | 說明 |
|---|---|---|
| .policyMappings | (Optional) Policy Mappings 擴充欄位，用來記載各 GPKI Certificate Policy 如何與 Subject CA domain 的各 Certificate Policy 對等 | 此欄位為 Optional，唯有當 Subject CA 所屬 domain 的 Certificate Policy 並非 GPKI Certificate Policy 時，才需要使用此欄位 |
| .extnId | 填入代表此擴充欄位的 OID id-ce-policyMappings (2.5.29.33) | （無） |
| .critical | 遵循 PKIX，在 GPKI 中，policyMappings 必定是 non-critical extension，所以 critical 的值必定是 FALSE | 注意由於 FALSE 是 DEFAULT VALUE，所以 DER 編碼中，此欄位將被省略掉 |
| .extnValue | extnValue 的資料型態是 OCTET STRING | 對於 policyMappings 這種 Extension 而言，必須使用 PolicyMappings 的 DER 編碼做為此 OCTET STRING 的值 |
| .PolicyMappings | PolicyMappings 的資料型態是一個 SEQUENCE，可包含 n（n >= 1）對的 Policy Pairs | 每一個 Policy Pair 的內容將包含一對有對等關係的 Certificate Policy 的 OID，分別為 GPKI Certificate Policy 的 OID 與 Subject CA 所遵循之 Certificate Policy 的 OID |

（原文 §1.3.2 頁 22–23；§1.3.3 頁 31–32）

### 6.4 policyConstraints（Optional）

| 欄位 | 內容 | 說明 |
|---|---|---|
| .policyConstraints | (Optional) Policy Constraints 擴充欄位，用來限制 Certification Path 中的憑證必須含有明確且可接受的 Certificate Policy 擴充欄位，或是用來禁止在 Certification Path 中使用 Policy Mapping 機制 | 此欄位為 Optional，唯有當 Issuing CA 需要對 Subject CA 簽發憑證時是否需要明確包含 Certificate Policy 擴充欄位時，或是要禁止 Subject CA 簽發憑證時使用 PolicyMapping 時，才需要使用此欄位 |
| .extnId | 填入代表此擴充欄位的 OID id-ce-policyConstraints (2.5.29.36) | （無） |
| .critical | 在 GPKI 中，policyConstraints 被設定是 critical extension，所以 critical 的值必定是 TRUE | 注意由於 TRUE 不是 DEFAULT VALUE，所以 DER 編碼中，此欄位不可被省略掉 |
| .extnValue | extnValue 的資料型態是 OCTET STRING | 對於 policyConstraints 這種 Extension 而言，必須使用 PolicyConstraints 的 DER 編碼做為此 OCTET STRING 的值 |
| .PolicyConstraints | `PolicyConstraints ::= SEQUENCE { requireExplicitPolicy [0] SkipCerts OPTIONAL, inhibitPolicyMapping [1] SkipCerts OPTIONAL }`；`SkipCerts ::= INTEGER (0..MAX)` | requireExplicitPolicy 子欄位與 inhibitPolicyMapping 子欄位雖然都是 Optional 的，但是兩者至少其中之一必須有值才行，不能兩者都省略掉 |
| .requireExplicitPolicy | 必須是整數值，整數 0 是指此張憑證本身 | 此整數值表示在 Certification Path 中，由此張憑證算起之第幾張憑證必須開始含有 Certificate Policies 擴充欄位，且該 Certificate Policies 擴充欄位中必須含有可接受的 Policy OID |
| .inhibitPolicyMapping | 必須是整數值，整數 0 是指此張憑證本身 | 此整數值表示在 Certification Path 中，由此張憑證算起之第幾張憑證開始不許使用 Policy Mapping 機制 |

（原文 §1.3.2 頁 23–24；§1.3.3 頁 33–34）

### 6.5 cRLDistributionPoints

| 欄位 | 內容 | 說明 |
|---|---|---|
| .cRLDistributionPoints | CRL Distribution Points 擴充欄位，記載簽發此交互憑證之 CA 公佈此憑證相關之 CRL/CARL 的網址 | 此擴充欄位提供憑證應用軟體取得相關 CRL/CARL 的指引，目前 GPKI 所使用之 CRL Distribution Points 為一個 URL 網址（自發表的「內容」欄同樣寫「此交互憑證」，原文如此） |
| .extnId | 填入代表此擴充欄位的 OID id-ce-cRLDistributionPoints (2.5.29.31) | （無） |
| .critical | 在 GPKI 中，cRLDistributionPoints 被設定為 non-critical extension，所以 critical 的值必定是 FALSE | 注意由於 FALSE 是 DEFAULT VALUE，所以 DER 編碼中，此欄位會被省略掉 |
| .extnValue | extnValue 的資料型態是 OCTET STRING | 對於 cRLDistributionPoints 這種 Extension 而言，必須使用 CRLDistributionPoints 的 DER 編碼做為此 OCTET STRING 的值 |
| .CRLDistributionPoints | CRLDistributionPoints 的資料型態是一個 `SEQUENCE SIZE (1..MAX) OF DistributionPoint` | 在 GPKI 憑證中，將只含有 1 個 DistributionPoint |
| .DistributionPoint | DistributionPoint 為一 SEQUENCE，內含 distributionPoint、reasons 與 cRLIssuer 三欄 | GPKI 憑證只使用 distributionPoint 欄位，而不使用 reasons 與 cRLIssuer 這兩個欄位 |
| .distributionPoint | distributionPoint 欄位的資料型態是 DistributionPointName，而 DistributionPointName 本身為一個 CHOICE 資料型態，可選用 fullName 或 nameRelativeToCRLIssuer | GPKI 憑證的 CRL distributionPoint 是採用 fullName |
| .fullName | fullName 的資料型態是 GeneralNames，而 GeneralNames 的資料型態是 `SEQUENCE SIZE (1..MAX) OF GeneralName` | GPKI 憑證的 CRL distributionPoint 的 fullName 只會包含 1 個 GeneralName |
| .GeneralName | GeneralName 是一個 CHOICE 資料型態 | GPKI 選用 CHOICE 中的 uniformResourceIdentifier，並在此欄中記載 CA 公佈 CRL 檔的 URL |

（原文 §1.3.2 頁 24–25；§1.3.3 頁 34–35）

### 6.6 inhibitAnyPolicy（Optional）

| 欄位 | 內容 | 說明 |
|---|---|---|
| .inhibitAnyPolicy | (Optional) Inhibit Any-Policy 擴充欄位，用來限制在 Certification Path 中使用 anyPolicy 這個特殊的 Certificate Policy OID（OID 值為 2.5.29.32.0） | 此欄位為 Optional，唯有當 Issuing CA 需要禁止 Subject CA 或其下屬 CA 簽發憑證時使用 anyPolicy 這個特殊的 Certificate Policy OID 時，才需要使用此欄位 |
| .extnId | 填入代表此擴充欄位的 OID id-ce-inhibitAnyPolicy (2.5.29.54) | （無） |
| .critical | 在 GPKI 中，inhibitAnyPolicy 被設定是 critical extension，所以 critical 的值必定是 TRUE | 注意由於 TRUE 不是 DEFAULT VALUE，所以 DER 編碼中，此欄位不可被省略掉 |
| .extnValue | extnValue 的資料型態是 OCTET STRING | 對於 policyConstraints 這種 Extension 而言，必須使用 PolicyConstraints 的 DER 編碼做為此 OCTET STRING 的值（原文如此：此處寫的是 policyConstraints／PolicyConstraints，而不是 inhibitAnyPolicy；本檔不更正，請對照 PDF） |
| .InhibitAnyPolicy | 必須是整數值，整數 0 是指此張憑證本身 | 此整數值表示在 Certification Path 中，由此張憑證算起之第幾張憑證開始不許使用 anyPolicy 這個特殊的 Certificate Policy OID |

（原文 §1.3.2 頁 25–26；§1.3.3 頁 35）

### 6.7 authorityInfoAccess

| 欄位 | 內容 | 說明 |
|---|---|---|
| .authorityInfoAccess | Authority Info Access 擴充欄位 | GPKI 使用此擴充欄位記載簽發本憑證之 CA 憑證資訊存取位置，並可視需要提供 OCSP 的存取資訊 |
| .extnId | 填入代表此擴充欄位的 OID id-pe-authorityInfoAccess (1.3.6.1.5.5.7.1.1) | authorityInfoAccess 是 PKIX 所定義的 Private Extension |
| .critical | 在 GPKI 中，authorityInfoAccess 應為 non-critical extension，所以 critical 的值必定是 FALSE | 注意由於 FALSE 是 DEFAULT VALUE，所以 DER 編碼中，此欄位會被省略掉 |
| .extnValue | extnValue 的資料型態是 OCTET STRING | 對於 authorityInfoAccess 這種 Extension 而言，必須使用 AuthorityInfoAccessSyntax 的 DER 編碼做為此 OCTET STRING 的值 |
| .AuthorityInfoAccessSyntax | AuthorityInfoAccessSyntax 的資料型態是一個 `SEQUENCE SIZE (1..MAX) OF AccessDescription` | 在 GPKI 憑證規格中，此擴充欄位至少包含 1 個 caIssuers 這種 AccessDescription，並可視需要加上 ocsp 的 AccessDescription |
| .AccessDescription | AccessDescription 為一 SEQUENCE，內含 accessMethod 與 accessLocation 二欄 | 此擴充欄位提供憑證應用軟體取得與本憑證驗證相關之指引資訊 |

AccessDescription 的兩種內容（caIssuers 必有，ocsp 視需要）：

| 欄位 | 內容 | 說明 |
|---|---|---|
| .accessMethod（caIssuers） | accessMethod 欄位的資料型態是 OBJECT IDENTIFIER，此處填入 OID id-ad-caIssuers (1.3.6.1.5.5.7.48.2) | id-ad-caIssuers 為 PKIX RFC 5280 所定義的 accessMethod |
| .accessLocation（caIssuers） | accessLocation 欄位的資料型態是 GeneralName，而 GeneralName 本身是一個 CHOICE 資料型態，GPKI 選用 CHOICE 中的 uniformResourceIdentifier，並在此欄中記載一個 caIssuers 的 URL | 此 URL 指向與簽發本憑證之 CA 相關之憑證資訊。該資訊得以單一 DER 編碼之憑證，或 BER/DER 編碼之 CMS (PKCS#7) 憑證串列（certs-only）提供；亦可為指向 LDAP 中 CA Entry 之 cACertificate 或 crossCertificatePair Attribute 的 URL 網址（交互表寫小寫 attribute，自發的表尾轉出為大寫 Attribute；意思相同） |
| .accessMethod（ocsp） | accessMethod 欄位的資料型態是 OBJECT IDENTIFIER，此處填入 OID id-ad-ocsp (1.3.6.1.5.5.7.48.1) | id-ad-ocsp 為 PKIX RFC 5280 所定義的 accessMethod |
| .accessLocation（ocsp） | accessLocation 欄位的資料型態是 GeneralName，而 GeneralName 本身是一個 CHOICE 資料型態，GPKI 選用 CHOICE 中的 uniformResourceIdentifier，並在此欄中記載一個 OCSP 服務的 URL | 此 URL 指向 OCSP 伺服器，可提供本憑證的狀態資訊 |

注意：自發憑證（§1.3.2）的 authorityInfoAccess 表在頁 26 開始，表尾（caIssuers 的 accessLocation 後半及整個 ocsp 部分）落在原檔 1.3.3 的頁 27 開頭，內容與交互憑證頁 36 相同；本檔已併入。

（原文 §1.3.2 頁 26–27；§1.3.3 頁 35–36）

## 七、各格式逐項差異速查

| 項目 | 自簽 | 自發 | 交互 |
|---|---|---|---|
| 簽章者 | CA（自己） | Issuing CA | Issuing CA |
| Subject 與 Issuer | Subject DN 必須與 Issuer DN 相同 | 原文未要求相同，各自描述 | 同自發 |
| 擴充欄位數 | 4 個（subjectKeyIdentifier、keyUsage、basicConstraints、hashedRootKey） | 11 個（見第一節） | 11 個（見第一節） |
| basicConstraints.pathLenConstraint | 不使用 | 選用 | 選用 |
| hashedRootKey | 有，且 101 年 9 月以後簽發者不再包含 | 無 | 無 |
| certificatePolicies 說明用詞 | 無此欄位 | Self-Issued Certificate | Cross Certificate |
| policyMappings 等四個 Optional 欄位 | 無 | 有 | 有 |

## 本檔對原文的處理說明

- 沒有省略任何欄位或值；三份欄位表中完全相同的列只寫一次，並註明差異。
- 欄位表在頁面分頁處被切斷的列，已合併回同一列。
- 原文的錯字（如 KeyIDentifier、Polcies、使的）在本檔多已改正；原文序號說明「2's Compliment」本檔寫為 2's Complement。若需逐字比對，請查 PDF。
