# 卡片怎麼讀

## NFC

- 只講第二代卡片。**實測**：一張真卡，不輸入 PIN 讀出四張憑證（[觀察紀錄](observations/2026-12-11-nfc-read.md)）。
- 網頁做不到：Web NFC 只處理 NDEF，送不了智慧卡指令。要用手機 app，或電腦加非接觸式讀卡機。
- 讀卡指令可以參考 iamreal 的 [Android 讀卡文件](https://github.com/iamreal-tw/iamreal/blob/main/android/docs/card-reading.md)。

## 接觸式讀卡機

**還沒有人照下面的步驟做過。** 裝內政部的 HiCOS 卡片管理工具（[moica.nat.gov.tw](https://moica.nat.gov.tw)），匯出簽章用憑證到版控以外的資料夾，然後：

```bash
openssl x509 -inform der -in sign.cer -noout -text
```

```bash
openssl asn1parse -inform der -in sign.cer -i
```

匯出的檔案如果以 `-----BEGIN CERTIFICATE-----` 開頭，改用 `-inform pem`。

## PIN

讀憑證應該不需要 PIN（接觸式**未確認**）。簽章需要。PIN 輸入錯三次會鎖卡。
