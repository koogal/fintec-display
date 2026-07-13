from flask import Flask, render_template, jsonify
from datetime import datetime
import yfinance as yf
import requests
import feedparser
import psutil
import subprocess
import glob

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

# --- 1. 背景画像のリストを渡すAPI ---
@app.route('/api/images')
def get_images():
    # static/images フォルダ内の jpg と png を探す
    files = glob.glob("static/images/*.jpg") + glob.glob("static/images/*.png")
    # Webで使えるパスの形式（/static/images/...）に変換
    paths = ["/" + f.replace("\\", "/") for f in files]
    return jsonify(paths)

# --- 2. 金融データを渡すAPI ---
@app.route('/api/finance')
def get_finance():
    tickers = {"^N225": "日経平均", "^GSPC": "S&P 500", "3088.T": "マツキヨ", "4755.T": "楽天", "9432.T": "NTT", "9434.T": "ソフトバンク"}
    stocks = []
    
    for code, name in tickers.items():
        try:
            hist = yf.Ticker(code).history(period="5d")['Close'].dropna()
            if len(hist) >= 3:
                stocks.append({
                    "name": name,
                    "today": f"{hist.iloc[-1]:,.2f}",
                    "prev1": f"{hist.iloc[-2]:,.2f}",
                    "prev2": f"{hist.iloc[-3]:,.2f}"
                })
            else:
                stocks.append({"name": name, "today": "-", "prev1": "-", "prev2": "-"})
        except:
            stocks.append({"name": name, "today": "エラー", "prev1": "-", "prev2": "-"})
            
    try:
        usd = yf.Ticker("JPY=X").history(period="5d")['Close'].dropna().iloc[-1]
        eur = yf.Ticker("EURJPY=X").history(period="5d")['Close'].dropna().iloc[-1]
        fx = f"USD/JPY: {usd:,.2f} 円 | EUR/JPY: {eur:,.2f} 円"
    except:
        fx = "為替データ取得エラー"
        
    return jsonify({"stocks": stocks, "fx": fx})

# --- 3. 生活情報（天気・ニュース・システム）を渡すAPI ---
@app.route('/api/life')
def get_life():
    # 天気
    try:
        url = "https://api.open-meteo.com/v1/forecast?latitude=35.799&longitude=139.468&daily=weathercode,temperature_2m_max,temperature_2m_min&timezone=Asia/Tokyo"
        daily = requests.get(url, timeout=5).json()["daily"]
        def icon(c): return "☀️ 晴れ" if c==0 else "⛅ 曇り" if c in [1,2,3] else "🌧️ 雨" if c in [51,53,55,61,63,65] else "❄️ 雪" if c in [71,73,75] else "🌫️"
        weather = (
            f"【今日】 {icon(daily['weathercode'][0])} (最高 {daily['temperature_2m_max'][0]}℃ / 最低 {daily['temperature_2m_min'][0]}℃)<br>"
            f"【明日】 {icon(daily['weathercode'][1])} (最高 {daily['temperature_2m_max'][1]}℃ / 最低 {daily['temperature_2m_min'][1]}℃)"
        )
    except:
        weather = "天気データ取得エラー"

    # ニュース
    try:
        urls = ["https://news.yahoo.co.jp/rss/topics/top-picks.xml", "https://news.yahoo.co.jp/rss/categories/business.xml"]
        hl = []
        for url in urls:
            for entry in feedparser.parse(url).entries[:2]:
                hl.append(entry.title)
        news = hl[:3] if hl else ["現在ニュースはありません"]
    except:
        news = ["ニュース取得エラー"]
        
    # システム
    try:
        # Docker内からでもアクセスできるLinuxの温度ファイルから読み込む
        with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
            temp = float(f.read().strip()) / 1000.0
    except:
        temp = None
        
    mem = psutil.virtual_memory().percent
    system = {"temp": temp, "mem": mem}
    
    return jsonify({"weather": weather, "news": news, "system": system})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)