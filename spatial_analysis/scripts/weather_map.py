#!/usr/bin/env python3
"""
使用folium製作氣象站互動式地圖
根據氣溫進行分色顯示
"""

import os
import json
import pandas as pd
import folium
from folium.plugins import HeatMap
import branca.colormap as cm
from datetime import datetime

def load_weather_data():
    """載入氣象資料"""
    # 找到最新的JSON檔案
    output_dir = os.path.join(".", "output")
    json_files = [f for f in os.listdir(output_dir) if f.startswith('temperature_data_') and f.endswith('.json')]
    
    if not json_files:
        print("找不到氣象資料檔案，請先執行 cwa_weather_fixed.py")
        return None
    
    # 使用最新的檔案
    latest_file = sorted(json_files)[-1]
    file_path = os.path.join(output_dir, latest_file)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 轉換為pandas DataFrame
        df = pd.DataFrame(data)
        
        # 過濾掉無效的氣溫資料
        df = df[df['temperature'].notna()]
        df = df[df['temperature'] > -50]  # 過濾掉異常低溫
        
        print(f"載入 {len(df)} 個有效氣象站資料")
        return df
        
    except Exception as e:
        print(f"載入資料時發生錯誤: {e}")
        return None

def get_temperature_color(temp):
    """根據氣溫回傳對應顏色"""
    if temp < 20:
        return 'blue'  # 低溫：藍色
    elif 20 <= temp <= 28:
        return 'green'  # 適中：綠色
    else:
        return 'orange'  # 高溫：橘色

def create_weather_map(df):
    """建立氣象站地圖"""
    if df is None or df.empty:
        print("沒有資料可以製作地圖")
        return None
    
    # 計算地圖中心點（台灣中心）
    taiwan_center_lat = df['latitude'].mean()
    taiwan_center_lon = df['longitude'].mean()
    
    # 建立地圖
    m = folium.Map(
        location=[taiwan_center_lat, taiwan_center_lon],
        zoom_start=7,
        tiles='OpenStreetMap'
    )
    
    # 建立氣溫色階圖例
    colormap = cm.LinearColormap(
        colors=['blue', 'green', 'orange'],
        vmin=df['temperature'].min(),
        vmax=df['temperature'].max(),
        caption='氣溫 (°C)'
    )
    
    # 添加氣象站標記
    for idx, row in df.iterrows():
        try:
            temp = row['temperature']
            color = get_temperature_color(temp)
            
            # 建立彈出視窗內容
            popup_content = f"""
            <b>{row['station_name']}</b><br>
            <b>氣溫:</b> {temp:.1f}°C<br>
            <b>濕度:</b> {row['humidity']:.1f}%<br>
            <b>位置:</b> {row['location_county']}{row['location_town']}<br>
            <b>觀測時間:</b> {row['observed_time']}<br>
            <b>測站代碼:</b> {row['station_id']}
            """
            
            # 建立圓形標記
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=8,
                popup=folium.Popup(popup_content, max_width=300),
                tooltip=f"{row['station_name']}: {temp:.1f}°C",
                color=color,
                fill=True,
                fillColor=color,
                fillOpacity=0.7,
                weight=2
            ).add_to(m)
            
        except Exception as e:
            print(f"處理測站 {row.get('station_name', 'unknown')} 時發生錯誤: {e}")
            continue
    
    # 添加色階圖例
    colormap.add_to(m)
    
    # 添加圖層控制
    folium.TileLayer(
        tiles='Stamen Terrain',
        attr='Map tiles by Stamen Design, under CC BY 3.0.'
    ).add_to(m)
    folium.TileLayer(
        tiles='CartoDB positron',
        attr='© CartoDB'
    ).add_to(m)
    folium.LayerControl().add_to(m)
    
    # 添加全台灣氣象站統計資訊
    total_stations = len(df)
    avg_temp = df['temperature'].mean()
    max_temp = df['temperature'].max()
    min_temp = df['temperature'].min()
    
    stats_html = f"""
    <div style="position: fixed; 
                bottom: 50px; left: 50px; width: 250px; height: 120px; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px">
    <h4>氣象站統計資訊</h4>
    <b>總測站數:</b> {total_stations}<br>
    <b>平均氣溫:</b> {avg_temp:.1f}°C<br>
    <b>最高氣溫:</b> {max_temp:.1f}°C<br>
    <b>最低氣溫:</b> {min_temp:.1f}°C<br>
    </div>
    """
    
    m.get_root().html.add_child(folium.Element(stats_html))
    
    return m

def create_heatmap(df):
    """建立氣溫熱力圖"""
    if df is None or df.empty:
        return None
    
    # 計算地圖中心點
    taiwan_center_lat = df['latitude'].mean()
    taiwan_center_lon = df['longitude'].mean()
    
    # 建立地圖
    heat_map = folium.Map(
        location=[taiwan_center_lat, taiwan_center_lon],
        zoom_start=7,
        tiles='CartoDB positron'
    )
    
    # 準備熱力圖資料
    heat_data = [
        [row['latitude'], row['longitude'], row['temperature']]
        for idx, row in df.iterrows()
        if pd.notna(row['temperature'])
    ]
    
    # 添加熱力圖
    HeatMap(
        heat_data,
        min_opacity=0.4,
        radius=15,
        blur=10,
        gradient={
            0.0: 'blue',
            0.3: 'cyan',
            0.5: 'lime',
            0.7: 'yellow',
            1.0: 'red'
        }
    ).add_to(heat_map)
    
    return heat_map

def save_map(map_obj, filename):
    """儲存地圖"""
    if map_obj is None:
        print("沒有地圖可以儲存")
        return
    
    output_dir = os.path.join(".", "output")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    map_file = os.path.join(output_dir, f"{filename}_{timestamp}.html")
    
    try:
        map_obj.save(map_file)
        print(f"地圖已儲存至: {map_file}")
        return map_file
    except Exception as e:
        print(f"儲存地圖時發生錯誤: {e}")
        return None

def main():
    """主程式"""
    print("=== 氣象站互動式地圖製作 ===")
    
    # 載入氣象資料
    df = load_weather_data()
    
    if df is None:
        return
    
    # 顯示基本統計
    print(f"\n=== 資料統計 ===")
    print(f"有效測站數: {len(df)}")
    print(f"氣溫範圍: {df['temperature'].min():.1f}°C ~ {df['temperature'].max():.1f}°C")
    print(f"平均氣溫: {df['temperature'].mean():.1f}°C")
    
    # 顯示氣溫分色統計
    cold_stations = len(df[df['temperature'] < 20])
    normal_stations = len(df[(df['temperature'] >= 20) & (df['temperature'] <= 28)])
    hot_stations = len(df[df['temperature'] > 28])
    
    print(f"\n=== 氣溫分色統計 ===")
    print(f"低溫 (<20°C): {cold_stations} 站 (藍色)")
    print(f"適中 (20-28°C): {normal_stations} 站 (綠色)")
    print(f"高溫 (>28°C): {hot_stations} 站 (橘色)")
    
    # 建立主要地圖
    print(f"\n正在建立氣象站地圖...")
    weather_map = create_weather_map(df)
    
    # 建立熱力圖
    print(f"正在建立氣溫熱力圖...")
    heat_map = create_heatmap(df)
    
    # 儲存地圖
    if weather_map:
        save_map(weather_map, "weather_stations_map")
    
    if heat_map:
        save_map(heat_map, "temperature_heatmap")
    
    print(f"\n=== 地圖製作完成 ===")
    print("請在瀏覽器中開啟HTML檔案查看地圖")

if __name__ == "__main__":
    main()
