#!/usr/bin/env python3
"""
調試CWA API回應結構
"""

import os
import requests
import json
import urllib3
from dotenv import load_dotenv

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 載入環境變數
load_dotenv()

def debug_api_response():
    """調試API回應結構"""
    api_key = os.getenv('CWA_API_KEY')
    base_url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore"
    dataset_id = "O-A0003-001"
    
    url = f"{base_url}/{dataset_id}"
    params = {
        "Authorization": api_key
    }
    
    try:
        print("正在獲取API資料...")
        response = requests.get(url, params=params, timeout=30, verify=False)
        response.raise_for_status()
        
        data = response.json()
        
        print(f"API回應成功: {data.get('success')}")
        print(f"資料集ID: {data.get('result', {}).get('dataset')}")
        print(f"資源ID: {data.get('result', {}).get('resourceId')}")
        
        # 檢查records結構
        records = data.get('records', {})
        print(f"\nRecords類型: {type(records)}")
        print(f"Records鍵值: {list(records.keys()) if isinstance(records, dict) else 'Not a dict'}")
        
        # 檢查Station結構
        if 'Station' in records:
            stations = records['Station']
            print(f"\nStation類型: {type(stations)}")
            print(f"Station長度: {len(stations) if isinstance(stations, list) else 'Not a list'}")
            
            if isinstance(stations, list) and len(stations) > 0:
                print(f"\n第一個氣象站的鍵值: {list(stations[0].keys())}")
                
                # 檢查第一個氣象站的詳細結構
                first_station = stations[0]
                print(f"\n第一個氣象站資料:")
                print(f"  StationID: {first_station.get('StationID', 'N/A')}")
                
                if 'StationName' in first_station:
                    station_name = first_station['StationName']
                    print(f"  StationName類型: {type(station_name)}")
                    if isinstance(station_name, dict):
                        print(f"  StationName鍵值: {list(station_name.keys())}")
                        print(f"  StationName_Zh: {station_name.get('StationName_Zh', 'N/A')}")
                
                if 'GeoInfo' in first_station:
                    geo_info = first_station['GeoInfo']
                    print(f"  GeoInfo類型: {type(geo_info)}")
                    if isinstance(geo_info, dict):
                        print(f"  GeoInfo鍵值: {list(geo_info.keys())}")
                        if 'Coordinates' in geo_info:
                            coordinates = geo_info['Coordinates']
                            print(f"  Coordinates類型: {type(coordinates)}")
                            if isinstance(coordinates, dict) and 'Coordinate' in coordinates:
                                coordinate = coordinates['Coordinate']
                                print(f"  Coordinate類型: {type(coordinate)}")
                                if isinstance(coordinate, list) and len(coordinate) > 0:
                                    coord_data = coordinate[0]
                                    print(f"  第一個座標鍵值: {list(coord_data.keys())}")
                
                if 'WeatherElement' in first_station:
                    weather_elements = first_station['WeatherElement']
                    print(f"  WeatherElement類型: {type(weather_elements)}")
                    if isinstance(weather_elements, list):
                        print(f"  WeatherElement長度: {len(weather_elements)}")
                        for i, element in enumerate(weather_elements[:3]):  # 只顯示前3個
                            print(f"    Element {i+1}: {element.get('ElementName', 'N/A')} = {element.get('ElementValue', 'N/A')}")
                
                if 'ObsTime' in first_station:
                    obs_time = first_station['ObsTime']
                    print(f"  ObsTime類型: {type(obs_time)}")
                    if isinstance(obs_time, dict):
                        print(f"  ObsTime鍵值: {list(obs_time.keys())}")
                        print(f"  DateTime: {obs_time.get('DateTime', 'N/A')}")
        
        # 儲存完整的API回應供檢查
        output_path = os.path.join("..", "output", "api_response_debug.json")
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"\n完整API回應已儲存至: {output_path}")
        
    except Exception as e:
        print(f"錯誤: {e}")

if __name__ == "__main__":
    debug_api_response()
