# 空間分析專案 - 中央氣象署氣象站資料

## 專案結構

```
spatial_analysis/
├── data/          # 存放原始資料
├── output/        # 存放分析結果
├── scripts/       # 存放分析腳本
├── .env          # API設定檔
├── .gitignore    # Git忽略設定
└── requirements.txt # Python套件依賴
```

## 環境設定

1. 安裝Python套件：
```bash
pip install -r requirements.txt
```

2. 設定API金鑰：
在 `.env` 檔案中加入：
```
CWA_API_KEY=your_api_key_here
```

## 使用方法

### 獲取中央氣象署氣象站資料

執行氣象站資料獲取腳本：

```bash
cd scripts
python cwa_weather_api.py
```

### API說明

- **API代碼**: O-A0003-001 (自動氣象站觀測資料)
- **資料來源**: 中央氣象署開放資料平台
- **更新頻率**: 即時更新

### 輸出資料

腳本會在 `output/` 資料夾中產生：
- `temperature_data_YYYYMMDD_HHMMSS.csv` - CSV格式氣象站資料
- `temperature_data_YYYYMMDD_HHMMSS.json` - JSON格式氣象站資料

### 資料欄位說明

- `station_id`: 氣象站代碼
- `station_name`: 氣象站名稱
- `latitude`: 緯度
- `longitude`: 經度
- `location_county`: 所在縣市
- `location_town`: 所在鄉鎮
- `temperature`: 氣溫 (°C)
- `humidity`: 相對濕度 (%)
- `observed_time`: 觀測時間

## 注意事項

1. 請先向[中央氣象署開放資料平台](https://opendata.cwa.gov.tw/)申請API金鑰
2. API有請求頻率限制，請適當控制請求間隔
3. 資料更新頻率為即時，但建議不要過於頻繁請求
