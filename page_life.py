import tkinter as tk
import requests
import feedparser
import psutil
import subprocess

def get_frame(parent):
    """メイン画面から呼び出され、生活情報ページの部品一式を返す関数"""
    frame = tk.Frame(parent, bg='black')

    # 見出し
    tk.Label(frame, text="【 天気・ニュース・システム 】", font=('Helvetica', 36, 'bold'), fg='white', bg='black').pack(pady=10)

    # 天気表示用のラベル
    weather_label = tk.Label(frame, font=('Helvetica', 30), fg='white', bg='black', justify='center')
    weather_label.pack(pady=30)

    # ニュース表示用のラベル（wraplength=1500 を追加）
    news_label = tk.Label(frame, font=('Helvetica', 24), fg='white', bg='black', justify='left', wraplength=1500)
    news_label.pack(pady=30)

    # ラズパイの状態（温度・メモリ）を表示するラベル
    pi_label = tk.Label(frame, font=('Helvetica', 24, 'bold'), bg='black')
    pi_label.pack(pady=30)

    def update_weather():
        """無料の天気API(Open-Meteo)から所沢市の天気を取得する関数"""
        try:
            url = "https://api.open-meteo.com/v1/forecast?latitude=35.799&longitude=139.468&daily=weathercode,temperature_2m_max,temperature_2m_min&timezone=Asia/Tokyo"
            daily = requests.get(url, timeout=5).json()["daily"]
            def icon(c): return "☀️ 晴れ" if c==0 else "⛅ 曇り" if c in [1,2,3] else "🌧️ 雨" if c in [51,53,55,61,63,65] else "❄️ 雪" if c in [71,73,75] else "🌫️"
            
            text = (f"所沢市の天気\n\n"
                    f"今日: {icon(daily['weathercode'][0])} (最高 {daily['temperature_2m_max'][0]}℃ / 最低 {daily['temperature_2m_min'][0]}℃)    "
                    f"明日: {icon(daily['weathercode'][1])} (最高 {daily['temperature_2m_max'][1]}℃ / 最低 {daily['temperature_2m_min'][1]}℃)")
            weather_label.config(text=text)
        except:
            weather_label.config(text="天気データ取得エラー")
        frame.after(1800000, update_weather)

    def update_news():
        """YahooニュースのRSSから最新ニュースの見出しを取得する関数"""
        try:
            # 取得に失敗しにくい安定したYahoo!ニュースのURLに変更
            urls = [
                "https://news.yahoo.co.jp/rss/topics/top-picks.xml",   # 主要ニュース
                "https://news.yahoo.co.jp/rss/categories/business.xml" # 経済ニュース
            ]
            hl = []
            
            for url in urls:
                for entry in feedparser.parse(url).entries[:2]:
                    hl.append(entry.title)
            
            # もし何らかの理由で1件も取れなかった場合の処理を追加
            if len(hl) == 0:
                news_label.config(text="【最新ニュース】\n\n現在ニュースはありません")
            else:
                news_label.config(text="【最新ニュース】\n\n" + "\n".join([f"・{h}" for h in hl[:3]]))
        except:
            news_label.config(text="ニュース取得エラー")
            
        frame.after(1800000, update_news)

    def update_pi():
        """ラズパイのCPU温度とメモリ使用率を取得して表示する関数"""
        try: 
            temp_str = subprocess.check_output(["vcgencmd", "measure_temp"]).decode()
            temp = float(temp_str.replace("temp=","").replace("'C\n","").replace("'C",""))
            t_color = "#FF4444" if temp >= 60 else "#FFCC00" if temp >= 45 else "#44FF44"
        except:
            temp, t_color = None, "gray"
        
        mem = psutil.virtual_memory()
        m_color = "#FF4444" if mem.percent >= 80 else "#FFCC00" if mem.percent >= 60 else "#44FF44"

        temp_disp = f"{temp}℃" if temp else "--℃ (PC検証中)"
        pi_label.config(text=f"システム状態: CPU {temp_disp}  /  メモリ使用率 {mem.percent:.0f}%", fg=m_color)
        frame.after(30000, update_pi)

    update_weather()
    update_news()
    update_pi()
    
    return frame