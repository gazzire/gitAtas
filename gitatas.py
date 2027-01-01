#!/usr/bin/env python3
"""gitAtas: cada celular um microfone, o computador a ata.

Uso:
    python3 gitatas.py            # http://localhost:8765
    python3 gitatas.py --https    # https com certificado proprio (microfone no celular)

Sem dependencias: so a biblioteca padrao do Python 3.
Os dados ficam na pasta gitatas-dados, ao lado deste arquivo.
"""
import argparse
import json
import mimetypes
import os
import secrets
import ssl
import subprocess
import sys
import smtplib
import socket
import threading
from email.message import EmailMessage
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, unquote

def base_dir():
    """Pasta do programa. No .exe, __file__ aponta para uma pasta temporaria
    que o Windows apaga; os dados ficam ao lado do proprio .exe."""
    alvo = sys.executable if getattr(sys, "frozen", False) else __file__
    return os.path.dirname(os.path.abspath(alvo))


BASE = base_dir()
DATA = os.path.join(BASE, "gitatas-dados")
STATE_FILE = os.path.join(DATA, "estado.json")
LOCK = threading.Lock()
# O que um celular da rede pode acessar. Todo o resto so no proprio computador.
PUBLIC_PREFIXES = ("/p/", "/api/who/", "/api/meeting-by-token/",
                   "/api/chunk/", "/api/event/")
PUBLIC_PATHS = ("/manifest.webmanifest", "/icon.svg", "/sw.js")


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {"meetings": {}, "contacts": []}


def save_state(state):
    os.makedirs(DATA, exist_ok=True)
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    os.replace(tmp, STATE_FILE)


STATE = load_state()
STATE.setdefault("contacts", [])


def lan_ip():
    """Endereco deste computador na rede local; vazio se nao houver rede."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            ip = s.getsockname()[0]
    except OSError:
        return ""
    return "" if ip.startswith("127.") or ip == "0.0.0.0" else ip


def save_chunk(folder, stem, body):
    """Grava o pedaco sem nunca escrever por cima de outro diferente.
    O mesmo pedaco reenviado nao duplica."""
    path = os.path.join(folder, stem + ".webm")
    n = 1
    while os.path.exists(path):
        with open(path, "rb") as f:
            if f.read() == body:
                return
        n += 1
        path = os.path.join(folder, f"{stem}~{n}.webm")
    with open(path, "wb") as f:
        f.write(body)


def find_participant(token):
    for mid, meeting in STATE["meetings"].items():
        for p in meeting["participants"]:
            if p["token"] == token:
                return mid, meeting, p
    return None, None, None


PANEL = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="manifest" href="/manifest.webmanifest"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="gitAtas"><link rel="apple-touch-icon" href="/icon.svg"><script>if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js');</script>
<title>gitAtas</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>
<style>
body{font-family:system-ui,sans-serif;margin:0;background:#111;color:#eee}
main{max-width:980px;margin:auto;padding:20px}
h1{font-size:28px} .sub{color:#aaa}
.card{background:#1c1c1c;border:1px solid #333;border-radius:14px;padding:16px;margin:14px 0}
input,select,button{font-size:16px;padding:10px;border-radius:9px;border:1px solid #444;background:#222;color:#eee}
button{background:#e8e8e8;color:#111;font-weight:700;cursor:pointer}
.row{display:flex;gap:8px;flex-wrap:wrap}.row>*{flex:1}
.qr{display:inline-block;background:#fff;padding:10px;border-radius:10px;margin:8px 8px 8px 0;text-align:center;color:#111}
.qr div{margin:auto}.small{font-size:13px;color:#aaa;word-break:break-all}
.item{border-left:4px solid #888;padding:6px 10px;margin:8px 0;background:#181818}
a{color:#9cf}
#teleprompter{background:#000;border-radius:14px;padding:28px;min-height:220px;max-height:55vh;overflow-y:auto}
#teleprompter .fala{font-size:34px;line-height:1.35;margin:14px 0;color:#fff}
#teleprompter .quem{font-size:18px;color:#8bf;font-weight:700}
#teleprompter .agora{color:#999;font-style:italic}
#teleprompter:fullscreen{max-height:none;height:100%}
#teleprompter:fullscreen .fala{font-size:52px}
</style></head><body><main>
<p style="text-align:right"><button id="langBtn" onclick="toggleLang()">Português</button></p>
<p><a id="appDownload" href="https://github.com/gazzire/gitAtas/archive/refs/heads/main.zip" style="display:block;text-align:center;background:#111;color:#fff;font-size:26px;font-weight:800;padding:22px;border-radius:16px;text-decoration:none;border:2px solid #fff">⬇ DOWNLOAD gitAtas</a></p>
<h1>gitAtas</h1><p class="sub" id="slogan">Every phone is a microphone. The computer is the minutes.</p>

<section class="card"><h2>Reuniões anteriores</h2><div id="history">Carregando...</div></section>
<section class="card"><h2>Nova reunião</h2>
<p class="sub">Pessoas salvas: <span id="contacts"></span></p>
<input id="title" placeholder="Título da reunião" style="width:100%;box-sizing:border-box">
<div id="people"></div>
<p><button onclick="addPerson()">+ participante</button>
<button onclick="createMeeting()">Criar reunião e gerar QR pessoais</button></p>
</section>

<section class="card" id="meetingCard" style="display:none">
<h2 id="mTitle"></h2><div id="qrs"></div>
<h3>Participantes ao vivo</h3><div id="live"></div>
<h3>Teleprompter da reunião <button onclick="document.getElementById('teleprompter').requestFullscreen()">tela cheia</button></h3>
<div id="teleprompter"><p class="fala agora">A fala de cada participante aparece aqui, grande, enquanto a reunião acontece.</p></div>
<h3>Transcrição</h3><div id="transcript"></div>
<h3>Ata</h3><div id="ata"></div>
<div class="row">
<select id="ataType"><option value="decisao">Decisão</option><option value="tarefa">Tarefa</option><option value="ponto">Ponto em aberto</option><option value="orcamento">Orçamento</option><option value="cobranca">Cobrança</option></select>
<input id="ataText" placeholder="Texto do item">
<input id="ataOwner" placeholder="Responsável">
<input id="ataDeadline" placeholder="Prazo">
<button onclick="addAta()">Adicionar</button></div>
<p><a id="bigDownload" href="#" style="display:block;text-align:center;background:#d33;color:#fff;font-size:26px;font-weight:800;padding:22px;border-radius:16px;text-decoration:none">⬇ DOWNLOAD THE MINUTES</a></p>
<p><button onclick="sendAta()" style="width:100%;padding:16px;font-size:18px">✉ Enviar ata e tarefas por e-mail</button></p>
<p id="exports"></p>
</section>
<script>
let meetingId=null,lang='en';
const L={en:{slogan:'Every phone is a microphone. The computer is the minutes.',
 bigDownload:'⬇ DOWNLOAD THE MINUTES',langBtn:'Português'},
 pt:{slogan:'Cada celular é um microfone. O computador é a ata.',
 bigDownload:'⬇ BAIXAR A ATA',langBtn:'English'}};
function toggleLang(){lang=lang==='pt'?'en':'pt';
 for(const id in L[lang]){const el=document.getElementById(id);if(el)el.textContent=L[lang][id]}
 document.documentElement.lang=lang==='pt'?'pt-BR':'en';}
function addPerson(){
 const d=document.createElement('div');d.className='row';d.style.marginTop='8px';
 d.innerHTML='<input class="pn" placeholder="Nome"><input class="ps" placeholder="Sobrenome"><input class="pe" placeholder="E-mail">';
 document.getElementById('people').appendChild(d);
}
addPerson();addPerson();
async function loadHome(){
 const h=await (await fetch('/api/meetings')).json();
 document.getElementById('history').innerHTML=h.length?h.map(m=>'<div class="item"><b>'+m.title+'</b> <span class="small">'+new Date(m.created*1000).toLocaleString()+' | '+m.participants.length+' participantes</span> <button onclick="openMeeting(\''+m.id+'\')">abrir</button></div>').join(''):'<p class="sub">Nenhuma reunião ainda.</p>';
 const c=await (await fetch('/api/contacts')).json();
 document.getElementById('contacts').innerHTML=c.length?c.map((p,i)=>'<button onclick="useContact('+i+')">'+p.name+' '+p.surname+'</button>').join(' '):'nenhuma ainda';
 window._contacts=c;
}
function useContact(i){const p=window._contacts[i];addPerson();const rows=document.querySelectorAll('#people .row');const r=rows[rows.length-1];
 r.querySelector('.pn').value=p.name;r.querySelector('.ps').value=p.surname;r.querySelector('.pe').value=p.email}
async function openMeeting(id){meetingId=id;const m=await (await fetch('/api/meetings/'+id)).json();
 document.getElementById('meetingCard').style.display='block';document.getElementById('mTitle').textContent=m.title;renderQrs(m);
 document.getElementById('bigDownload').href='/api/export/'+meetingId+'.doc';
 document.getElementById('bigDownload').href='/api/export/'+id+'.doc';
 document.getElementById('exports').innerHTML='<a href="/api/export/'+id+'.md">Baixar ata (texto)</a> | <a href="/api/export/'+id+'.doc">Baixar ata (Word)</a>';
 poll();setInterval(poll,2000)}
async function regen(email){const m=await (await fetch('/api/regen/'+meetingId,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email})})).json();
 renderQrs(m);poll()}
loadHome();
(function(){const ua=navigator.userAgent;const b=document.getElementById('appDownload');
 if(/Android/i.test(ua))b.textContent='⬇ DOWNLOAD gitAtas ANDROID';
 else if(/iPhone|iPad/i.test(ua))b.textContent='⬇ DOWNLOAD gitAtas iPHONE';
 else b.textContent='⬇ DOWNLOAD gitAtas WINDOWS';})();
async function phoneBase(){
 if(!['localhost','127.0.0.1','[::1]'].includes(location.hostname))return location.origin;
 const ip=(await (await fetch('/api/base')).json()).ip;
 return ip?location.protocol+'//'+ip+(location.port?':'+location.port:''):location.origin;
}
async function renderQrs(m){
 const base=await phoneBase();
 const q=document.getElementById('qrs');q.innerHTML='';
 m.participants.forEach(p=>{
  const url=base+'/p/'+p.token;
  const box=document.createElement('div');box.className='qr';
  box.innerHTML='<div></div><b>'+p.name+' '+p.surname+'</b><br><span class="small">'+p.email+'</span><br><a href="'+url+'">abrir gravador</a> | <a href="mailto:'+p.email+'?subject='+encodeURIComponent('Convite gitAtas: '+m.title)+'&body='+encodeURIComponent('Seu QR pessoal do gitAtas: '+url)+'">enviar convite</a><br><button onclick="regen(\''+p.email+'\')">cancelar e regerar QR</button>';
  q.appendChild(box);new QRCode(box.querySelector('div'),{text:url,width:150,height:150});
 });
}
async function createMeeting(){
 const people=[...document.querySelectorAll('#people .row')].map(r=>({
  name:r.querySelector('.pn').value.trim(),surname:r.querySelector('.ps').value.trim(),email:r.querySelector('.pe').value.trim()
 })).filter(p=>p.name);
 const r=await fetch('/api/meetings',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({title:document.getElementById('title').value||'Reunião',participants:people})});
 const m=await r.json();meetingId=m.id;
 document.getElementById('meetingCard').style.display='block';
 document.getElementById('mTitle').textContent=m.title;
 renderQrs(m);
 document.getElementById('exports').innerHTML=
  '<a href="/api/export/'+meetingId+'.pdf">Baixar ata (PDF)</a> | <a href="/api/export/'+meetingId+'.md">Baixar ata (texto)</a> | '+
  '<a href="/api/export/'+meetingId+'.doc">Baixar ata (Word)</a>';
 poll();setInterval(poll,2000);
}
async function poll(){
 if(!meetingId)return;
 const m=await (await fetch('/api/meetings/'+meetingId)).json();
 document.getElementById('live').innerHTML=m.participants.map(p=>
  '<div class="item"><b>'+p.name+' '+p.surname+'</b> | pedaços recebidos: '+p.chunks+
  (p.last_seen?' | último sinal: '+new Date(p.last_seen*1000).toLocaleTimeString():' | ainda não entrou')+(p.confirmed?' | ata confirmada':'')+'</div>').join('');
 const tp=document.getElementById('teleprompter');
 tp.innerHTML=m.participants.map(p=>{const who=(p.name+' '+p.surname).trim();
  const falas=m.transcript.filter(x=>x.who===who).slice(-4);
  const agora=(m.live||{})[who];
  return '<div style="border:1px solid #333;border-radius:12px;padding:14px;margin:10px 0"><p class="quem" style="font-size:22px">'+who+'</p>'
   +(falas.map(x=>'<p class="fala">'+x.text+'</p>').join('')||'<p class="fala agora">...</p>')
   +(agora?'<p class="fala agora">'+agora+'</p>':'')+'</div>'}).join('');
 tp.scrollTop=tp.scrollHeight;
 document.getElementById('transcript').innerHTML=m.transcript.map(t=>
  '<div class="item"><b>'+t.who+'</b> <span class="small">'+new Date(t.at*1000).toLocaleTimeString()+'</span><br>'+t.text+'</div>').join('')||'<p class="sub">Aguardando falas.</p>';
 document.getElementById('ata').innerHTML=m.ata.map(a=>
  '<div class="item"><b>'+a.type+'</b>: '+a.text+(a.owner?' | '+a.owner:'')+(a.deadline?' | prazo '+a.deadline:'')+'</div>').join('')||'<p class="sub">Nenhum item ainda.</p>';
}
async function sendAta(){const r=await (await fetch('/api/send/'+meetingId,{method:'POST'})).json();
 alert(r.ok?'Ata enviada para: '+r.enviados.join(', '):'Não enviou: '+r.erro);}
async function addAta(){
 await fetch('/api/ata/'+meetingId,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({
  type:document.getElementById('ataType').value,text:document.getElementById('ataText').value,
  owner:document.getElementById('ataOwner').value,deadline:document.getElementById('ataDeadline').value})});
 document.getElementById('ataText').value='';poll();
}
</script></main></body></html>"""

PHONE = r"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="manifest" href="/manifest.webmanifest"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="gitAtas"><link rel="apple-touch-icon" href="/icon.svg"><script>if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js');</script>
<title>gitAtas | gravador</title>
<style>
body{font-family:system-ui,sans-serif;margin:0;background:#111;color:#eee;text-align:center;padding:24px}
button{font-size:22px;padding:22px;border-radius:16px;border:0;width:100%;margin:10px 0;font-weight:800}
#rec{background:#d33;color:#fff}#rec.on{background:#282}
.alt{background:#333;color:#eee}.small{color:#aaa}
</style></head><body>
<p style="text-align:right"><button class="alt" style="width:auto;padding:8px 14px;font-size:15px" onclick="toggleLang()">Português</button></p>
<p><a id="appDownload" href="https://github.com/gazzire/gitAtas/archive/refs/heads/main.zip" style="display:block;text-align:center;background:#111;color:#fff;font-size:26px;font-weight:800;padding:22px;border-radius:16px;text-decoration:none;border:2px solid #fff">⬇ DOWNLOAD gitAtas</a></p>
<h1>gitAtas</h1><p id="who">Loading...</p>
<p class="small">Esta reunião será gravada para montar a ata. Ao gravar, você confirma o aviso.</p>
<button id="rec" onclick="toggle()">● GRAVAR</button>
<button class="alt" onclick="decision()">Isso foi decisão</button>
<button class="alt" onclick="mute()">Silenciar / voltar</button>
<button class="alt" onclick="confirmAta()">Confirmar a ata</button>
<button class="alt" onclick="scanQr()">Ler QR pessoal</button>
<video id="cam" style="width:100%;display:none;border-radius:14px" playsinline></video>
<p id="status" class="small"></p>
<h2 id="liveTitle">Live transcription for everyone</h2>
<div id="live" style="text-align:left;background:#000;border-radius:14px;padding:18px;min-height:180px;max-height:45vh;overflow-y:auto"></div>
<script>
const token=location.pathname.split('/').pop();
let stream=null,recorder=null,seq=0,queue=[],muted=false,recognition=null;
fetch('/api/who/'+token).then(r=>r.json()).then(p=>{
 document.getElementById('who').textContent=p.name+' '+p.surname+' | '+p.meeting;
});
function status(t){document.getElementById('status').textContent=t}
async function sendChunk(blob,n,rec){
 try{
  const r=await fetch('/api/chunk/'+token+'?rec='+rec+'&seq='+n,{method:'POST',body:blob});
  if(!r.ok)throw 0;status('Gravando e enviando. Pedaço '+n+' confirmado.');
 }catch(e){queue.push([blob,n,rec]);status('Sem rede: guardando no celular, envio quando voltar.')}
}
setInterval(async()=>{const q=queue;queue=[];for(const [b,n,r] of q)await sendChunk(b,n,r)},5000);
async function toggle(){
 const btn=document.getElementById('rec');
 if(recorder&&recorder.state==='recording'){recorder.stop();btn.textContent='● GRAVAR';btn.classList.remove('on');
  if(recognition)recognition.stop();status('Gravação encerrada neste celular.');
  if(window.gitAtasApp)gitAtasApp.gravando(false);return}
 stream=await navigator.mediaDevices.getUserMedia({audio:true});
 recorder=new MediaRecorder(stream);
 const rec=Date.now();
 recorder.ondataavailable=e=>{if(e.data.size)sendChunk(e.data,++seq,rec)};
 recorder.start(5000);
 if(window.gitAtasApp)gitAtasApp.gravando(true);
 btn.textContent='■ ENCERRAR';btn.classList.add('on');status('Gravando. Pode apagar a tela e deixar o celular na mesa.');
 const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(SR){recognition=new SR();recognition.lang='pt-BR';recognition.continuous=true;recognition.interimResults=true;
  recognition.onresult=e=>{const r=e.results[e.results.length-1];const t=r[0].transcript;
   fetch('/api/event/'+token,{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({type:r.isFinal?'transcript':'interim',text:t})})};
  recognition.onend=()=>{if(recorder&&recorder.state==='recording')try{recognition.start()}catch(e){}};
  try{recognition.start()}catch(e){}}
}
function confirmAta(){fetch('/api/event/'+token,{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({type:'confirm'})});status('Ata confirmada por você.')}
let lang='en';
function toggleLang(){lang=lang==='en'?'pt':'en';
 document.getElementById('liveTitle').textContent=lang==='en'?'Live transcription for everyone':'Transcrição em tempo real para todos';}
async function pollLive(){
 try{const m=await (await fetch('/api/meeting-by-token/'+token)).json();
  const el=document.getElementById('live');
  const nomes=[...new Set(m.transcript.map(x=>x.who).concat(Object.keys(m.live||{})))];
  el.innerHTML=nomes.map(who=>'<div style="border:1px solid #333;border-radius:12px;padding:12px;margin:10px 0"><b style="color:#8bf;font-size:20px">'+who+'</b>'
   +m.transcript.filter(x=>x.who===who).slice(-4).map(x=>'<p style="font-size:22px;margin:8px 0">'+x.text+'</p>').join('')
   +((m.live||{})[who]?'<p style="font-size:22px;margin:8px 0;color:#999">'+m.live[who]+'</p>':'')+'</div>').join('');
  el.scrollTop=el.scrollHeight;}catch(e){}
}
setInterval(pollLive,1500);pollLive();
async function scanQr(){
 if(!('BarcodeDetector' in window)){status('Este navegador não lê QR. Use a câmera do celular.');return}
 const stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'}});
 const video=document.getElementById('cam');video.style.display='block';video.srcObject=stream;await video.play();
 const detector=new BarcodeDetector({formats:['qr_code']});
 const tick=async()=>{const codes=await detector.detect(video).catch(()=>[]);
  if(codes.length){stream.getTracks().forEach(t=>t.stop());location.href=codes[0].rawValue;return}
  requestAnimationFrame(tick)};
 tick();
}
function decision(){fetch('/api/event/'+token,{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({type:'decision'})});status('Decisão marcada neste ponto da reunião.')}
function mute(){if(!stream)return;muted=!muted;stream.getAudioTracks().forEach(t=>t.enabled=!muted);
 status(muted?'Silenciado.':'Microfone aberto.')}
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_body(self, body, ctype="application/json", code=200):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def is_local(self):
        ip = self.client_address[0]
        return (ip.startswith("127.") or ip == "::1"
                or ip == self.connection.getsockname()[0])

    def blocked(self, path):
        if path in PUBLIC_PATHS or path.startswith(PUBLIC_PREFIXES) or self.is_local():
            return False
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self.send_body({"erro": "abra o painel no computador da reuniao"}, code=403)
        return True

    def read_json(self):
        n = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        path = urlparse(self.path).path
        if self.blocked(path):
            return
        if path == "/":
            return self.send_body(PANEL, "text/html; charset=utf-8")
        if path.startswith("/p/"):
            return self.send_body(PHONE, "text/html; charset=utf-8")
        if path.startswith("/api/who/"):
            token = unquote(path.split("/")[-1])
            _, meeting, p = find_participant(token)
            if not p:
                return self.send_body({"erro": "QR inválido"}, code=404)
            return self.send_body({"name": p["name"], "surname": p["surname"],
                                   "email": p["email"], "meeting": meeting["title"]})
        if path == "/manifest.webmanifest":
            return self.send_body(json.dumps({
                "name": "gitAtas", "short_name": "gitAtas",
                "display": "standalone",
                "background_color": "#ffffff", "theme_color": "#111111",
                "icons": [{"src": "/icon.svg", "sizes": "any",
                           "type": "image/svg+xml"}]}),
                "application/manifest+json")
        if path == "/icon.svg":
            return self.send_body(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                '<rect width="100" height="100" rx="20" fill="#111"/>'
                '<circle cx="50" cy="50" r="26" fill="#d33"/></svg>',
                "image/svg+xml")
        if path == "/sw.js":
            return self.send_body(
                "self.addEventListener('fetch',e=>{e.respondWith(fetch(e.request))});",
                "application/javascript")
        if path == "/api/base":
            return self.send_body({"ip": lan_ip()})
        if path == "/api/meetings":
            return self.send_body(sorted(STATE["meetings"].values(),
                                         key=lambda m: -m["created"]))
        if path == "/api/contacts":
            return self.send_body(STATE["contacts"])
        if path.startswith("/api/meeting-by-token/"):
            token = unquote(path.split("/")[-1])
            _, meeting, p = find_participant(token)
            if not p:
                return self.send_body({"erro": "QR inválido"}, code=404)
            return self.send_body({"title": meeting["title"],
                                   "transcript": meeting["transcript"],
                                   "live": meeting.get("live", {})})
        if path.startswith("/api/meetings/"):
            mid = path.split("/")[-1]
            meeting = STATE["meetings"].get(mid)
            if not meeting:
                return self.send_body({"erro": "reunião não encontrada"}, code=404)
            return self.send_body(meeting)
        if path.startswith("/api/export/"):
            name = path.split("/")[-1]
            mid, _, ext = name.rpartition(".")
            meeting = STATE["meetings"].get(mid)
            if not meeting:
                return self.send_body({"erro": "reunião não encontrada"}, code=404)
            text = export_text(meeting)
            if ext == "pdf":
                return self.send_body(make_pdf(text), "application/pdf")
            if ext == "doc":
                html = "<html><head><meta charset='utf-8'></head><body><pre>" + \
                       text.replace("&", "&amp;").replace("<", "&lt;") + "</pre></body></html>"
                return self.send_body(html, "application/msword; charset=utf-8")
            return self.send_body(text, "text/plain; charset=utf-8")
        if path.startswith("/audio/"):
            rel = unquote(path[len("/audio/"):])
            full = os.path.normpath(os.path.join(DATA, rel))
            if (not full.startswith(DATA + os.sep) or not full.endswith(".webm")
                    or not os.path.isfile(full)):
                return self.send_body({"erro": "não encontrado"}, code=404)
            with open(full, "rb") as f:
                return self.send_body(f.read(), mimetypes.guess_type(full)[0] or "audio/webm")
        return self.send_body({"erro": "não encontrado"}, code=404)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if self.blocked(path):
            return
        if path == "/api/meetings":
            data = self.read_json()
            mid = secrets.token_urlsafe(8)
            participants = []
            for p in data.get("participants", []):
                participants.append({
                    "name": p.get("name", ""), "surname": p.get("surname", ""),
                    "email": p.get("email", ""), "token": secrets.token_urlsafe(16),
                    "chunks": 0, "last_seen": None, "confirmed": None})
            meeting = {"id": mid, "title": data.get("title", "Reunião"),
                       "created": time.time(), "participants": participants,
                       "transcript": [], "ata": [], "live": {}}
            with LOCK:
                STATE["meetings"][mid] = meeting
                known = {c["email"] for c in STATE["contacts"]}
                for p in participants:
                    if p["email"] and p["email"] not in known:
                        STATE["contacts"].append({"name": p["name"],
                                                   "surname": p["surname"],
                                                   "email": p["email"]})
                save_state(STATE)
            return self.send_body(meeting)
        if path.startswith("/api/chunk/"):
            token = unquote(path.split("/")[-1])
            query = parse_qs(parsed.query)
            seq = query.get("seq", ["0"])[0]
            rec = query.get("rec", [""])[0]
            rec = rec if rec.isdigit() else ""
            mid, meeting, p = find_participant(token)
            if not p:
                return self.send_body({"erro": "QR inválido"}, code=404)
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            folder = os.path.join(DATA, mid, token)
            os.makedirs(folder, exist_ok=True)
            with LOCK:
                stem = (rec + "-" if rec else "") + f"{int(seq):06d}"
                save_chunk(folder, stem, body)
                p["chunks"] = sum(n.endswith(".webm") for n in os.listdir(folder))
                p["last_seen"] = time.time()
                save_state(STATE)
            return self.send_body({"ok": True, "seq": int(seq)})
        if path.startswith("/api/event/"):
            token = unquote(path.split("/")[-1])
            data = self.read_json()
            mid, meeting, p = find_participant(token)
            if not p:
                return self.send_body({"erro": "QR inválido"}, code=404)
            who = (p["name"] + " " + p["surname"]).strip()
            with LOCK:
                p["last_seen"] = time.time()
                meeting.setdefault("live", {})
                if data.get("type") == "interim":
                    meeting["live"][who] = data.get("text", "")
                elif data.get("type") == "transcript" and data.get("text"):
                    meeting["live"][who] = ""
                    meeting["transcript"].append(
                        {"who": who, "text": data["text"], "at": time.time()})
                    auto_ata(meeting, who, data["text"])
                elif data.get("type") == "confirm":
                    p["confirmed"] = time.time()
                elif data.get("type") == "decision":
                    last = meeting["transcript"][-1]["text"] if meeting["transcript"] else ""
                    meeting["ata"].append({"type": "decisao", "text": last or "Decisão marcada por " + who,
                                           "owner": who, "deadline": "", "at": time.time()})
                save_state(STATE)
            return self.send_body({"ok": True})
        if path.startswith("/api/regen/"):
            mid = path.split("/")[-1]
            data = self.read_json()
            meeting = STATE["meetings"].get(mid)
            if not meeting:
                return self.send_body({"erro": "reunião não encontrada"}, code=404)
            with LOCK:
                for p in meeting["participants"]:
                    if p["email"] == data.get("email"):
                        p["token"] = secrets.token_urlsafe(16)
                        p["confirmed"] = None
                save_state(STATE)
            return self.send_body(meeting)
        if path.startswith("/api/send/"):
            mid = path.split("/")[-1]
            meeting = STATE["meetings"].get(mid)
            if not meeting:
                return self.send_body({"erro": "reunião não encontrada"}, code=404)
            try:
                return self.send_body(send_ata_email(meeting))
            except Exception as e:
                return self.send_body({"ok": False, "erro": str(e)}, code=502)
        if path.startswith("/api/ata/"):
            mid = path.split("/")[-1]
            data = self.read_json()
            meeting = STATE["meetings"].get(mid)
            if not meeting:
                return self.send_body({"erro": "reunião não encontrada"}, code=404)
            with LOCK:
                meeting["ata"].append({"type": data.get("type", "ponto"),
                                       "text": data.get("text", ""),
                                       "owner": data.get("owner", ""),
                                       "deadline": data.get("deadline", ""),
                                       "at": time.time()})
                save_state(STATE)
            return self.send_body({"ok": True})
        return self.send_body({"erro": "não encontrado"}, code=404)


def make_pdf(text):
    """PDF simples, texto puro, sem dependencia."""
    lines = []
    for raw in text.splitlines():
        while len(raw) > 95:
            lines.append(raw[:95]); raw = raw[95:]
        lines.append(raw)
    pages = [lines[i:i+48] for i in range(0, max(len(lines), 1), 48)]
    objects = []
    def esc(s):
        return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    content_ids = []
    for page in pages:
        stream = "BT /F1 11 Tf 48 792 Td 15 TL " + " ".join(
            f"({esc(line.encode('latin-1', 'replace').decode('latin-1'))}) Tj T*"
            for line in page) + " ET"
        objects.append(stream.encode("latin-1", "replace"))
        content_ids.append(len(objects) + 2)
    kids = " ".join(f"{i+3} 0 R" for i in range(len(pages)))
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>",
            f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode()]
    for i, stream in enumerate(objects):
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 842] "
                    f"/Contents {content_ids[i]} 0 R "
                    f"/Resources << /Font << /F1 << /Type /Font /Subtype /Type1 "
                    f"/BaseFont /Helvetica >> >> >> >>".encode())
    for stream in objects:
        objs.append(b"<< /Length " + str(len(stream)).encode() +
                    b" >>\nstream\n" + stream + b"\nendstream")
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += (f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n").encode()
    return bytes(out)


def send_ata_email(meeting):
    """Envia a ata por e-mail se SMTP estiver configurado no ambiente:
    GITATAS_SMTP, GITATAS_SMTP_PORT, GITATAS_SMTP_USER, GITATAS_SMTP_PASS,
    GITATAS_FROM. Sem configuracao, devolve o motivo, sem fingir envio."""
    host = os.environ.get("GITATAS_SMTP")
    if not host:
        return {"ok": False, "erro": "SMTP nao configurado"}
    text = export_text(meeting)
    sent = []
    with smtplib.SMTP(host, int(os.environ.get("GITATAS_SMTP_PORT", "587"))) as smtp:
        smtp.starttls()
        user = os.environ.get("GITATAS_SMTP_USER")
        if user:
            smtp.login(user, os.environ.get("GITATAS_SMTP_PASS", ""))
        for p in meeting["participants"]:
            if not p["email"]:
                continue
            msg = EmailMessage()
            msg["Subject"] = "Ata: " + meeting["title"]
            msg["From"] = os.environ.get("GITATAS_FROM", user or "gitatas@localhost")
            msg["To"] = p["email"]
            msg.set_content(text)
            msg.add_attachment(make_pdf(text), maintype="application",
                               subtype="pdf", filename="ata.pdf")
            smtp.send_message(msg)
            sent.append(p["email"])
    return {"ok": True, "enviados": sent}


def auto_ata(meeting, who, text):
    """Item automatico simples: frase com 'decidido' vira decisao,
    frase com 'eu faco' ou 'fica comigo' vira tarefa do dono da voz."""
    low = text.lower()
    if "decidido" in low or "fica decidido" in low:
        meeting["ata"].append({"type": "decisao", "text": text, "owner": who,
                               "deadline": "", "at": time.time()})
    elif any(w in low for w in ["orçamento", "orcamento", "quanto custa", "preço", "preco"]):
        meeting["ata"].append({"type": "orcamento", "text": text, "owner": who,
                               "deadline": "", "at": time.time(), "done": False})
    elif any(w in low for w in ["cobrar", "cobrança", "cobranca", "fatura", "pagar", "pagamento"]):
        meeting["ata"].append({"type": "cobranca", "text": text, "owner": who,
                               "deadline": "", "at": time.time(), "done": False})
    elif "eu faço" in low or "eu faco" in low or "fica comigo" in low:
        meeting["ata"].append({"type": "tarefa", "text": text, "owner": who,
                               "deadline": "", "at": time.time()})


def export_text(meeting):
    lines = ["ATA: " + meeting["title"], ""]
    lines.append("Participantes:")
    for p in meeting["participants"]:
        lines.append(f"- {p['name']} {p['surname']} <{p['email']}>")
    for kind, label in [("decisao", "Decisões"), ("tarefa", "Tarefas"),
                        ("orcamento", "Orçamentos"), ("cobranca", "Cobranças"),
                        ("ponto", "Pontos em aberto")]:
        items = [a for a in meeting["ata"] if a["type"] == kind]
        lines += ["", label + ":"]
        lines += [f"- {a['text']}" + (f" | {a['owner']}" if a["owner"] else "") +
                  (f" | prazo {a['deadline']}" if a["deadline"] else "")
                  for a in items] or ["- (nenhum)"]
    lines += ["", "Confirmações da ata:"]
    lines += [f"- {p['name']} {p['surname']}: " +
              ("confirmou" if p.get("confirmed") else "não confirmou")
              for p in meeting["participants"]]
    lines += ["", "Transcrição:"]
    lines += [f"{t['who']}: {t['text']}" for t in meeting["transcript"]]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description="gitAtas")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--https", action="store_true",
                    help="https com certificado proprio, para o microfone do celular na rede local")
    args = ap.parse_args()
    server = ThreadingHTTPServer(("0.0.0.0", args.port), Handler)
    scheme = "http"
    if args.https:
        os.makedirs(DATA, exist_ok=True)
        cert = os.path.join(DATA, "cert.pem")
        key = os.path.join(DATA, "key.pem")
        if not os.path.exists(cert):
            subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048",
                            "-keyout", key, "-out", cert, "-days", "365",
                            "-nodes", "-subj", "/CN=gitatas"], check=True,
                           capture_output=True)
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(cert, key)
        server.socket = ctx.wrap_socket(server.socket, server_side=True)
        scheme = "https"
    print(f"gitAtas no ar: {scheme}://localhost:{args.port}")
    print("No celular, use o endereco deste computador na rede Wi-Fi, com a mesma porta.")
    print(f"Reunioes guardadas em: {DATA}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
