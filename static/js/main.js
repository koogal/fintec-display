// static/js/main.js

// 画面のどこかをダブルクリックすると全画面表示になる機能
document.body.addEventListener('dblclick', () => {
    if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen();
    } else {
        if (document.exitFullscreen) {
            document.exitFullscreen();
        }
    }
});

// 1. 時計の更新（1秒ごと）
function updateTime() {
    const now = new Date();
    document.getElementById('clock').innerText = now.toLocaleTimeString('ja-JP', { hour12: false });
}
setInterval(updateTime, 1000);
updateTime(); // 起動時にすぐ時計を表示する

// 2. データの取得と反映
async function fetchFinance() {
    try {
        const res = await fetch('/api/finance');
        const data = await res.json();
        
        let html = "";
        data.stocks.forEach(s => {
            html += `<div><strong>${s.name}</strong><br>今日: ${s.today}<br>前日: ${s.prev1}<br>前々: ${s.prev2}</div>`;
        });
        document.getElementById('stock-container').innerHTML = html;
        document.getElementById('fx-container').innerText = data.fx;
    } catch(e) { console.error(e); }
}

async function fetchLife() {
    try {
        const res = await fetch('/api/life');
        const data = await res.json();
        
        document.getElementById('weather-container').innerHTML = data.weather;
        document.getElementById('news-container').innerHTML = data.news.map(n => `<li>${n}</li>`).join("");
        
        let tempText = data.system.temp ? `${data.system.temp}℃` : "--℃ (PC検証中)";
        let memColor = data.system.mem >= 80 ? 'sys-danger' : (data.system.mem >= 60 ? 'sys-warn' : '');
        document.getElementById('sys-container').innerHTML = `システム状態: CPU ${tempText} / メモリ使用率 <span class="${memColor}">${data.system.mem}%</span>`;
    } catch(e) { console.error(e); }
}

// 初回データ取得と、10分ごとの定期更新
fetchFinance(); fetchLife();
setInterval(fetchFinance, 600000);
setInterval(fetchLife, 600000);

// 3. 背景とページを【同時に】切り替える設定（15秒ごと）
let bgImages = [];
let bgIndex = 0;
let isFinancePage = true;

async function initDashboard() {
    const res = await fetch('/api/images');
    bgImages = await res.json();
    if(bgImages.length > 0) {
        document.body.style.backgroundImage = `url('${bgImages[0]}')`;
    }

    setInterval(() => {
        // ① ページの切り替え
        if (isFinancePage) {
            document.getElementById('page-finance').classList.remove('active');
            document.getElementById('page-life').classList.add('active');
        } else {
            document.getElementById('page-life').classList.remove('active');
            document.getElementById('page-finance').classList.add('active');
        }
        isFinancePage = !isFinancePage;

        // ② 背景画像の切り替え
        if(bgImages.length > 0) {
            bgIndex = (bgIndex + 1) % bgImages.length;
            document.body.style.backgroundImage = `url('${bgImages[bgIndex]}')`;
        }
    }, 30000);
}

initDashboard();