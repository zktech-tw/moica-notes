# 好讀版

官方文件的改寫整理：不照原文節號順序，依主題重排，表格重做。**這不是原文，可能有誤，以官方 PDF 為準**；每段旁有原文節號和頁碼，可以對回 PDF。由模型（Claude Sonnet）改寫，沒有逐句人工核對。權利屬於原作者，見[來源](../sources.md)。

## 作業基準 2.2 版

| 檔案 | 內容 |
|---|---|
| [cps-01-overview](cps-01-overview.md) | 摘要、簡介、成員、用途、儲存庫 |
| [cps-02-identification](cps-02-identification.md) | 命名、初始註冊、金鑰更換、廢止申請的鑑別 |
| [cps-03-lifecycle](cps-03-lifecycle.md) | 申請、簽發、接受、展期、金鑰更換、變更 |
| [cps-04-revocation](cps-04-revocation.md) | 廢止、暫時停用、CRL、OCSP、終止服務 |
| [cps-05-operations](cps-05-operations.md) | 實體、程序、人員控管、稽核記錄、歸檔、復原 |
| [cps-06-technical-controls](cps-06-technical-controls.md) | 金鑰產製與保護、金鑰期限、網路與時戳 |
| [cps-07-formats-and-audit](cps-07-formats-and-audit.md) | 憑證／CRL／OCSP 格式、稽核 |
| [cps-08-legal](cps-08-legal.md) | 費用、責任、隱私、修訂、法律事項 |
| [cps-09-glossary](cps-09-glossary.md) | 名詞和縮寫 |

## 格式剖繪 2.4 版

| 檔案 | 內容 |
|---|---|
| [profile-01-general](profile-01-general.md) | CA 和用戶憑證總則、共通欄位 |
| [profile-02-ca-certificates](profile-02-ca-certificates.md) | 自簽、自發、交互憑證 |
| [profile-03-organization-certificates](profile-03-organization-certificates.md) | 14 種組織憑證 |
| [profile-04-person-certificates](profile-04-person-certificates.md) | 自然人、外來人口、醫事人員憑證 |
| [profile-05-device-certificates-and-crl](profile-05-device-certificates-and-crl.md) | 伺服器、OCSP 等憑證，和 CRL |
| [profile-06-pqc-appendix](profile-06-pqc-appendix.md) | 後量子（PQC）附錄 |

## 已知的限制

- 格式剖繪欄位表的「選擇性」「不使用」符號在 PDF 轉換時遺失；改寫時依 Critical 欄和內文推回，檔內有標註。用到之前請對照 PDF。

- 原文自己的矛盾和筆誤，盡量照原文保留並註明。
