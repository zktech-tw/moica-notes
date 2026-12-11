# 一張卡上四張憑證的結構

- **看到什麼**：欄位、型別、長度和延伸欄位順序，整理在[格式](../formats.md)。簽章用憑證的金鑰用途是 `digitalSignature`，加密用是 `keyEncipherment`、`dataEncipherment`。持卡人憑證是 RSA 2048，由 RSA 4096 的 MOICA 憑證簽發，效期 5 年；發證憑證 20 年；根憑證 28 年。
- **怎麼看的**：[cardscope](https://github.com/chihchengliang/cardscope) 匯出的[範本](../fixtures/templates/)。範本不含持卡人欄位的內容。
- **樣本**：一張卡。
- **還沒做**：沒有和卡片管理工具匯出的檔案比對。
