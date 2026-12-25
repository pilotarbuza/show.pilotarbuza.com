# Прогон игры в настоящем браузере на ПК без окна: страница сама нажимает кнопки, меряет плавность и шлёт цифры сюда
import http.server, json, os, sys, threading, subprocess, time, tempfile, shutil
W, OUT, EXE = sys.argv[1:4]; MODE = sys.argv[4] if len(sys.argv) > 4 else 'file'; QS = sys.argv[5].split('|') if len(sys.argv) > 5 else ['', '?game=1&quick', '?game=2&quick', '?game=3&quick', '?game=4&quick']; res = []; done = threading.Event()
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=W, **k)
    def log_message(s, *a): pass
    def do_POST(s):
        d = json.loads(s.rfile.read(int(s.headers['content-length']))); res.append(d); s.send_response(200); s.send_header('access-control-allow-origin', '*'); s.end_headers(); json.dump(res, open(OUT, 'w', encoding='utf8'), ensure_ascii=False)
        if d.get('end'): done.set()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8125), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
JS = r'''<script>(()=>{const L=[],V=[];let on='загрузка',pv=0;const wait=t=>new Promise(r=>setTimeout(r,t)),until=async(f,t=90000)=>{const a=performance.now();while(performance.now()-a<t){const x=f();if(x)return x;await wait(30)}return null};
let p=performance.now();const f=t=>{L.push([on,t-p,Math.round(t)]);p=t;requestAnimationFrame(f)};requestAnimationFrame(f);const lt=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>lt.push([on,Math.round(e.duration),Math.round(e.startTime)]))).observe({type:'longtask',buffered:true});
const post=o=>fetch('http://127.0.0.1:8125/log',{method:'POST',mode:'no-cors',body:JSON.stringify(o)}).catch(()=>{});window.onerror=(m)=>post({err:String(m)});
const hook=v=>{let a=0,n=0;const cb=(now,m)=>{V.push([__q.film.id,now-a,m.presentedFrames-n]);a=now;n=m.presentedFrames;v.requestVideoFrameCallback(cb)};v.requestVideoFrameCallback(cb)};
const st=k=>{const s=L.filter(x=>x[0]===k).map(x=>x[1]).slice(1).sort((a,b)=>a-b);if(!s.length)return null;return{кадров:s.length,кадровВСек:+(s.length/s.reduce((a,b)=>a+b,0)*1000).toFixed(1),медиана:+s[s.length>>1].toFixed(1),p99:+s[Math.floor(s.length*.99)].toFixed(1),худший:+s[s.length-1].toFixed(0),дольше25:s.filter(x=>x>25).length,дольше50:s.filter(x=>x>50).length,паузы:L.filter(x=>x[0]===k&&x[1]>50).slice(0,8).map(x=>[Math.round(x[1]),x[2]])}};
const vq=()=>[...document.querySelectorAll('#film video')].map(v=>{const q=v.getVideoPlaybackQuality();return[v.dataset.id,+v.currentTime.toFixed(2),q.totalVideoFrames,q.droppedVideoFrames]});
const vs=k=>{const s=V.filter(x=>x[0]===k).slice(2);return{показано:s.length,пропущено:s.reduce((a,x)=>a+Math.max(0,x[2]-1),0),разрывов:s.filter(x=>x[1]>45).map(x=>Math.round(x[1])).slice(0,20)}};
addEventListener('load',async()=>{const T=new URLSearchParams(location.search);post({старт:location.href.slice(0,60),экран:[innerWidth,innerHeight,devicePixelRatio],видимость:document.visibilityState});
 if(T.get('game')){await until(()=>window.__q);await wait(500);const b=await until(()=>document.querySelector('.veil .btn'),8000);b&&b.click();if(T.get('css')){const y=document.createElement('style');y.textContent=T.get('css');document.head.append(y)}await wait(2500);on='игра'+T.get('game');for(let i=0;i<40;i++){await wait(250);dispatchEvent(new PointerEvent('pointerdown',{clientX:innerWidth/2,clientY:innerHeight/2,bubbles:true}))}const k=on;on='-';const gl=document.createElement('canvas').getContext('webgl'),gx=gl&&gl.getExtension('WEBGL_debug_renderer_info');await post({этап:k,css:T.get('css'),gpu:gx&&gl.getParameter(gx.UNMASKED_RENDERER_WEBGL),...st(k),долгие:lt.filter(x=>x[0]===k).slice(0,6)});return post({end:1})}
 const b=await until(()=>document.querySelector('#load.ok .btn'));post({этап:'загрузка',мс:Math.round(performance.now()),долгие:lt.slice(0,12)});await wait(600);on='вход';document.querySelectorAll('#film video').forEach(hook);b.click();await wait(2500);post({этап:'вход',...st('вход'),долгие:lt.filter(x=>x[0]==='вход').slice(0,8)});
 on='пролог';const H=document.documentElement.scrollHeight-innerHeight,t0=performance.now();while(performance.now()-t0<14000){scrollTo(0,H*Math.min(1,(performance.now()-t0)/13500));await new Promise(requestAnimationFrame)}await wait(300);post({этап:'пролог',...st('пролог'),долгие:lt.filter(x=>x[0]==='пролог').slice(0,8)});
 on='вступление';document.querySelector('.pro.c .btn').click();await until(()=>__q.film.id==='idc',100000);post({этап:'вступление',...st('вступление'),видео:vs('open'),vq:vq(),долгие:lt.filter(x=>x[0]==='вступление').slice(0,8)});
 on='афиша';const a=await until(()=>document.querySelector('.act .btn'));await wait(6000);post({этап:'афиша',...st('афиша'),видео:vs('idc'),vq:vq()});on='пушка';a.click();await until(()=>__q.film.id==='cannon',15000);await until(()=>__q.film.id!=='cannon',20000);post({этап:'пушка',...st('пушка'),видео:vs('cannon'),vq:vq()});post({end:1})})})()</script>'''
h = open(W + '/index.html', encoding='utf8').read(); i = h.rindex('</body>') if '</body>' in h else len(h); T = W + '/_test.html'; open(T, 'w', encoding='utf8').write(h[:i] + JS + h[i:])
prof = tempfile.mkdtemp(prefix='mltest'); base = 'file:///' + W.replace('\\', '/') + '/_test.html' if MODE == 'file' else 'http://127.0.0.1:8125/_test.html'
try:
    for q in QS:
        done.clear(); c = subprocess.Popen([EXE, '--headless=new', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--window-size=1920,1080', '--force-device-scale-factor=1', '--no-first-run', '--no-default-browser-check', '--user-data-dir=' + prof, base + q], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); done.wait(170); c.terminate(); time.sleep(1.5)
finally:
    os.remove(T); shutil.rmtree(prof, ignore_errors=True); res.append({'готово': 1}); json.dump(res, open(OUT, 'w', encoding='utf8'), ensure_ascii=False)
