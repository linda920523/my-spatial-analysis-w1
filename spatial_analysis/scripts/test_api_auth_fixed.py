#!/usr/bin/env python3
"""
測試CWA API不同的認證方式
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

def test_api_authentication():
    """測試不同的API認證方式"""
    api_key = os.getenv('CWA_API_KEY')
    base_url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore"
    dataset_id = "O-A0003-001"
    
    print(f"API金鑰: {api_key}")
    print(f"金鑰長度: {len(api_key) if api_key else 0}")
    
    # 測試不同的認證方式
    auth_methods = [
        {
            "name": "Authorization Header (CWA-API-Key)",
            "headers": {
                "Authorization": f"CWA-API-Key {api_key}",
                "Content-Type": "application/json"
            }
        },
        {
            "name": "Authorization Header (Bearer)",
            "headers": {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
        },
        {
            "name": "API Key Header",
            "headers": {
                "API-Key": api_key,
                "Content-Type": "application/json"
            }
        },
        {
            "name": "X-API-Key Header",
            "headers": {
                "X-API-Key": api_key,
                "Content-Type": "application/json"
            }
        }
    ]
    
    url = f"{base_url}/{dataset_id}"
    
    for method in auth_methods:
        print(f"\n=== 測試: {method['name']} ===")
        try:
            response = requests.get(url, headers=method['headers'], timeout=30, verify=False)
            print(f"狀態碼: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success") == "true":
                    print(f"[成功] 獲取 {len(data['records']['Station'])} 個氣象站資料")
                    return data
                else:
                    print(f"[失敗] API回應失敗: {data.get('message', '未知錯誤')}")
            else:
                print(f"[失敗] HTTP錯誤: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"錯誤訊息: {error_data}")
                except:
                    print(f"回應內容: {response.text[:200]}")
                    
        except Exception as e:
            print(f"[失敗] 請求錯誤: {e}")
    
    # 測試不使用認證
    print(f"\n=== 測試: 無認證 ===")
    try:
        response = requests.get(url, timeout=30, verify=False)
        print(f"狀態碼: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"[成功] 無認證成功! 獲取 {len(data['records']['Station'])} 個氣象站資料")
            return data
        else:
            print(f"[失敗] 無認證失敗: {response.status_code}")
    except Exception as e:
        print(f"[失敗] 無認證請求錯誤: {e}")
    
    return None

def test_with_api_key_parameter():
    """測試使用API金鑰作為參數"""
    api_key = os.getenv('CWA_API_KEY')
    base_url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore"
    dataset_id = "O-A0003-001"
    
    print(f"\n=== 測試: API Key as Parameter ===")
    
    # 測試不同的參數名稱
    param_names = ["api_key", "apiKey", "API-Key", "Authorization"]
    
    for param_name in param_names:
        print(f"\n測試參數: {param_name}")
        try:
            params = {param_name: api_key}
            response = requests.get(f"{base_url}/{dataset_id}", params=params, timeout=30, verify=False)
            print(f"狀態碼: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success") == "true":
                    print(f"[成功] 獲取 {len(data['records']['Station'])} 個氣象站資料")
                    return data
                else:
                    print(f"[失敗] API回應失敗: {data.get('message', '未知錯誤')}")
            else:
                print(f"[失敗] HTTP錯誤: {response.status_code}")
                
        except Exception as e:
            print(f"[失敗] 請求錯誤: {e}")

if __name__ == "__main__":
    print("=== CWA API 認證測試 ===")
    
    result = test_api_authentication()
    if not result:
        test_with_api_key_parameter()
    
    print("\n=== 測試完成 ===")
