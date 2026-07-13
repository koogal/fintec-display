import tkinter as tk
import yfinance as yf

def get_frame(parent):
    """メイン画面から呼び出され、このページの部品一式を返す関数"""
    frame = tk.Frame(parent, bg='black') # このページの土台となるフレーム

    # 見出しラベル
    tk.Label(frame, text="【 金融・経済データ 】", font=('Helvetica', 36, 'bold'), fg='white', bg='black').pack(pady=10)

    # 株価を左右に分けて表示するための入れ物
    content_frame = tk.Frame(frame, bg='black')
    content_frame.pack(pady=20)

    # 左列用のラベル（緑色）
    left_label = tk.Label(content_frame, font=('Helvetica', 28), fg='#00FF00', bg='black', justify='left')
    left_label.pack(side='left', padx=60)

    # 右列用のラベル（緑色）
    right_label = tk.Label(content_frame, font=('Helvetica', 28), fg='#00FF00', bg='black', justify='left')
    right_label.pack(side='right', padx=60)
    
    # 為替表示用のラベル（白色、画面の下の方に配置）
    fx_label = tk.Label(frame, font=('Helvetica', 32), fg='white', bg='black', justify='center')
    fx_label.pack(pady=40)

    def update_data():
        """株価と為替のデータをインターネットから取得して表示する関数"""
        
        # --- 株価の更新 ---
        # 取得したい銘柄の記号と、画面に表示する名前のリスト
        tickers = {"^N225": "日経平均", "^GSPC": "S&P 500", "3088.T": "マツキヨ", "4755.T": "楽天", "9432.T": "NTT", "9434.T": "ソフトバンク"}
        left_lines, right_lines = [], [] # 左右に表示する文字を入れるための空リスト
        
        for i, (code, name) in enumerate(tickers.items()):
            try:
                # 過去5日分の終値を取得。.dropna()をつけることで、休場日や深夜でデータがない日(nan)を除外する
                hist = yf.Ticker(code).history(period="5d")['Close'].dropna()
                
                if len(hist) >= 3:
                    # 最新の日から順番に3日分取得する (-1が最新日、-2がその前日)
                    text = f"{name}\n  今日: {hist.iloc[-1]:,.2f}\n  前日: {hist.iloc[-2]:,.2f}\n  前々日: {hist.iloc[-3]:,.2f}\n"
                else:
                    text = f"{name}: データ不足\n"
            except:
                text = f"{name}: 取得エラー\n" # ネットが繋がらない時などのエラー回避
            
            # 6つの銘柄のうち、最初の3つを左列に、残りを右列に振り分ける
            if i < 3:
                left_lines.append(text)
            else:
                right_lines.append(text)
        
        # リストに溜めた文字を改行(\n)で繋いでラベルにセットする
        left_label.config(text="\n".join(left_lines))
        right_label.config(text="\n".join(right_lines))

        # --- 為替の更新 ---
        try:
            # 円相場(USD/JPYとEUR/JPY)の最新価格を取得
            usd = yf.Ticker("JPY=X").history(period="5d")['Close'].dropna().iloc[-1]
            eur = yf.Ticker("EURJPY=X").history(period="5d")['Close'].dropna().iloc[-1]
            fx_label.config(text=f"USD/JPY: {usd:,.2f} 円   |   EUR/JPY: {eur:,.2f} 円")
        except:
            fx_label.config(text="為替データ取得エラー")

        # 600,000ミリ秒（10分）ごとにデータを自動更新する
        frame.after(600000, update_data)

    update_data() # 最初に1回データを取得する
    return frame  # 完成したページをメイン画面に渡す