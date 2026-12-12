# CRL Explorer

單一 HTML 檔，沒有相依套件。在瀏覽器裡解析 X.509 廢止清冊（DER 或 PEM），不上傳任何東西。

```bash
curl -O http://crl-moica.moi.gov.tw/crl/MOICA-G3-complete.crl
open index.html   # 然後把 .crl 拖進頁面
```

看得到：清冊標頭、檢查（是否依序號排序、重複、序號長度）、原因碼分布、每月撤銷筆數、用序號二分搜尋（不在清冊時顯示前後兩筆相鄰項），以及可篩選、排序的完整清單。

2026-12-12 用 G3 完整清冊（184,419 筆）測過，數字和 `openssl crl -text` 一致，解析約 0.3 秒。**沒有驗證簽章。** `.gitignore` 擋掉 `*.crl`，清冊不進版控。
