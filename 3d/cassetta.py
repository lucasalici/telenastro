import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comune import *
def X(u): return (u-200)/40
def Z(v): return (130-v)/40
def R(x,y,w,h,r): return rett(X(x+w/2),Z(y+h/2),w/40,h/40,r/40)
def studio(sc):
    mondo(sc,(.75,.74,.72,1),(.2,.18,.15,1),.6)
    luce('chiave',(-12,-20,14),(10,10),3000)
    luce('striscia',(16,-10,6),(2,14),700)
    luce('riempi',(4,-22,-6),(12,6),400,(1,.93,.82))
def taglia(o,c):
    m=o.modifiers.new('b','BOOLEAN'); m.operation='DIFFERENCE'; m.object=c; m.solver='EXACT'
    o.modifiers.move(len(o.modifiers)-1,0); c.hide_render=True; c.hide_viewport=True
def cassetta():
    sc=reset()
    guscio=mat('guscio','141312',.32,coat=.3,bump=.25,scala=45)
    carta=mat('carta','dedad1',.75,bump=.35,scala=30)
    bianco=mat('bianco','f4f2ec',.7,bump=.3,scala=34)
    nero=mat('nero','0c0b0a',.55,bump=.2,scala=30)
    fumo=mat('fumo','46413c',.2,coat=.6,bump=.08,scala=40)
    acciaio=mat('acciaio','c9ccd2',.25,metal=1)
    buio=mat('buio','070605',.35)
    corpo=prisma('corpo',R(6,14,388,236,14),0,1.0,guscio,.13,5)
    finestra=R(72,90,256,72,10)
    taglia(corpo,prisma('buco',finestra,-1,.45,guscio))
    prisma('fondo',finestra,.44,.6,buio)
    foglio=prisma('foglio',R(26,30,348,164,7),-.035,.05,carta,.01,2)
    taglia(foglio,prisma('buco2',finestra,-1,.5,carta))
    prisma('fascia',R(26,30,348,50,7),-.045,.02,bianco,.008,2)
    prisma('striscia',R(110,167,256,22,3),-.048,.02,nero,.008,2)
    for u in (30,330):
        for v in (96,104,112): prisma('riga',R(u,v-1.2,40,2.6,1),-.047,.02,nero)
    # labbro lucido attorno alla finestra
    cu=bpy.data.curves.new('l','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.055; cu.bevel_resolution=6
    sp=cu.splines.new('POLY'); sp.points.add(len(finestra)-1)
    for p,(x,z) in zip(sp.points,finestra): p.co=(x,-.04,z,1)
    sp.use_cyclic_u=True; l=bpy.data.objects.new('l',cu); bpy.context.collection.objects.link(l); cu.materials.append(fumo)
    testa=prisma('testa',[(X(u),Z(v)) for u,v in ((86,250),(102,204),(298,204),(314,250))],-.22,.3,fumo,.07,4)
    for u,v,r in ((128,234,7),(160,226,6),(240,226,6),(272,234,7)):
        cilindro('foro',(X(u),-.225,Z(v)),r/40,.03,buio,.008)
        anello=[(X(u)+(r+.6)/40*math.cos(a/32*6.2832),Z(v)+(r+.6)/40*math.sin(a/32*6.2832)) for a in range(32)]
        cilindro('bordo',(X(u),-.215,Z(v)),(r+2)/40,.03,guscio,.012)
    for u,v,y in ((20,28,0),(380,28,0),(20,236,0),(380,236,0),(200,214,-.22)):
        cilindro('sede',(X(u),y-.0,Z(v)),8.5/40,.03,buio,.01)
        cilindro('vite',(X(u),y-.04,Z(v)),6.2/40,.07,acciaio,.03)
        prisma('t1',R(u-4,v-.9,8,1.8,.6),y-.078,y-.07,buio); prisma('t2',R(u-.9,v-4,1.8,8,.6),y-.078,y-.07,buio)
    studio(sc); camera(sc,-5,5,-3.25,3.25,1200,48,'cassetta.png')
def bobina():
    sc=reset()
    avorio=mat('avorio','f1ead6',.3,coat=.3); buio=mat('buio','0b0908',.4); giallo=mat('g','ffcf00',.3,coat=.4)
    c=cilindro('disco',(0,0,0),1.0,.25,avorio,.07,seg=96)
    cilindro('centro',(0,-.14,0),.63,.06,giallo,.025)
    cilindro('foro',(0,-.175,0),.44,.02,buio,.005)
    for i in range(6):
        a=i*math.pi/3
        p=[(x*math.cos(a)-z*math.sin(a),x*math.sin(a)+z*math.cos(a)) for x,z in rett(.47,0,.26,.17,.04,3)]
        prisma('dente',p,-.23,-.12,avorio,.025,2)
    mondo(sc,(.9,.9,.9,1),(.55,.52,.46,1),.85); luce('su',(0,-14,3),(12,12),700)
    camera(sc,-1.02,1.02,-1.02,1.02,200,48,'bobina.png')
def tasto(nome,hexc,w,h):
    sc=reset()
    m=mat(nome,hexc,.34,coat=.25,bump=.12,scala=40); sotto=mat('s','16130f',.5)
    prisma('base',rett(0,-.09,w,h,.16),.25,.9,sotto,.07,4)
    prisma('cappello',rett(0,.07,w-.06,h-.2,.14),-.22,.3,m,.16,7)
    mondo(sc,(.8,.79,.76,1),(.22,.19,.15,1),.6); luce('chiave',(-6,-12,11),(8,8),1750); luce('lato',(10,-8,1),(1.5,8),300)
    camera(sc,-w/2-.02,w/2+.02,-h/2-.11,h/2+.02,int(w*130),32,f'{nome}.png')
if 'soltasti' not in sys.argv: cassetta(); bobina()
tasto('crema','ece6d2',1.6,1.2); tasto('giallo','ffcb00',1.6,1.2); tasto('rosa','ee6f9b',1.6,1.2)
