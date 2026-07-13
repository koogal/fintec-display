import tkinter as tk
import yfinance as yf
from datetime import datetime

# --- データ更新用の関数 ---

def update_time():
    """1秒ごとに現在時刻を更新する関数"""
    current_time = datetime.now().strftime('%H:%M:%S')
    time_label.config(text=current_time)
    # 1000ミリ秒（1秒）後に再度この関数を呼び出す
    root.after(1000, update_time)

def update_stocks():
    """株価を取得して画面を更新する関数"""
    try:
        # 日経平均の取得（直近の終値を取得するため5日分のデータから最新を抽出）
        nikkei = yf.Ticker("^N225")
        nikkei_price = nikkei.history(period="5d")['Close'].iloc[-1]
        
        # S&P500の取得
        sp500 = yf.Ticker("^GSPC")
        sp500_price = sp500.history(period="5d")['Close'].iloc[-1]
        
        # 画面に表示するテキストを作成（カンマ区切り、小数第2位まで）
        stock_text = f"日経平均: {nikkei_price:,.2f} 円\n\nS&P 500: {sp500_price:,.2f} USD"
        stock_label.config(text=stock_text)
        
    except Exception as e:
        stock_label.config(text="株価データの取得エラー")

    # 600,000ミリ秒（10分）ごとに再度この関数を呼び出す
    root.after(600000, update_stocks)

def exit_app(event=None):
    """Escキーでアプリを終了する関数"""
    root.destroy()

# --- 画面（GUI）の構築 ---

# ウィンドウの作成
root = tk.Tk()
root.title("My Dashboard")

# 全画面表示の設定（黒背景）
root.attributes('-fullscreen', True)
root.configure(bg='black')

# Escキーを押した時に終了するように紐付け
root.bind("<Escape>", exit_app)

# --- 部品の配置 ---

# 時計表示用のラベル
time_label = tk.Label(
    root, 
    font=('Helvetica', 80, 'bold'), 
    fg='white', 
    bg='black'
)
time_label.pack(pady=50) # 上に50ピクセルの余白をあけて配置

# 株価表示用のラベル
stock_label = tk.Label(
    root, 
    font=('Helvetica', 40), 
    fg='#00FF00', # 株価っぽく少し明るい緑色に設定
    bg='black',
    justify='left' # 左揃え
)
stock_label.pack(pady=20)

# 終了方法の案内ラベル（画面下部）
exit_label = tk.Label(
    root,
    text="※終了するには Escキー を押してください",
    font=('Helvetica', 12),
    fg='gray',
    bg='black'
)
exit_label.pack(side='bottom', pady=20)

# --- 処理の開始 ---

# 初回の更新関数を呼び出す
update_time()
update_stocks()

# 画面を表示し続けるメインループ
root.mainloop()