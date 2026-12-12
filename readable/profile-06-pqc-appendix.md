> 這是官方文件的改寫整理，不是原文，可能有誤；以官方 PDF 為準（見 [來源](../sources.md)）。

# 附錄 A：PQC 憑證及憑證廢止清冊格式剖繪（格式剖繪 2.4）

本檔涵蓋格式剖繪第 2.4 版附錄 A 全部（A.1 PQC 憑證格式剖繪、A.2 PQC 憑證廢止清冊格式剖繪、A.3 參考文獻），原文頁 271–290。

附錄 A 屬**規範性（Normative）**，說明 GPKI 導入 PQC 演算法及相關技術標準時，既有 X.509 公開金鑰憑證與 CRL 格式剖繪需要配合調整的欄位與設計原則。傳統 RSA 演算法相關資訊應依演算法汰換時程逐步移除。（原文 附錄 A 前言，頁 271）

## 重點

- 憑證與 CRL 仍是 X.509 的 SIGNED 資料；只調整簽章演算法、SubjectPublicKeyInfo、keyUsage、extKeyUsage 等欄位。
- 簽章演算法可用三類：傳統（sha256WithRSAEncryption）、PQC（ML-DSA）、混合（ML-DSA 搭配 RSA 的 Composite）。
- parameters 規則：只有 sha256WithRSAEncryption（簽章）或 rsaEncryption（公鑰）必須帶 NULL（DER `0x0500`）；PQC 與混合演算法不得包含 parameters。
- PQC 演算法及其混合模式不支援「雙重用途（Dual Usage）」，因此 SubjectPublicKeyInfo 與 keyUsage 依憑證種類、金鑰用途分別規定；ML-KEM 憑證的 keyUsage 只能設 keyEncipherment。
- subjectPublicKey 的 BIT STRING：ML-DSA / ML-KEM 為不經 ASN.1 封裝的原始位元組；Composite 為原始位元組串接，ML-DSA / ML-KEM 公鑰在前、RSA 公鑰在後。
- CRL 只調整簽章相關的兩處（外層 algorithmIdentifier 與 TBS 內的 signature），規則與憑證相同。

---

## 1. 設計原則（A.1.1、A.2.1）

憑證除遵循 X.509 標準[1]及 RFC 5280[2]外，另參考：

| 參考 | 內容 | 適用 |
| --- | --- | --- |
| [A-1] RFC 9881 | IETF PKIX ML-DSA 演算法識別碼 | 憑證、CRL |
| [A-2] RFC 9935 | IETF PKIX ML-KEM 演算法識別碼 | 僅憑證 |
| [A-3] | 適用於 X.509 PKI 架構之 Composite ML-DSA 使用規範 | 憑證、CRL |
| [A-4] | 適用於 X.509 PKI 架構之 Composite ML-KEM 使用規範 | 僅憑證 |

CRL 除遵循 X.509 標準[1]及 RFC 5280[2]之 CRL 規格外，只參考 [A-1] 與 [A-3]。

（原文 §A.1.1，頁 271；§A.2.1，頁 287）

---

## 2. 憑證的外層結構（A.1.2.1）

導入 PQC 後的憑證仍為 X.509 公開金鑰憑證，屬於 SIGNED 資料。

| 欄位 | 內容 | 說明 |
| --- | --- | --- |
| toBeSigned | To-Be-Signed 憑證（尚未簽章的憑證） | 格式遵循 X.509 標準，內容隨憑證種類而異（見 §3 起） |
| algorithmIdentifier | CA 簽署此 To-Be-Signed 憑證所用的 AlgorithmIdentifier | 值必須與 toBeSigned 內 `signature` 欄的值相同 |
| .algorithm | 簽章演算法 OID | 見 §2.1 |
| .parameters | 簽章演算法的參數 | 見 §2.2 |
| signature | CA 對 toBeSigned 的簽章 | — |

（原文 §A.1.2.1，頁 271–272）

### 2.1 可用的簽章演算法 OID

此表同時適用於：憑證外層 `algorithmIdentifier.algorithm`、TBS 憑證內 `signature.algorithm`（§3），以及 CRL 兩處對應欄位（§8）。

| 類別 | 演算法 | OID |
| --- | --- | --- |
| 傳統 | sha256WithRSAEncryption | 1.2.840.113549.1.1.11 |
| PQC（ML-DSA） | id-ml-dsa-65 | 2.16.840.1.101.3.4.3.18 |
| PQC（ML-DSA） | id-ml-dsa-87 | 2.16.840.1.101.3.4.3.19 |
| 混合（ML-DSA 搭配 RSA） | id-MLDSA65-RSA3072-PSS-SHA512 | 1.3.6.1.5.5.7.6.41 |
| 混合 | id-MLDSA65-RSA3072-PKCS15-SHA512 | 1.3.6.1.5.5.7.6.42 |
| 混合 | id-MLDSA65-RSA4096-PSS-SHA512 | 1.3.6.1.5.5.7.6.43 |
| 混合 | id-MLDSA65-RSA4096-PKCS15-SHA512 | 1.3.6.1.5.5.7.6.44 |
| 混合 | id-MLDSA87-RSA3072-PSS-SHA512 | 1.3.6.1.5.5.7.6.52 |
| 混合 | id-MLDSA87-RSA4096-PSS-SHA512 | 1.3.6.1.5.5.7.6.53 |

注意：簽章只列 ML-DSA-65 與 ML-DSA-87（及其混合），沒有 ML-DSA-44 系列（ML-DSA-44 只出現在用戶憑證的公鑰，見 §4）。

### 2.2 簽章演算法的 parameters

| 簽章演算法 | parameters |
| --- | --- |
| sha256WithRSAEncryption（傳統） | 必須包含，值為 NULL，不可省略；NULL 的 DER 編碼為 `0x0500` |
| PQC 或混合 PQC 簽章演算法 | 不得包含，應予省略 |

（原文 §A.1.2.1，頁 272；與 §A.1.2.2 (1) 頁 273–274、§A.2.2.1 頁 288 一致）

---

## 3. To-Be-Signed 憑證：`signature` 欄位（A.1.2.2 (1)）

- 內容：CA 對此 TBS 憑證簽章時所用的 AlgorithmIdentifier。
- 此欄的值必須與外層 SIGNED 憑證的 `algorithmIdentifier` 欄相同。
- `.algorithm` 可用的 OID 與 §2.1 完全相同。
- `.parameters` 規則與 §2.2 完全相同（傳統必須含 NULL / `0x0500`；PQC 與混合不得包含）。

（原文 §A.1.2.2 (1)，頁 273–274）

---

## 4. SubjectPublicKeyInfo 欄位（A.1.2.2 (2)）

PQC 演算法及其混合模式不支援「雙重用途（Dual Usage）」，所以 SubjectPublicKeyInfo 依憑證種類與金鑰用途分為四種：

| # | 憑證種類 | 涵蓋範圍 |
| --- | --- | --- |
| 1 | 僅供簽發憑證與 CRL 及驗簽章用的 CA 憑證 | 自簽憑證、自發憑證、交互憑證 |
| 2 | 僅供驗簽章用的用戶憑證 | 時戳伺服器應用軟體憑證、OCSP 伺服器憑證、一站式專屬授權憑證 |
| 3 | 提供驗簽章與金鑰加密用的 TLS 類伺服器應用軟體憑證，及採用單金鑰對或雙金鑰對系統提供驗簽章與加密用的用戶憑證 | 專屬類伺服器應用軟體憑證、應用軟體客戶端專屬憑證 |
| 4 | 採用雙金鑰對提供驗簽章與加密用的用戶憑證 | 上述用戶憑證類型以外的所有用戶憑證 |

（原文 §A.1.2.2 (2)，頁 274、276–277、279）

四種共通的欄位結構：

| 欄位 | 說明 |
| --- | --- |
| SubjectPublicKeyInfo | 憑證主體的 Public Key Info，記載 Subject 的 Public Key 類別與值 |
| .algorithm（AlgorithmIdentifier） | 代表 subjectPublicKey 類別 |
| .algorithm.algorithm | Public Key 類別 OID，依憑證種類而異（見 §4.1） |
| .algorithm.parameters | 見 §4.2 |
| .subjectPublicKey | BIT STRING，內容依演算法而異（見 §4.3） |

### 4.1 各憑證種類可用的 Public Key 類別 OID

先列所有 OID，後面的表只用名稱。

| 名稱 | OID |
| --- | --- |
| rsaEncryption | 1.2.840.113549.1.1.1 |
| id-ml-dsa-44 | 2.16.840.1.101.3.4.3.17 |
| id-ml-dsa-65 | 2.16.840.1.101.3.4.3.18 |
| id-ml-dsa-87 | 2.16.840.1.101.3.4.3.19 |
| id-MLDSA44-RSA2048-PSS-SHA256 | 1.3.6.1.5.5.7.6.37 |
| id-MLDSA44-RSA2048-PKCS15-SHA256 | 1.3.6.1.5.5.7.6.38 |
| id-MLDSA65-RSA3072-PSS-SHA512 | 1.3.6.1.5.5.7.6.41 |
| id-MLDSA65-RSA3072-PKCS15-SHA512 | 1.3.6.1.5.5.7.6.42 |
| id-MLDSA65-RSA4096-PSS-SHA512 | 1.3.6.1.5.5.7.6.43 |
| id-MLDSA65-RSA4096-PKCS15-SHA512 | 1.3.6.1.5.5.7.6.44 |
| id-MLDSA87-RSA3072-PSS-SHA512 | 1.3.6.1.5.5.7.6.52 |
| id-MLDSA87-RSA4096-PSS-SHA512 | 1.3.6.1.5.5.7.6.53 |
| id-alg-ml-kem-512 | 2.16.840.1.101.3.4.4.1 |
| id-alg-ml-kem-768 | 2.16.840.1.101.3.4.4.2 |
| id-alg-ml-kem-1024 | 2.16.840.1.101.3.4.4.3 |
| id-MLKEM768-RSA2048-SHA3-256 | 1.3.6.1.5.5.7.6.55 |
| id-MLKEM768-RSA3072-SHA3-256 | 1.3.6.1.5.5.7.6.56 |
| id-MLKEM768-RSA4096-SHA3-256 | 1.3.6.1.5.5.7.6.57 |
| id-MLKEM1024-RSA3072-SHA3-256 | 1.3.6.1.5.5.7.6.62 |

各憑證種類可用的公鑰類別（驗證簽章用 / 加密用）：

| 憑證種類 | 用途 | 傳統 | PQC | 混合 PQC |
| --- | --- | --- | --- | --- |
| 1. CA 憑證 | 簽發憑證與 CRL、驗簽章 | rsaEncryption | id-ml-dsa-65、id-ml-dsa-87 | id-MLDSA65-RSA3072-PSS-SHA512、id-MLDSA65-RSA3072-PKCS15-SHA512、id-MLDSA65-RSA4096-PSS-SHA512、id-MLDSA65-RSA4096-PKCS15-SHA512、id-MLDSA87-RSA3072-PSS-SHA512、id-MLDSA87-RSA4096-PSS-SHA512 |
| 2. 僅驗簽章用戶憑證 | 驗簽章 | rsaEncryption | id-ml-dsa-44、id-ml-dsa-65、id-ml-dsa-87 | id-MLDSA44-RSA2048-PSS-SHA256、id-MLDSA44-RSA2048-PKCS15-SHA256，加上與 CA 憑證相同的六個混合 OID（共 8 個） |
| 3 與 4 | 驗證簽章 | rsaEncryption | id-ml-dsa-44、id-ml-dsa-65、id-ml-dsa-87 | 與第 2 種相同（8 個）：id-MLDSA44-RSA2048-PSS-SHA256、id-MLDSA44-RSA2048-PKCS15-SHA256、id-MLDSA65-RSA3072-PSS/PKCS15-SHA512、id-MLDSA65-RSA4096-PSS/PKCS15-SHA512、id-MLDSA87-RSA3072-PSS-SHA512、id-MLDSA87-RSA4096-PSS-SHA512 |
| 3 與 4 | 加密 | rsaEncryption | id-alg-ml-kem-512、id-alg-ml-kem-768、id-alg-ml-kem-1024（ML-KEM） | id-MLKEM768-RSA2048-SHA3-256、id-MLKEM768-RSA3072-SHA3-256、id-MLKEM768-RSA4096-SHA3-256、id-MLKEM1024-RSA3072-SHA3-256（ML-KEM 搭配 RSA） |
| 3 | 驗證簽章與加密（同一把金鑰） | rsaEncryption（原文僅列此項） | — | — |

補充：

- 第 3 種的「驗證簽章與加密」一列，原文只列出傳統演算法 rsaEncryption，沒有列 PQC 或混合選項（與 PQC 不支援 Dual Usage 的前提一致；但這是原文表格的呈現，我們不另行推論）。
- 第 4 種（雙金鑰對）原文只列「1. 驗證簽章」「2. 加密」兩項，沒有第 3 項。
- 第 2 種的混合 OID 清單原文為：MLDSA44-RSA2048-PSS-SHA256、MLDSA44-RSA2048-PKCS15-SHA256、MLDSA65-RSA3072-PSS/PKCS15-SHA512、MLDSA65-RSA4096-PSS/PKCS15-SHA512、MLDSA87-RSA3072-PSS-SHA512、MLDSA87-RSA4096-PSS-SHA512（共 8 個）。

（原文 §A.1.2.2 (2)，頁 274–275（CA）、276（僅驗簽章）、277–278（第 3 種）、279–280（第 4 種））

### 4.2 `.algorithm.parameters`

| Public Key 類別 | parameters |
| --- | --- |
| rsaEncryption（傳統） | 必須包含，值為 NULL，不可省略；NULL 的 DER 編碼為 `0x0500` |
| PQC 或混合 PQC 演算法 | 不得包含，應予省略 |

（四種憑證種類規定相同。原文 頁 275、276、278、280）

### 4.3 `.subjectPublicKey` 的內容

`subjectPublicKey` 是 BIT STRING，用以包含 Subject Public Key 的位元組資料；內容依各演算法規定，可能為 DER 編碼值，或未經 ASN.1 封裝的原始位元組。

| 公鑰種類 | BIT STRING 內容 | 適用憑證種類 |
| --- | --- | --- |
| RSA | 下列結構的 DER 編碼：`RSAPublicKey ::= SEQUENCE { modulus INTEGER, publicExponent INTEGER }` | 全部 |
| ML-DSA | 對應公鑰的原始位元組，不進行任何 ASN.1 結構封裝 | 1、2 |
| ML-DSA 或 ML-KEM | 對應公鑰的原始位元組，不進行任何 ASN.1 結構封裝 | 3、4 |
| Composite ML-DSA | 未經 ASN.1 封裝的公鑰原始位元組串接值；順序：ML-DSA 公鑰在前、RSA 公鑰在後 | 1、2 |
| Composite ML-DSA 或 Composite ML-KEM | 未經 ASN.1 封裝的公鑰原始位元組串接值；順序：ML-DSA / ML-KEM 公鑰在前、RSA 公鑰在後 | 3、4 |

（原文 §A.1.2.2 (2)，頁 275、276–277、278–279、280–281）

---

## 5. keyUsage 擴充欄位（A.1.2.2 (3)）

keyUsage 依金鑰用途分五種：

| # | 憑證種類 |
| --- | --- |
| 1 | 僅供簽發憑證與 CRL 及驗簽章用的 CA 憑證 |
| 2 | 僅供驗簽章用的用戶憑證 |
| 3 | 提供驗簽章與金鑰加密用的 TLS 類伺服器應用軟體憑證 |
| 4 | 採用單金鑰對或雙金鑰對系統提供驗簽章與加密用的用戶憑證 |
| 5 | 採用雙金鑰對提供驗簽章與加密用的用戶憑證 |

第 1、2 種的 keyUsage 已符合 PQC 演算法要求，**無須調整**。第 3、4、5 種如下。

（原文 §A.1.2.2 (3)，頁 281）

### 5.1 三種共通的欄位規則

| 欄位 | 規則 |
| --- | --- |
| .extnId | `id-ce-keyUsage`（2.5.29.15） |
| .critical | 在 GPKI 中 keyUsage 必定是 critical extension，值必定為 TRUE；因 TRUE 不是 DEFAULT VALUE，DER 編碼中此欄位不可省略 |
| .extnValue | OCTET STRING；其值必須是 KeyUsage 的 DER 編碼 |
| .KeyUsage | Named BIT STRING，各 bit 的設定見下 |

（原文 頁 282、284、285）

### 5.2 第 3 種：TLS 類伺服器應用軟體憑證（驗簽章與金鑰加密）

Key Usage 應依金鑰演算法設定用途。

| 金鑰對演算法 | 可用於 | Key Usage 應包含 | Named BIT STRING |
| --- | --- | --- | --- |
| 傳統 | 簽章與金鑰加密 | digitalSignature、keyEncipherment | digitalSignature(0) 與 keyEncipherment(2) 應設為 1 |
| PQC（ML-DSA）或混合（ML-DSA 搭配 RSA） | 僅簽章 | digitalSignature | digitalSignature(0) 應設為 1 |
| PQC（ML-KEM）或混合（ML-KEM 搭配 RSA） | 僅金鑰加密 | 僅可設定為 keyEncipherment | keyEncipherment(2) 須為唯一設為 1 的 bit |

（原文 頁 281–283）

### 5.3 第 4 種：單金鑰對或雙金鑰對系統的用戶憑證

可依需求採用單金鑰對（Single Key Pair）或雙金鑰對（Dual Key Pairs）系統。

**單金鑰對：**

| 憑證用途 | Key Usage 應包含 | Named BIT STRING |
| --- | --- | --- |
| 簽章 | digitalSignature | digitalSignature(0) 應設為 1 |
| 加解密，傳統演算法金鑰對 | keyEncipherment、dataEncipherment | keyEncipherment(2)、dataEncipherment(3) 應設為 1 |
| 加解密，PQC（ML-KEM）或混合（ML-KEM 搭配 RSA）金鑰對 | 僅可設定為 keyEncipherment | keyEncipherment(2) 須為唯一設為 1 的 bit |
| 同時簽章與加解密 | digitalSignature、keyEncipherment、dataEncipherment | digitalSignature(0)、keyEncipherment(2)、dataEncipherment(3) 這三個 bit 應設為 1 |

**雙金鑰對：** 建議分別用於簽章與加解密。

| 憑證用途 | Key Usage 應包含 | Named BIT STRING |
| --- | --- | --- |
| 驗簽章用憑證 | digitalSignature | digitalSignature(0) 應設為 1 |
| 加密用憑證，傳統演算法 | keyEncipherment、dataEncipherment | keyEncipherment(2)、dataEncipherment(3) 應設為 1 |
| 加密用憑證，PQC（ML-KEM）或混合（ML-KEM 搭配 RSA） | 僅可設定為 keyEncipherment | keyEncipherment(2) 須為唯一設為 1 的 bit |

（原文 頁 283–285）

### 5.4 第 5 種：雙金鑰對的用戶憑證

GPKI **建議**每個 Subject 採用雙金鑰對（Dual Key Pairs）系統，分別用於簽章與加解密。

| 憑證用途 | Key Usage 應包含 | Named BIT STRING |
| --- | --- | --- |
| 驗簽章用憑證 | digitalSignature | digitalSignature(0) 應設為 1 |
| 加密用憑證，傳統演算法 | keyEncipherment、dataEncipherment | keyEncipherment(2)、dataEncipherment(3) 應設為 1 |
| 加密用憑證，PQC（ML-KEM）或混合（ML-KEM 搭配 RSA） | 僅可設定為 keyEncipherment | keyEncipherment(2) 須為唯一設為 1 的 bit |

（原文 頁 285–286）

---

## 6. extKeyUsage 擴充欄位（A.1.2.2 (4)）

只規定 **TLS 類伺服器應用軟體憑證**；其 extKeyUsage 依 keyUsage 的內容設定。

| 欄位 | 規則 |
| --- | --- |
| .extnId | `id-ce-extKeyUsage`（2.5.29.37） |
| .critical | 為了強制應用系統識別此憑證的特殊用途，必定是 critical extension，值必定為 TRUE；因 TRUE 不是 DEFAULT VALUE，DER 編碼中不可省略 |
| .extnValue | OCTET STRING；其值必須是 ExtKeyUsageSyntax 的 DER 編碼 |
| .ExtKeyUsageSyntax | `SEQUENCE SIZE (1..MAX) OF KeyPurposeId`；TLS 憑證至少包含 1 個 KeyPurposeId |
| .KeyPurposeId = `id-kp-serverAuth`（1.3.6.1.5.5.7.3.1） | **Required**（RFC 5280 定義的 Key Purpose OID） |
| .KeyPurposeId = `id-kp-clientAuth`（1.3.6.1.5.5.7.3.2） | **Optional**（RFC 5280 定義）；當 Key Usage 僅設定 keyEncipherment(2) 為 1 時，此欄位應省略 |

（原文 §A.1.2.2 (4)，頁 286–287）

---

## 7. 憑證廢止清冊（CRL）：外層結構（A.2.2.1）

導入 PQC 後的 CRL 仍為 X.509 CRL，屬於 SIGNED 資料。

| 欄位 | 內容 | 說明 |
| --- | --- | --- |
| toBeSigned | To-Be-Signed CRL（尚未簽章的 CRL） | 格式遵循 X.509 標準，內容隨 CRL 種類而異 |
| algorithmIdentifier | CA 簽署此 To-Be-Signed CRL 所用的 AlgorithmIdentifier | 值必須與 toBeSigned CRL 內 `signature` 欄的值相同 |
| .algorithm | 簽章演算法 OID | 與 §2.1 相同（傳統 1 個、ML-DSA 2 個、混合 6 個） |
| .parameters | — | sha256WithRSAEncryption 必須含 NULL（`0x0500`）；PQC 與混合不得包含，應省略 |
| signature | CA 對 To-Be-Signed CRL 的簽章 | — |

（原文 §A.2.2.1，頁 287–288）

## 8. To-Be-Signed CRL：`signature` 欄位（A.2.2.2）

CRL 的 TBS 部分只有 `signature` 欄位需要調整。

- 內容：CA 對此 TBS CRL 簽章時所用的 AlgorithmIdentifier。
- 此欄的值必須與外層 SIGNED CRL 的 `algorithmIdentifier` 欄相同。
- `.algorithm` 可用的 OID 與 §2.1 相同。
- `.parameters`：傳統簽章演算法須含 NULL（`0x0500`），不可省略；PQC 與混合簽章演算法不得包含，應予省略。

（原文 §A.2.2.2，頁 288–289）

---

## 9. 參考文獻（A.3）

| 編號 | 文獻 | 原文所載日期 |
| --- | --- | --- |
| [A-1] | Massimo, Kampanakis, Turner, Westerbaan, "Internet X.509 Public Key Infrastructure -- Algorithm Identifiers for the Module-Lattice-Based Digital Signature Algorithm (ML-DSA)", IETF RFC 9881 | October 2025 |
| [A-2] | Turner, Kampanakis, Massimo, Westerbaan, "Internet X.509 Public Key Infrastructure - Algorithm Identifiers for the Module-Lattice-Based Key-Encapsulation Mechanism (ML-KEM)", IETF RFC 9935 | March 2026 |
| [A-3] | Ounsworth, Gray, Pala, Klaussner, Fluhrer, "Composite Module-Lattice-Based Digital Signature Algorithm (ML-DSA) for use in X.509 Public Key Infrastructure", Work in Progress, Internet-Draft, draft-ietf-lamps-pq-composite-sigs-19 | April 21, 2026 |
| [A-4] | Ounsworth, Gray, Pala, Klaussner, Fluhrer, "Composite ML-KEM for use in X.509 Public Key Infrastructure", Work in Progress, Internet-Draft, draft-ietf-lamps-pq-composite-kem-14 | March 27, 2026 |

[A-3]、[A-4] 在原文中為 Work in Progress（Internet-Draft）。

（原文 §A.3，頁 289–290）
