from flask import Flask, request, jsonify, render_template_string
import yt_dlp
import os

app = Flask(__name__)

HTML_LAYOUT = '''
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Music Hub | 𝕬𝖑-𝖖𝖆𝖎𝖉</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <style>
        /* خلفية متحركة احترافية */
        body {
            margin: 0; padding: 20px; font-family: 'Cairo', sans-serif;
            background: linear-gradient(-45deg, #0f0f0f, #1a1a1a, #001a00, #0f0f0f);
            background-size: 400% 400%;
            animation: gradient 15s ease infinite;
            color: white; overflow-x: hidden;
        }
        @keyframes gradient { 0% {background-position: 0% 50%;} 50% {background-position: 100% 50%;} 100% {background-position: 0% 50%;} }

        .header h1 { font-size: 30px; text-shadow: 0 0 15px #1db954; margin-bottom: 5px; }
        .dev-badge { font-size: 22px; color: #1db954; font-weight: bold; letter-spacing: 2px; text-transform: uppercase; border: 1px solid #1db954; padding: 5px 15px; border-radius: 50px; display: inline-block; margin-bottom: 20px; }

        .search-container { position: relative; max-width: 600px; margin: 30px auto; }
        .search-box { background: rgba(255,255,255,0.1); backdrop-filter: blur(10px); padding: 10px 20px; border-radius: 50px; display: flex; align-items: center; border: 1px solid rgba(255,255,255,0.2); transition: 0.3s; }
        .search-box:focus-within { border-color: #1db954; box-shadow: 0 0 15px rgba(29, 185, 84, 0.3); }
        input { flex: 1; background: transparent; border: none; color: white; padding: 12px; outline: none; font-size: 16px; }
        .mic-btn { color: #1db954; font-size: 20px; cursor: pointer; margin-left: 15px; transition: 0.3s; }
        .mic-btn:hover { transform: scale(1.2); color: #ff0000; }

        .section-title { text-align: right; display: flex; justify-content: space-between; align-items: center; padding: 0 10px; margin-top: 40px; }
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 15px; margin-top: 20px; }
        .card { background: rgba(255,255,255,0.05); border-radius: 15px; padding: 10px; transition: 0.4s; position: relative; overflow: hidden; }
        .card:hover { transform: translateY(-10px) scale(1.05); background: rgba(255,255,255,0.15); box-shadow: 0 10px 20px rgba(0,0,0,0.5); }
        .card img { width: 100%; border-radius: 10px; }
        .card h4 { font-size: 13px; margin: 10px 0; height: 32px; overflow: hidden; color: #eee; }
        .play-btn { background: #1db954; border-radius: 50%; width: 40px; height: 40px; display: flex; align-items: center; justify-content: center; position: absolute; bottom: 50px; left: 15px; opacity: 0; transition: 0.3s; }
        .card:hover .play-btn { opacity: 1; }

        footer { margin-top: 100px; padding: 30px; border-top: 1px dashed #333; }
        .signature { font-size: 18px; font-family: 'Courier New', monospace; color: #1db954; animation: pulse 2s infinite; }
        @keyframes pulse { 0% {opacity: 0.5;} 50% {opacity: 1;} 100% {opacity: 0.5;} }
    </style>
</head>
<body>
    <div class="header">
        <div class="dev-badge">𝕬𝖑-𝖖𝖆𝖎𝖉 𝖇𝖘𝖒𝖙𝖞</div>
        <h1>مـوسـيـقـى الـقـائـد 🎵</h1>
    </div>

    <div class="search-container">
        <div class="search-box">
            <input type="text" id="q" placeholder="ابحث باسم الأغنية أو الفنان...">
            <i class="fas fa-microphone mic-btn" onclick="startVoice()"></i>
            <button onclick="search()" style="background:transparent; border:none; cursor:pointer;"><i class="fas fa-search" style="color:#1db954; font-size:20px;"></i></button>
        </div>
    </div>

    <div class="section-title">
        <h3>🔥 تـرينـد الـيوم</h3>
        <a href="#" style="color:#1db954; text-decoration:none;">عرض الـكـل</a>
    </div>
    <div class="grid" id="trending">جاري جلب أحدث المقترحات...</div>

    <div class="section-title" id="search-head" style="display:none;">
        <h3>🔍 نـتـائـج الـبـحث</h3>
    </div>
    <div class="grid" id="results"></div>

    <footer>
        <p>جـميع الـحقوق مـحفوظة للمـطور</p>
        <div class="signature">-- الـقـائد بـصمـتـي 𝕭𝖘𝖒𝖙𝖞 --</div>
    </footer>

    <script>
        // البحث الصوتي الذكي
        function startVoice() {
            const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
            recognition.lang = 'ar-SA';
            recognition.onresult = (event) => {
                const text = event.results[0][0].transcript;
                document.getElementById('q').value = text;
                search();
            };
            recognition.start();
        }

        function loadTrends() {
            fetch('/api/search?name=أحدث المهرجانات والأغاني العربية 2026')
            .then(r => r.json()).then(data => {
                let h = '';
                data.forEach(i => {
                    h += `<div class="card"><img src="${i.thumbnail}"><div class="play-btn"><i class="fas fa-play"></i></div><h4>${i.title}</h4><a href="${i.url}" target="_blank" style="color:#1db954; text-decoration:none; font-size:12px;">تـحميل MP3</a></div>`;
                });
                document.getElementById('trending').innerHTML = h;
            });
        }
        window.onload = loadTrends;

        function search() {
            let q = document.getElementById('q').value;
            let res = document.getElementById('results');
            document.getElementById('search-head').style.display = 'flex';
            res.innerHTML = '<p>جاري البحث في سـيرفرات الـقائد...</p>';
            fetch('/api/search?name=' + q)
            .then(r => r.json()).then(data => {
                let h = '';
                data.forEach(i => {
                    h += `<div class="card"><img src="${i.thumbnail}"><h4>${i.title}</h4><a href="${i.url}" target="_blank" style="color:#1db954; text-decoration:none;">اسـتماع</a></div>`;
                });
                res.innerHTML = h;
            });
        }
    </script>
</body>
</html>
'''

@app.route('/')
def index(): return render_template_string(HTML_LAYOUT)

@app.route('/api/search')
def api_search():
    name = request.args.get('name')
    ydl_opts = {'format': 'bestaudio/best', 'quiet': True, 'default_search': 'ytsearch10'}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(name, download=False)
            return jsonify([{'title': e['title'], 'url': e['webpage_url'], 'thumbnail': e.get('thumbnail')} for e in info['entries']])
        except: return jsonify([])

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)

