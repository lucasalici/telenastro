import base64, glob
from playwright.sync_api import sync_playwright
import os
QUI=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(QUI)+'/'
# rigenera icone, anteprima e screenshot. Serve: npm i @fontsource/permanent-marker @fontsource/archivo-black @fontsource/space-mono (in 3d/)
def icona(pad=0, raggio=110):
    s=1-pad*2/512
    bars=''.join(f'<rect x="{136+i*40}" y="180" width="41" height="170" fill="{c}"/>' for i,c in enumerate(['#d9d6cf','#3cc8d8','#4f9d45','#f0709a','#e8432c','#3c5be8']))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="{raggio}" fill="#14110f"/>
<g transform="translate({pad} {pad}) scale({s})"><path d="M335 135L425 48" stroke="#f3e6cf" stroke-width="12" stroke-linecap="round"/><circle cx="428" cy="45" r="20" fill="#f0709a"/>
<circle cx="256" cy="262" r="178" fill="#fbd500"/><rect x="96" y="150" width="320" height="230" rx="110" fill="#050505" stroke="#f3e6cf" stroke-width="6"/>
<clipPath id="c"><path d="M150 195Q256 172 362 195Q380 265 362 335Q256 358 150 335Q132 265 150 195Z"/></clipPath><g clip-path="url(#c)">{bars}</g>
<rect x="166" y="420" width="180" height="52" rx="14" fill="#fbd500"/><circle cx="212" cy="446" r="13" fill="#14110f"/><circle cx="300" cy="446" r="13" fill="#14110f"/></g></svg>'''
open(R+'icons/favicon.svg','w').write(icona())
def font(f,n):
    p=glob.glob(f'{QUI}/node_modules/@fontsource/{n}/files/{n}-latin-{"700" if f=="700" else "400"}-normal.woff2')[0]
    return base64.b64encode(open(p,'rb').read()).decode()
CSS=''.join(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff2;base64,{font(w,n)})}}" for fam,n,w in [('Permanent Marker','permanent-marker','400'),('Archivo Black','archivo-black','400'),('Space Mono','space-mono','400'),('Space Mono','space-mono','700')])
stub="window.YT={Player:function(){}}"
with sync_playwright() as w:
    b=w.chromium.launch()
    def svgpng(svg,n,path,trasp=True):
        g=b.new_page(viewport={'width':n,'height':n})
        g.set_content(f'<style>body{{margin:0}}svg{{display:block;width:{n}px;height:{n}px}}</style>{svg}')
        g.screenshot(path=path,omit_background=trasp);g.close()
    svgpng(icona(),192,R+'icons/icon-192.png'); svgpng(icona(),512,R+'icons/icon-512.png')
    svgpng(icona(55,0),512,R+'icons/icon-maskable-512.png',False); svgpng(icona(20,0),180,R+'icons/apple-touch-icon.png',False)
    def pagina(W,H):
        g=b.new_page(viewport={'width':W,'height':H})
        g.route('**/iframe_api',lambda r:r.fulfill(body=stub,content_type='text/javascript'))
        g.route('**/gc.zgo.at/**',lambda r:r.abort())
        g.goto('file://'+R+'index.html');g.wait_for_timeout(1200);return g
    g=pagina(390,844); g.screenshot(path=R+'docs/screenshot.png'); 
    g.add_style_tag(content='html,body{background:transparent!important}body::before{display:none!important}.mobile>.pezzo,h1,.tasti,form,#msg,ol{visibility:hidden}');tv=g.locator('.tv').screenshot(omit_background=True)
    g.add_style_tag(content='.tv{visibility:hidden}');cas=g.locator('#cassetta').screenshot(omit_background=True); g.close()
    u=lambda x:'data:image/png;base64,'+base64.b64encode(x).decode()
    for W,H,path,typ in [(1200,630,R+'og-image.png','png'),(960,504,QUI+'/card.jpg','jpeg')]:
        g=b.new_page(viewport={'width':1200,'height':630},device_scale_factor=W/1200)
        g.set_content(f'''<style>{CSS}body{{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;background:#f3e6cf radial-gradient(#14110f22 1.5px,transparent 2px) 0 0/10px 10px;color:#14110f}}
h1{{position:absolute;left:60px;top:70px;margin:0;font:74px 'Archivo Black';text-shadow:5px 5px 0 #fbd500,10px 10px 0 #f0709a}}
p{{position:absolute;left:62px;top:170px;margin:0;font:30px/1.4 'Permanent Marker'}}
.t{{position:absolute;right:50px;top:35px;height:565px}}.c{{position:absolute;left:80px;bottom:35px;width:400px;transform:rotate(-4deg)}}</style>
<h1>TELENASTRO</h1><p>Una piccola TV, una musicassetta<br>e musica da YouTube</p><img class="t" src="{u(tv)}"><img class="c" src="{u(cas)}">''')
        g.wait_for_timeout(500);g.screenshot(path=path,type=typ,**({'quality':88} if typ=='jpeg' else {}));g.close()
