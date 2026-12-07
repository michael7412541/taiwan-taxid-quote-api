# Taiwan Tax ID & Quote API (Python)

輕量級、零第三方套件依賴的 **台灣統一編號驗證（支援財政部 2023 新制 mod 5 規則）與 5% 營業稅報價計算 REST API 微服務**。

## API 端點

- `GET /health` — 服務健康檢查
- `GET /api/v1/tax-id/validate?id=04595257` — 驗證 8 碼台灣統一編號（含第 7 碼為 7 之特殊規則與新制 5 整除檢查）
- `POST /api/v1/quote/calculate` — 依品項清單計算未稅小計、5% 營業稅與含稅總計，並可選擇同步檢核統編

## 執行測試與啟動

```bash
# 執行自動化單元測試
python -m unittest discover -s tests -v

# 啟動 HTTP API 服務（預設 Port 8080）
python -m src.server
```

## 授權

MIT License
