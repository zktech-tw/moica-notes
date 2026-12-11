# 假憑證

目標：一個產生器，做出形狀像 MOICA 的假發證金鑰、假持卡人憑證和假清冊，讓人不用真卡片就能開發和測試。**產生器還沒寫。**

## 範本

`templates/` 是用 [cardscope](https://github.com/chihchengliang/cardscope) 從一張真卡匯出的形狀（2026-12-11）。每個欄位有標籤、長度和順序；持卡人的值只描述長度和字元種類，不抄內容。

| 檔案 | 憑證 | 金鑰 | 簽它的金鑰 | 效期 |
|---|---|---|---|---|
| [`root-grca-g3.json`](templates/root-grca-g3.json) | 政府憑證總管理中心（GRCA G3） | RSA 4096 | RSA 4096（自簽） | 28 年 |
| [`ca-moica-g3.json`](templates/ca-moica-g3.json) | MOICA 發證憑證 | RSA 4096 | RSA 4096 | 20 年 |
| [`user-signing.json`](templates/user-signing.json) | 持卡人簽章用 | RSA 2048 | RSA 4096 | 5 年 |
| [`user-encryption.json`](templates/user-encryption.json) | 持卡人加密用 | RSA 2048 | RSA 4096 | 5 年 |

只有一張卡。別的卡、G2 發的憑證、附卡、行動憑證都沒看過。

持卡人範本留下的長度裡，看得出因人而異的只有姓名（三個中文字，很常見）；兩張憑證的大小差一個位元組，來自序號長度。沒有電子郵件欄位。清冊分割點網址的長度也留著。

## 寫產生器要注意

- 發證憑證自己的主體名稱在範本裡是遮住的，要從下一層憑證的簽發者名稱抄，鏈才接得起來。
- 假憑證的 `authorityKeyIdentifier` 要對上假發證憑證的 `subjectKeyIdentifier`。
- 欄位位置不是固定的：兩張持卡人憑證的序號長度差一個位元組。

## 還要涵蓋的情況

G2 和 G3、姓名長度不同、有沒有寫電子郵件、附卡和行動憑證、過期、停用中、已廢止。清冊沒有範本，卡片上讀不到。
