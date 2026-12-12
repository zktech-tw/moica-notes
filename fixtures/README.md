# 假憑證

做出形狀像 MOICA 的假憑證鏈（根、發證、持卡人簽章、持卡人加密），讓人不用真卡片就能開發和測試。所有值都是假的。需要 Python 3 和 openssl。

```bash
python3 generate.py --out out
```

- `--name 歐陽測試範例`：換姓名長度，後面的欄位位置跟著移動。
- `--not-before 2015-01-01`：做出過期的憑證。
- 測試：`python3 -m unittest test_generate`。檢查欄位的標籤、長度、順序和範本相同，而且 openssl 驗得過整條鏈。

只認真正 MOICA 公鑰的服務**不會收**這些假憑證，測試時要把驗證端的發證公鑰換成 `out/ca.der` 的。私鑰寫在 `out/`，每次重新產生。

## 範本

`templates/` 是用 [cardscope](https://github.com/chihchengliang/cardscope) 從一張真卡匯出的形狀（2026-12-11）。每個欄位有標籤、長度和順序；持卡人的值只描述長度和字元種類，不抄內容。

| 檔案 | 憑證 | 金鑰 | 簽它的金鑰 | 效期 |
|---|---|---|---|---|
| [`root-grca-g3.json`](templates/root-grca-g3.json) | 政府憑證總管理中心（GRCA G3） | RSA 4096 | RSA 4096（自簽） | 28 年 |
| [`ca-moica-g3.json`](templates/ca-moica-g3.json) | MOICA 發證憑證 | RSA 4096 | RSA 4096 | 20 年 |
| [`user-signing.json`](templates/user-signing.json) | 持卡人簽章用 | RSA 2048 | RSA 4096 | 5 年 |
| [`user-encryption.json`](templates/user-encryption.json) | 持卡人加密用 | RSA 2048 | RSA 4096 | 5 年 |

只有一張卡。別的卡、G2 發的憑證、附卡、行動憑證都沒看過。

持卡人範本留下的長度裡，看得出因人而異的只有姓名（三個中文字，很常見）；兩張憑證的大小差一個位元組，來自序號前面補的 `00`。沒有電子郵件欄位。清冊分割點網址的長度也留著。

## 產生器做的事

- 發證憑證自己的主體名稱在範本裡是遮住的，要從下一層憑證的簽發者名稱抄，鏈才接得起來。
- 假憑證的 `authorityKeyIdentifier` 要對上假發證憑證的 `subjectKeyIdentifier`。
- 欄位位置不是固定的：序號是 16 位元組的正整數，最高位元為 1 時前面補 `00`（DER 佔 17 位元組），產生器照這個規則做。

## 還要涵蓋的情況

已經能做：不同的姓名長度、過期。還不能做：G2、寫了電子郵件的、附卡、行動憑證和外來人口（格式剖繪有寫欄位，但沒有實物樣本可以核對，所以還沒做）、停用中和已廢止（沒有清冊的範本）。
