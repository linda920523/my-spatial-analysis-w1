#!/usr/bin/env python3
"""
測試所有安裝的套件是否正常工作
"""

def test_packages():
    """測試各個套件"""
    packages = {
        'requests': 'HTTP請求庫',
        'python_dotenv': '環境變數管理',
        'pandas': '資料處理庫',
        'matplotlib': '圖表繪製庫',
        'folium': '互動式地圖庫',
        'geopandas': '空間資料處理庫'
    }
    
    results = {}
    
    # 測試 requests
    try:
        import requests
        response = requests.get('https://httpbin.org/get', timeout=5)
        results['requests'] = '✅ 正常'
    except Exception as e:
        results['requests'] = f'❌ 錯誤: {e}'
    
    # 測試 python_dotenv
    try:
        from dotenv import load_dotenv
        results['python_dotenv'] = '✅ 正常'
    except Exception as e:
        results['python_dotenv'] = f'❌ 錯誤: {e}'
    
    # 測試 pandas
    try:
        import pandas as pd
        df = pd.DataFrame({'A': [1, 2, 3], 'B': [4, 5, 6]})
        results['pandas'] = '✅ 正常'
    except Exception as e:
        results['pandas'] = f'❌ 錯誤: {e}'
    
    # 測試 matplotlib
    try:
        import matplotlib.pyplot as plt
        import matplotlib
        matplotlib.use('Agg')  # 使用非互動式後端
        fig, ax = plt.subplots()
        ax.plot([1, 2, 3], [1, 4, 2])
        plt.close(fig)
        results['matplotlib'] = '✅ 正常'
    except Exception as e:
        results['matplotlib'] = f'❌ 錯誤: {e}'
    
    # 測試 folium
    try:
        import folium
        m = folium.Map(location=[25.0330, 121.5654], zoom_start=12)
        results['folium'] = '✅ 正常'
    except Exception as e:
        results['folium'] = f'❌ 錯誤: {e}'
    
    # 測試 geopandas
    try:
        import geopandas as gpd
        from shapely.geometry import Point
        points = gpd.GeoDataFrame([Point(0, 0), Point(1, 1)], columns=['geometry'])
        results['geopandas'] = '✅ 正常'
    except Exception as e:
        results['geopandas'] = f'❌ 錯誤: {e}'
    
    # 顯示結果
    print("=== 套件安裝測試結果 ===")
    for package, description in packages.items():
        status = results.get(package, '未測試')
        success = '[成功]' if '✅' in status else '[失敗]'
        print(f"{package:<15} - {description:<20} {success}")
    
    # 統計
    success_count = sum(1 for r in results.values() if '✅' in r)
    total_count = len(packages)
    print(f"\n總計: {success_count}/{total_count} 個套件正常工作")
    
    return results

if __name__ == "__main__":
    test_packages()
