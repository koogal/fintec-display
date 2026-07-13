# 1. ベースとなる軽量なPython環境（3.11）を取得
FROM python:3.11-slim

# 2. コンテナ内の作業場所を /app に設定
WORKDIR /app

# 3. まず部品リスト（requirements.txt）だけをコピー
COPY requirements.txt .

# 4. 部品リストを元にライブラリをインストール
RUN pip install --no-cache-dir -r requirements.txt

# 5. プログラム本体（app.py, static, templatesなど）をすべてコピー
COPY . .

# 6. Flaskが使用するポート（5000番）を開放
EXPOSE 5000

# 7. コンテナが起動した時に実行するコマンド
CMD ["python", "app.py"]