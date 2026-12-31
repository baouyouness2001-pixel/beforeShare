#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
📥 حَمِّل أي فيديو — تطبيق صغير باش تحمل الفيديوهات من أي موقع
(YouTube, TikTok, Instagram, Facebook, X و مئات المواقع الأخرى)

طريقة الخدمة:
    1) ركّب الأداة:      pip install yt-dlp
    2) خدم التطبيق:      python app.py
    3) حّل المتصفح ف:    http://localhost:8721

الفيديوهات كيتزادو ف فولدر Downloads ديال الجهاز.
بغيتي تبده؟ بدّل DOWNLOAD_DIR تحت.
"""

import itertools
import json
import os
import shutil
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, quote

try:
    import yt_dlp
except ImportError:
    print("\n[!] yt-dlp ماشي مركّب!")
    print("    خدم هاد الأمر:  pip install yt-dlp\n")
    sys.exit(1)

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DOWNLOAD_DIR = os.path.join(os.path.expanduser("~"), "Downloads")
PORT_RANGE = range(8721, 8741)

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

QUALITY_FORMATS = {
    "best": "bestvideo*+bestaudio/best",
    "1080": "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best",
    "720": "bestvideo[height<=720]+bestaudio/best[height<=720]/best",
    "480": "bestvideo[height<=480]+bestaudio/best[height<=480]/best",
    "mp3": "bestaudio/best",
}


def find_ffmpeg():
    local = os.path.join(APP_DIR, "ffmpeg.exe" if os.name == "nt" else "ffmpeg")
    if os.path.isfile(local):
        return local
    return shutil.which("ffmpeg")


FFMPEG = find_ffmpeg()

jobs = {}
lock = threading.Lock()
counter = itertools.count(1)


def list_downloads():
    out = []
    try:
        for name in os.listdir(DOWNLOAD_DIR):
            p = os.path.join(DOWNLOAD_DIR, name)
            if os.path.isfile(p):
                st = os.stat(p)
                out.append({"name": name, "size": st.st_size, "mtime": st.st_mtime})
    except Exception:
        pass
    out.sort(key=lambda x: -x["mtime"])
    return out


def run_job(job_id, url, quality, playlist):
    job = jobs[job_id]
    job.update(status="downloading", percent=0.0, speed="", eta="",
               title="", note="كنقادو…", files=[])
    before = {f["name"] for f in list_downloads()}

    def hook(d):
        try:
            if d.get("status") == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                done = d.get("downloaded_bytes") or 0
                if total:
                    job["percent"] = round(done * 100.0 / total, 1)
                sp = d.get("speed")
                job["speed"] = f"{sp / 1048576:.1f} MB/s" if sp else ""
                eta = d.get("eta")
                job["eta"] = f"{eta}s" if eta else ""
                info = d.get("info_dict") or {}
                if info.get("title"):
                    job["title"] = info["title"]
                job["note"] = "كتزاد…"
            elif d.get("status") == "finished":
                job["percent"] = 100.0
                job["note"] = "تزاد! كنكملو المعالجة (تحويل/دمج)…"
        except Exception:
            pass

    if quality == "mp3" and not FFMPEG:
        job.update(status="error",
                   error="تحويل ل MP3 كيحتاج FFmpeg — شوف README باش تركبو")
        return

    fmt = QUALITY_FORMATS.get(quality, QUALITY_FORMATS["best"])
    if not FFMPEG and quality != "mp3":
        # بلا ffmpeg ما يمكنش ندمجو صوت+صورة، كاناخدو أحسن صيغة وحيدة
        fmt = "best"
        job["note"] = "كتزاد (بلا FFmpeg — جودة أقل، شوف README)…"

    opts = {
        "format": fmt,
        "outtmpl": os.path.join(DOWNLOAD_DIR, "%(title).150B.%(ext)s"),
        "noplaylist": not playlist,
        "quiet": True,
        "no_warnings": True,
        "retries": 3,
        "progress_hooks": [hook],
        "windowsfilenames": True,
        "concurrent_fragment_downloads": 4,
    }
    if FFMPEG:
        opts["merge_output_format"] = "mp4"
        local_ffmpeg = os.path.join(APP_DIR, "ffmpeg.exe" if os.name == "nt" else "ffmpeg")
        if os.path.isfile(local_ffmpeg):
            opts["ffmpeg_location"] = APP_DIR
    if quality == "mp3":
        opts["postprocessors"] = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }]
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
        new_files = [f for f in list_downloads() if f["name"] not in before]
        if not new_files:
            job.update(status="error",
                       error="ما تزادش شي فيديو — تأكد من الرابط (يمكن ماشي فيديو ولا خاص كونكسيون ولا لوجين)")
        else:
            job.update(status="done", files=new_files, percent=100.0)
    except Exception as e:
        job.update(status="error", error=str(e)[:400])


PAGE = r"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>📥 حَمِّل أي فيديو</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Segoe UI",Tahoma,"Noto Sans Arabic",Arial,sans-serif;background:linear-gradient(140deg,#0f0c29 0%,#302b63 50%,#24243e 100%);min-height:100vh;color:#f1f1f3;padding:28px 14px 60px}
.wrap{max-width:680px;margin:0 auto}
header{text-align:center;margin-bottom:24px}
.logo{font-size:52px;filter:drop-shadow(0 4px 14px rgba(0,0,0,.4))}
h1{font-size:30px;margin:6px 0 8px;font-weight:800}
header p{color:#c9c4f2;font-size:14.5px;line-height:1.7}
.card{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);border-radius:18px;padding:20px;margin-bottom:16px;box-shadow:0 10px 30px rgba(0,0,0,.35)}
#url{width:100%;padding:14px 16px;border-radius:12px;border:1px solid rgba(255,255,255,.2);background:rgba(0,0,0,.35);color:#fff;font-size:15px;outline:none;text-align:left;direction:ltr}
#url:focus{border-color:#8b7cf6;box-shadow:0 0 0 3px rgba(139,124,246,.25)}
.qualities{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 6px}
.qualities label{padding:8px 14px;border-radius:999px;border:1px solid rgba(255,255,255,.25);cursor:pointer;font-size:13.5px;transition:.15s;user-select:none}
.qualities label:hover{background:rgba(255,255,255,.1)}
.qualities label.sel{background:linear-gradient(120deg,#7c5cff,#b84dff);border-color:transparent;font-weight:700}
.qualities input{display:none}
.pl{display:flex;align-items:center;gap:8px;color:#c9c4f2;font-size:13.5px;margin:10px 0 14px;cursor:pointer}
#go{width:100%;padding:15px;border:none;border-radius:14px;font-size:17px;font-weight:800;color:#fff;background:linear-gradient(120deg,#00c853,#00e676);cursor:pointer;transition:.15s;box-shadow:0 6px 18px rgba(0,200,83,.35)}
#go:hover{transform:translateY(-1px)}
#go:active{transform:scale(.99)}
.msg{margin-top:12px;padding:10px 14px;border-radius:10px;background:rgba(255,82,82,.15);border:1px solid rgba(255,82,82,.4);color:#ffb4b4;font-size:13.5px}
.hidden{display:none}
.warn{background:rgba(255,193,7,.12);border:1px solid rgba(255,193,7,.35);color:#ffe08a;padding:11px 14px;border-radius:12px;font-size:13.5px;margin-bottom:16px;line-height:1.7}
.job{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);border-radius:16px;padding:16px 18px;margin-bottom:12px}
.jtitle{font-weight:700;margin-bottom:10px;word-break:break-word}
.bar{height:10px;background:rgba(255,255,255,.12);border-radius:99px;overflow:hidden}
.bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#7c5cff,#00e676);border-radius:99px;transition:width .4s}
.job.done .bar i{background:#00e676}
.job.err .bar i{background:#ff5252}
.jmeta{display:flex;gap:10px;flex-wrap:wrap;font-size:13px;color:#c9c4f2;margin-top:8px}
.jpct{margin-inline-start:auto;font-weight:700;color:#fff}
.jfiles{margin-top:10px;display:flex;flex-direction:column;gap:6px}
.jfiles a{color:#8be9fd;font-size:13.5px;text-decoration:none;word-break:break-all;direction:ltr;text-align:left}
.jfiles a:hover{text-decoration:underline}
.hist-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}
h2{font-size:17px}
#openfolder{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.25);color:#fff;padding:8px 14px;border-radius:10px;cursor:pointer;font-size:13px}
#openfolder:hover{background:rgba(255,255,255,.18)}
.fitem{display:flex;align-items:center;gap:10px;padding:9px 12px;background:rgba(0,0,0,.25);border-radius:10px;margin-bottom:8px}
.fname{color:#d9d6ff;text-decoration:none;font-size:13.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;direction:ltr;text-align:left}
.fname:hover{color:#fff;text-decoration:underline}
.chip{font-size:11.5px;background:rgba(124,92,255,.25);padding:3px 8px;border-radius:99px;white-space:nowrap}
.empty{color:#9a94c9;font-size:13.5px;text-align:center;padding:14px 0}
.hint{color:#8f89bf;font-size:12px;margin-top:10px;word-break:break-all}
</style>
</head>
<body>
<div class="wrap">
 <header>
  <div class="logo">📥</div>
  <h1>حَمِّل أي فيديو</h1>
  <p>لصق الرابط ديال الفيديو و حمّلو — YouTube, TikTok, Instagram, Facebook, X و مئات المواقع</p>
 </header>
 <div id="ffwarn" class="warn hidden">⚠️ FFmpeg ماشي مركّب — التطبيق خدام ولكن باش تاخد 1080p وأحسن جودة و MP3، ركّبو (الطريقة ف README 📖)</div>
 <div class="card">
  <input id="url" placeholder="حط الرابط هنا: https://..." autocomplete="off">
  <div class="qualities">
   <label class="sel"><input type="radio" name="q" value="best" checked>⭐ أحسن جودة</label>
   <label><input type="radio" name="q" value="1080">1080p</label>
   <label><input type="radio" name="q" value="720">720p</label>
   <label><input type="radio" name="q" value="480">480p</label>
   <label><input type="radio" name="q" value="mp3">🎵 MP3</label>
  </div>
  <label class="pl"><input type="checkbox" id="playlist"> حمّل البلاي ليست كاملة (ماشي غير فيديو واحد)</label>
  <button id="go" onclick="startDownload()">⬇️ حمّل دابا</button>
  <div id="msg" class="msg hidden"></div>
 </div>
 <div id="active"></div>
 <div class="card">
  <div class="hist-head">
   <h2>📂 التحميلات (Downloads)</h2>
   <button id="openfolder" onclick="openFolder()">فتح الفولدر 📁</button>
  </div>
  <div id="history"></div>
  <div class="hint">كيتزادو ف فولدر: <span dir="ltr" id="dlpath"></span></div>
 </div>
</div>
<script>
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function showMsg(t){var m=document.getElementById('msg');m.textContent=t;m.classList.remove('hidden');clearTimeout(m._t);m._t=setTimeout(function(){m.classList.add('hidden')},4000)}
function addCard(id){
 var d=document.createElement('div');d.className='job';d.id='job-'+id;
 d.innerHTML='<div class="jtitle">كنجيبو معلومات الفيديو…</div><div class="bar"><i></i></div><div class="jmeta"><span class="jnote">كنقادو…</span><span class="jsp"></span><span class="jeta"></span><span class="jpct">0%</span></div><div class="jfiles"></div>';
 document.getElementById('active').prepend(d);
}
function setPct(el,p){el.querySelector('.bar i').style.width=p+'%';el.querySelector('.jpct').textContent=p+'%'}
async function startDownload(){
 var url=document.getElementById('url').value.trim();
 if(!url){showMsg('⚠️ حط الرابط الأول!');return}
 var quality=document.querySelector('input[name=q]:checked').value;
 var playlist=document.getElementById('playlist').checked;
 try{
  var r=await fetch('/api/download',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:url,quality:quality,playlist:playlist})});
  var d=await r.json();
  if(d.error){showMsg('⚠️ '+d.error);return}
  addCard(d.id);poll(d.id);
  document.getElementById('url').value='';
 }catch(e){showMsg('⚠️ مشكل ف الكونكسيون مع التطبيق')}
}
function poll(id){
 var t=setInterval(async function(){
  try{
   var r=await fetch('/api/status?id='+id);var j=await r.json();
   var el=document.getElementById('job-'+id);if(!el){clearInterval(t);return}
   if(j.status==='downloading'){
    setPct(el,j.percent||0);
    el.querySelector('.jtitle').textContent=j.title||'الفيديو';
    el.querySelector('.jnote').textContent=j.note||'';
    el.querySelector('.jsp').textContent=j.speed||'';
    el.querySelector('.jeta').textContent=j.eta?('⏳ '+j.eta):'';
   }else if(j.status==='done'){
    clearInterval(t);el.classList.add('done');setPct(el,100);
    el.querySelector('.jtitle').textContent='✅ تزاد بنجاح!';
    el.querySelector('.jnote').textContent='';
    el.querySelector('.jsp').textContent='';el.querySelector('.jeta').textContent='';
    el.querySelector('.jfiles').innerHTML=(j.files||[]).map(function(f){return '<a href="/api/file?name='+encodeURIComponent(f.name)+'">💾 '+esc(f.name)+'</a>'}).join('');
    loadHistory();
   }else if(j.status==='error'){
    clearInterval(t);el.classList.add('err');setPct(el,100);
    el.querySelector('.jnote').textContent='';
    el.querySelector('.jtitle').textContent='⚠️ وقع مشكل';
    el.querySelector('.jfiles').innerHTML='<div class="empty">'+esc(j.error||'مشكل مجهول')+'</div>';
   }else if(j.status==='unknown'){clearInterval(t)}
  }catch(e){}
 },700);
}
async function loadHistory(){
 try{
  var r=await fetch('/api/history');var d=await r.json();
  document.getElementById('dlpath').textContent=d.downloads_dir||'';
  document.getElementById('ffwarn').classList.toggle('hidden',!!d.ffmpeg);
  var h=document.getElementById('history');
  h.innerHTML=(d.files&&d.files.length)?d.files.map(function(f){return '<div class="fitem"><a class="fname" href="/api/file?name='+encodeURIComponent(f.name)+'" title="'+esc(f.name)+'">'+esc(f.name)+'</a><span class="chip">'+(f.size/1048576).toFixed(1)+' MB</span></div>'}).join(''):'<div class="empty">مازال ما تحمل والو… حط رابط فوق ☝️</div>';
 }catch(e){}
}
async function openFolder(){try{await fetch('/api/open-folder',{method:'POST'})}catch(e){}}
document.getElementById('url').addEventListener('keydown',function(e){if(e.key==='Enter')startDownload()});
document.querySelectorAll('.qualities label').forEach(function(l){
 l.addEventListener('click',function(){
  document.querySelectorAll('.qualities label').forEach(function(x){x.classList.remove('sel')});
  l.classList.add('sel');l.querySelector('input').checked=true;
 });
});
loadHistory();
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _json(self, obj, code=200):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path
        if path == "/" or path.startswith("/index"):
            data = PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif path.startswith("/api/status"):
            qs = parse_qs(urlparse(path).query)
            jid = (qs.get("id") or [""])[0]
            self._json(jobs.get(jid, {"status": "unknown"}))
        elif path.startswith("/api/history"):
            self._json({"files": list_downloads()[:60],
                        "downloads_dir": DOWNLOAD_DIR,
                        "ffmpeg": bool(FFMPEG)})
        elif path.startswith("/api/file"):
            qs = parse_qs(urlparse(path).query)
            name = os.path.basename((qs.get("name") or [""])[0])
            path_f = os.path.join(DOWNLOAD_DIR, name)
            if name and os.path.isfile(path_f):
                size = os.path.getsize(path_f)
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Length", str(size))
                self.send_header("Content-Disposition",
                                 "attachment; filename*=UTF-8''" + quote(name))
                self.end_headers()
                with open(path_f, "rb") as fh:
                    shutil.copyfileobj(fh, self.wfile)
            else:
                self._json({"error": "الملف ماكاينش"}, 404)
        else:
            self._json({"error": "not found"}, 404)

    def do_POST(self):
        if self.path == "/api/download":
            try:
                length = int(self.headers.get("Content-Length", 0) or 0)
                body = json.loads(self.rfile.read(length) or b"{}")
            except Exception:
                self._json({"error": "طلب ماشي صحيح"}, 400)
                return
            url = (body.get("url") or "").strip()
            if not url:
                self._json({"error": "حط الرابط الأول!"}, 400)
                return
            if not (url.startswith("http://") or url.startswith("https://")):
                url = "https://" + url
            quality = body.get("quality", "best")
            playlist = bool(body.get("playlist"))
            with lock:
                jid = str(next(counter))
            jobs[jid] = {"id": jid, "status": "starting"}
            threading.Thread(target=run_job, args=(jid, url, quality, playlist),
                             daemon=True).start()
            self._json({"id": jid})
        elif self.path == "/api/open-folder":
            try:
                if os.name == "nt":
                    os.startfile(DOWNLOAD_DIR)  # noqa: S606
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", DOWNLOAD_DIR])
                else:
                    subprocess.Popen(["xdg-open", DOWNLOAD_DIR])
                self._json({"ok": True})
            except Exception as e:
                self._json({"error": str(e)}, 500)
        else:
            self._json({"error": "not found"}, 404)

    def log_message(self, *args):
        pass


def safe_print(s):
    try:
        print(s)
    except Exception:
        print(s.encode("ascii", "replace").decode())


def main():
    server = None
    port = None
    for p in PORT_RANGE:
        try:
            server = ThreadingHTTPServer(("127.0.0.1", p), Handler)
            port = p
            break
        except OSError:
            continue
    if server is None:
        print("[!] ما لقيتش port خاوي (8721-8740) — سد شي تطبيق آخر عاد عاود")
        sys.exit(1)

    url = f"http://localhost:{port}"
    ff_state = "موجود ✅" if FFMPEG else "ماشي ❌ (جودة أقل، MP3 ماخدمش)"
    safe_print("=" * 52)
    safe_print("  📥 حَمِّل أي فيديو")
    safe_print(f"  المتصفح: {url}")
    safe_print(f"  الفيديوهات كيتزادو ف: {DOWNLOAD_DIR}")
    safe_print(f"  FFmpeg: {ff_state}")
    safe_print("  باش تسالي التطبيق: سد هاد الترمنال (Ctrl+C)")
    safe_print("=" * 52)

    if os.environ.get("NO_BROWSER") != "1":
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        safe_print("\n👋 تسالي، بو السلامة!")


if __name__ == "__main__":
    main()
