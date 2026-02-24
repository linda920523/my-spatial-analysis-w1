#!/usr/bin/env python3
"""
中央氣象署(CWA)自動氣象站觀測API串接腳本 (修正版)
API代碼: O-A0003-001
獲取全台及時氣溫數據
"""

import os
import requests
import json
import csv
import urllib3
from datetime import datetime
from dotenv import load_dotenv

# 禁用SSL警告（僅用於開發測試）
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 載入環境變數
load_dotenv()

class CWAWeatherAPI:
    def __init__(self):
        self.api_key = os.getenv('CWA_API_KEY')
        self.base_url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore"
        self.dataset_id = "O-A0003-001"  # 自動氣象站觀測資料
        
        if not self.api_key:
            print("請在 .env 檔案中設定 CWA_API_KEY")
            print("範例: CWA_API_KEY=your_api_key_here")
            return
        
        print(f"API金鑰已載入: {self.api_key[:8]}...")
    
    def fetch_weather_data(self, location_name=None):
        """
        獲取氣象站觀測資料
        
        Args:
            location_name (str, optional): 特定地點名稱，如 '台北'、'高雄' 等
        
        Returns:
            dict: API回應資料
        """
        url = f"{self.base_url}/{self.dataset_id}"
        
        # 使用URL參數傳遞API金鑰
        params = {
            "Authorization": self.api_key
        }
        
        if location_name:
            params["locationName"] = location_name
        
        try:
            print(f"正在獲取氣象資料...")
            response = requests.get(url, params=params, timeout=30, verify=False)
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
            list: 包含氣溫資料的字典列表
        """
        if not weather_data:
            return None
        
        stations = weather_data['records']['Station']
        temperature_data = []
        
        for station in stations:
            try:
                # 提取基本資訊
                station_info = {
                    'station_id': station.get('StationId', ''),  # 注意是StationId不是StationID
                    'station_name': station.get('StationName', ''),
                    'latitude': None,
                    'longitude': None,
                    'location_county': station['GeoInfo'].get('CountyName', ''),
                    'location_town': station['GeoInfo'].get('TownName', ''),
                    'observed_time': station['ObsTime'].get('DateTime', ''),
                    'temperature': None,
                    'humidity': None
                }
                
                # 提取座標資訊
                coordinates = station['GeoInfo'].get('Coordinates', [])
                if isinstance(coordinates, list) and len(coordinates) > 0:
                    coord = coordinates[0]
                    station_info['latitude'] = float(coord.get('StationLatitude', 0))
                    station_info['longitude'] = float(coord.get('StationLongitude', 0))
                
                # 提取氣象要素
                weather_elements = station['WeatherElement']
                if isinstance(weather_elements, dict):
                    for element_name, element_value in weather_elements.items():
                        if element_name == 'AirTemperature' and element_value:
                            try:
                                station_info['temperature'] = float(element_value)
                            except (ValueError, TypeError):
                                pass
                        elif element_name == 'RelativeHumidity' and element_value:
                            try:
                                station_info['humidity'] = float(element_value)
                            except (ValueError, TypeError):
                                pass
                
                temperature_data.append(station_info)
                
            except (KeyError, ValueError, TypeError) as e:
                print(f"處理氣象站 {station.get('StationId', 'unknown')} 資料時發生錯誤: {e}")
                continue
        
        return temperature_data
    
    def save_data(self, data, filename=None):
        """
        儲存氣溫資料到檔案
        
        Args:
            data (list): 氣溫資料列表
            filename (str, optional): 檔案名稱，預設使用時間戳記
        """
        if not data:
            print("沒有資料可儲存")
            return
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"temperature_data_{timestamp}"
        
        # 確保output目錄存在
        output_dir = os.path.join(".", "output")
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 儲存CSV格式
        csv_path = os.path.join(output_dir, f"{filename}.csv")
        try:
            with open(csv_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                if data:
                    fieldnames = data[0].keys()
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(data)
            print(f"CSV資料已儲存至: {csv_path}")
        except Exception as e:
            print(f"儲存CSV資料時發生錯誤: {e}")
        
        # 儲存JSON格式
        json_path = os.path.join(output_dir, f"{filename}.json")
        try:
            with open(json_path, 'w', encoding='utf-8') as jsonfile:
                json.dump(data, jsonfile, ensure_ascii=False, indent=2)
            print(f"JSON資料已儲存至: {json_path}")
        except Exception as e:
            print(f"儲存JSON資料時發生錯誤: {e}")
    
    def get_temperature_summary(self, data):
        """
        獲取氣溫統計摘要
        
        Args:
            data (list): 氣溫資料列表
        
        Returns:
            dict: 統計摘要
        """
        if not data:
            return None
        
        valid_temps = [item['temperature'] for item in data if item.get('temperature') is not None]
        
        if not valid_temps:
            print("沒有有效的氣溫資料")
            return None
        
        summary = {
            'total_stations': len(data),
            'valid_temperature_stations': len(valid_temps),
            'highest_temp': max(valid_temps),
            'lowest_temp': min(valid_temps),
            'avg_temp': sum(valid_temps) / len(valid_temps),
            'highest_temp_station': '',
            'lowest_temp_station': ''
        }
        
        # 找出最高溫和最低溫的氣象站
        for item in data:
            if item.get('temperature') == summary['highest_temp']:
                summary['highest_temp_station'] = item['station_name']
                break
        for item in data:
            if item.get('temperature') == summary['lowest_temp']:
                summary['lowest_temp_station'] = item['station_name']
                break
        
        return summary

def main():
    """主程式"""
    print("=== 中央氣象署氣象站資料獲取程式 (修正版) ===")
    
    try:
        # 初始化API客戶端
        api = CWAWeatherAPI()
        
        if not api.api_key:
            print("無法繼續執行，請先設定API金鑰")
            return
        
        # 獲取全台氣象資料
        weather_data = api.fetch_weather_data()
        
        if weather_data:
            # 提取氣溫資料
            temp_data = api.extract_temperature_data(weather_data)
            
            if temp_data:
                print(f"\n成功處理 {len(temp_data)} 個氣象站資料")
                
                # 顯示前5筆資料
                print("\n前5筆氣象站資料:")
                for i, item in enumerate(temp_data[:5]):
                    temp_str = f"{item['temperature']}°C" if item['temperature'] else "N/A"
                    humidity_str = f"{item['humidity']}%" if item['humidity'] else "N/A"
                    print(f"{i+1}. {item['station_name']} ({item['location_county']}) - "
                          f"氣溫: {temp_str}, 濕度: {humidity_str}")
                
                # 獲取統計摘要
                summary = api.get_temperature_summary(temp_data)
                if summary:
                    print(f"\n=== 氣溫統計摘要 ===")
                    print(f"總氣象站數: {summary['total_stations']}")
                    print(f"有效氣溫資料站數: {summary['valid_temperature_stations']}")
                    print(f"最高氣溫: {summary['highest_temp']}°C ({summary['highest_temp_station']})")
                    print(f"最低氣溫: {summary['lowest_temp']}°C ({summary['lowest_temp_station']})")
                    print(f"平均氣溫: {summary['avg_temp']:.2f}°C")
                
                # 儲存資料
                api.save_data(temp_data)
                
            else:
                print("沒有提取到有效的氣溫資料")
        
    except Exception as e:
        print(f"程式執行錯誤: {e}")

if __name__ == "__main__":
    main()
