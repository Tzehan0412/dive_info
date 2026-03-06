from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import requests 

app = Flask(__name__)
CORS(app) 
DIVING_SPOTS = {
    "小琉球": [ {"name": "花瓶岩", "lat":22.355546,"lon": 120.380827},
                {"name": "厚石群礁", "lat": 22.324166,"lon": 120.365427}, 
                {"name": "大福", "lat": 22.331214, "lon": 120.371945}, 
                {"name": "美人洞", "lat":22.353546,"lon": 120.367757} ], 
    "墾丁": [ {"name": "萬里桐", "lat": 21.948, "lon": 120.779}, 
           {"name": "砂島", "lat": 21.929, "lon": 120.817}, 
           {"name": "南灣", "lat": 21.959, "lon": 120.753} ], 
    "綠島": [ {"name": "大白沙", "lat": 22.661, "lon": 121.473}, 
           {"name": "石朗", "lat": 22.659, "lon": 121.478} ] } 
def find_spot(area, spot_name): 
    for s in DIVING_SPOTS.get(area, []): 
        if s["name"] == spot_name: 
            return s["lat"], s["lon"] 
        
def get_all_weather_api(lat, lon): 
# 天氣（風、溫度） 
    url_weather = ( f"https://api.open-meteo.com/v1/forecast?"
                    f"latitude={lat}&longitude={lon}"
                     "&hourly=wind_speed_10m,temperature_2m" 
                     "&timezone=Asia%2FTaipei" ) 
    # 海象（浪高） 
    url_marine = ( f"https://marine-api.open-meteo.com/v1/marine?"
                   f"latitude={lat}&longitude={lon}"
                     "&hourly=wave_height"
                     "&timezone=Asia%2FTaipei" )
    data_weather = requests.get(url_weather, timeout=10).json() 
    data_marine = requests.get(url_marine, timeout=10).json() 
    # 根據 hour_index 取指定時間的資料 
    all_wave = data_marine["hourly"]["wave_height"][:24] 
    all_wind = data_weather["hourly"]["wind_speed_10m"][:24] 
    all_temp = data_weather["hourly"]["temperature_2m"][:24] 
    all_time = data_marine["hourly"]["time"][:24] 
    return all_time, all_wave, all_wind, all_temp 

def best_times(all_wave,all_wind):
    best=[]
    for i in range(24):
        if all_wave[i] < 2 and all_wind[i] < 15:
            best.append(i)
    return best

def get_weather_api(lat, lon, hour_index): 
# 天氣（風、溫度） 
    url_weather = ( f"https://api.open-meteo.com/v1/forecast?"
                    f"latitude={lat}&longitude={lon}"
                     "&hourly=wind_speed_10m,temperature_2m" 
                     "&timezone=Asia%2FTaipei" ) 
    # 海象（浪高） 
    url_marine = ( f"https://marine-api.open-meteo.com/v1/marine?"
                   f"latitude={lat}&longitude={lon}"
                     "&hourly=wave_height"
                     "&timezone=Asia%2FTaipei" )
    data_weather = requests.get(url_weather, timeout=10).json() 
    data_marine = requests.get(url_marine, timeout=10).json() 
    # 根據 hour_index 取指定時間的資料 
    wave = data_marine["hourly"]["wave_height"][hour_index] 
    wind = data_weather["hourly"]["wind_speed_10m"][hour_index] 
    temp = data_weather["hourly"]["temperature_2m"][hour_index] 
    time = data_marine["hourly"]["time"][hour_index] 
    return time, wave, wind, temp 
@app.route("/") 
def index(): 
    hours = list(range(24)) # 0~23
    return render_template("index.html", areas=DIVING_SPOTS, hours=hours) 
@app.route("/api") 
def api(): 
    area = request.args.get("area") 
    spot = request.args.get("spot") 
    hour = request.args.get("hour", type=int) 
    lat,lon = find_spot(area,spot)

    all_time, all_wave, all_wind, all_temp = get_all_weather_api(lat, lon)

    best_list = best_times(all_wave,all_wind)

    time, wave, wind, temp = get_weather_api(lat, lon, hour) 

    suggestion = ( "✅ 非常適合潛水" if wave < 0.8 and wind < 6 
                  else "⚠️ 可潛但需注意浪況" if wave < 2 and wind < 15 
                  else "❌ 不建議潛水，風浪過大" ) 
    return jsonify({ 
        "spot": spot, 
        "time": time, 
        "wave_height": round(wave, 2), 
        "wind_speed": round(wind, 2), 
        "temperature": round(temp, 1), 
        "suggestion": suggestion ,
         "best_hours": best_list }) 

if __name__ == "__main__": 
    app.run(debug=True)
