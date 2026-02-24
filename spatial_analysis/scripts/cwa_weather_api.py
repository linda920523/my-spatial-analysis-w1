#!/usr/bin/env python3
"""
中央氣象署(CWA)自動氣象站觀測API串接腳本
API代碼: O-A0003-001
獲取全台及時氣溫數據
"""

import os
import requests
import json
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
import time

# 載入環境變數
load_dotenv()

class CWAWeatherAPI:
    def __init__(self):
        self.api_key = os.getenv('CWA_API_KEY')
        self.base_url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore"
        self.dataset_id = "O-A0003-001"  # 自動氣象站觀測資料
        
        if not self.api_key:
            raise ValueError("請在 .env 檔案中設定 CWA_API_KEY")
    
    def fetch_weather_data(self, location_name=None):
        """
        獲取氣象站觀測資料
        
        Args:
            location_name (str, optional): 特定地點名稱，如 '台北'、'高雄' 等
        
        Returns:
            dict: API回應資料
        """
        url = f"{self.base_url}/{self.dataset_id}"
        headers = {
            "Authorization": f"CWA-API-Key {self.api_key}",
            "Content-Type": "application/json"
        }
        
        params = {}
        if location_name:
            params["locationName"] = location_name
        
        try:
            print(f"正在獲取氣象資料...")
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get("success") == "true":
                print(f"成功獲取 {len(data['records']['Station'])} 個氣象站資料")
                return data
            else:
                print(f"API回應失敗: {data.get('message', '未知錯誤')}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"API請求錯誤: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"JSON解析錯誤: {e}")
            return None
    
    def extract_temperature_data(self, weather_data):
        """
        從氣象資料中提取氣溫資訊
        
        Args:
            weather_data (dict): API回應的氣象資料
        
        Returns:
            pd.DataFrame: 包含氣溫資料的DataFrame
        """
        if not weather_data:
            return None
        
        stations = weather_data['records']['Station']
        temperature_data = []
        
        for station in stations:
            try:
                # 提取基本資訊
                station_info = {
                    'station_id': station['StationID'],
                    'station_name': station['StationName']['StationName_Zh'],
                    'latitude': float(station['GeoInfo']['Coordinates']['Coordinate'][0]['StationLatitude']),
                    'longitude': float(station['GeoInfo']['Coordinates']['Coordinate'][0]['StationLongitude']),
                    'location_county': station['GeoInfo']['CountyName'],
                    'location_town': station['GeoInfo']['TownName'],
                    'observed_time': station['ObsTime']['DateTime']
                }
                
                # 提取氣象要素
                for element in station['WeatherElement']:
                    element_name = element['ElementName']
                    element_value = element.get('ElementValue', '')
                    
                    if element_name == 'AirTemperature':
                        station_info['temperature'] = float(element_value) if element_value else None
                    elif element_name == 'AirTemperature_QC':
                        station_info['temperature_quality'] = element_value
                    elif element_name == 'RelativeHumidity':
                        station_info['humidity'] = float(element_value) if element_value else None
                    elif element_name == 'RelativeHumidity_QC':
                        station_info['humidity_quality'] = element_value
                
                temperature_data.append(station_info)
                
            except (KeyError, ValueError, TypeError) as e:
                print(f"處理氣象站 {station.get('StationID', 'unknown')} 資料時發生錯誤: {e}")
                continue
        
        df = pd.DataFrame(temperature_data)
        return df
    
    def save_data(self, df, filename=None):
        """
        儲存氣溫資料到檔案
        
        Args:
            df (pd.DataFrame): 氣溫資料
            filename (str, optional): 檔案名稱，預設使用時間戳記
        """
        if df is None or df.empty:
            print("沒有資料可儲存")
            return
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"temperature_data_{timestamp}.csv"
        
        output_path = os.path.join("..", "output", filename)
        
        try:
            df.to_csv(output_path, index=False, encoding='utf-8-sig')
            print(f"資料已儲存至: {output_path}")
            
            # 同時儲存為JSON格式
            json_path = output_path.replace('.csv', '.json')
            df.to_json(json_path, orient='records', force_ascii=False, indent=2)
            print(f"JSON格式資料已儲存至: {json_path}")
            
        except Exception as e:
            print(f"儲存資料時發生錯誤: {e}")
    
    def get_temperature_summary(self, df):
        """
        獲取氣溫統計摘要
        
        Args:
            df (pd.DataFrame): 氣溫資料
        
        Returns:
            dict: 統計摘要
        """
        if df is None or df.empty or 'temperature' not in df.columns:
            return None
        
        valid_temps = df['temperature'].dropna()
        
        if valid_temps.empty:
            print("沒有有效的氣溫資料")
            return None
        
        summary = {
            'total_stations': len(df),
            'valid_temperature_stations': len(valid_temps),
            'highest_temp': valid_temps.max(),
            'lowest_temp': valid_temps.min(),
            'avg_temp': valid_temps.mean(),
            'highest_temp_station': df.loc[valid_temps.idxmax(), 'station_name'],
            'lowest_temp_station': df.loc[valid_temps.idxmin(), 'station_name']
        }
        
        return summary

def main():
    """主程式"""
    print("=== 中央氣象署氣象站資料獲取程式 ===")
    
    try:
        # 初始化API客戶端
        api = CWAWeatherAPI()
        
        # 獲取全台氣象資料
        weather_data = api.fetch_weather_data()
        
        if weather_data:
            # 提取氣溫資料
            temp_df = api.extract_temperature_data(weather_data)
            
            if temp_df is not None and not temp_df.empty:
                print(f"\n成功處理 {len(temp_df)} 個氣象站資料")
                
                # 顯示前5筆資料
                print("\n前5筆氣象站資料:")
                print(temp_df[['station_name', 'location_county', 'temperature', 'humidity']].head())
                
                # 獲取統計摘要
                summary = api.get_temperature_summary(temp_df)
                if summary:
                    print(f"\n=== 氣溫統計摘要 ===")
                    print(f"總氣象站數: {summary['total_stations']}")
                    print(f"有效氣溫資料站數: {summary['valid_temperature_stations']}")
                    print(f"最高氣溫: {summary['highest_temp']}°C ({summary['highest_temp_station']})")
                    print(f"最低氣溫: {summary['lowest_temp']}°C ({summary['lowest_temp_station']})")
                    print(f"平均氣溫: {summary['avg_temp']:.2f}°C")
                
                # 儲存資料
                api.save_data(temp_df)
                
            else:
                print("沒有提取到有效的氣溫資料")
        
    except Exception as e:
        print(f"程式執行錯誤: {e}")

if __name__ == "__main__":
    main()
