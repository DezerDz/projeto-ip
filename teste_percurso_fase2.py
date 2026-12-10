import os,sys
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
import pygame,subprocess
from pathlib import Path
from partida import Partida
W,H=1280,720
pygame.init();tela=pygame.display.set_mode((W,H));partida=Partida(W,H)
partida.colecao.adicionar('condicionais');partida.entrar_fase2()
class Teclas:
    direcao=0
    def __getitem__(self,k):
        return self.direcao>0 if k in (pygame.K_d,pygame.K_RIGHT) else self.direcao<0 if k in (pygame.K_a,pygame.K_LEFT) else False
teclas=Teclas();pygame.key.get_pressed=lambda:teclas
class Adaptador:
    @property
    def a(self):return partida.aluno
    @property
    def vidas(self):return partida.vidas
    @property
    def quedas(self):return 3-partida.vidas
    @property
    def salvo(self):return partida.fase2.professor.resgatado
    @property
    def fim(self):return partida.fase_atual==3 or partida.estado=='derrota'
    def __getattr__(self,k):return getattr(partida.fase2,k)
    def update(self,dt,direcao=0,pular=False,interagir=False):
        teclas.direcao=direcao
        if pular:partida.tratar_tecla(pygame.K_SPACE)
        if interagir:partida.tratar_tecla(pygame.K_e)
        partida.atualizar(dt)
    def draw(self,tela):partida.desenhar(tela)
f=Adaptador();dt=1/60
record='--gravar' in sys.argv
out=Path(__file__).resolve().with_name('fase2-demonstracao.mp4')
p=None;frame=0;danos_esperados=0;permitir_dano=False
if record:p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pixel_format','rgb24','-video_size','1280x720','-framerate','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
def passo(d=0,j=False,e=False):
 global frame
 f.update(dt,d,j,e)
 assert permitir_dano or f.quedas==danos_esperados,('dano',frame,f.a.x,f.a.y,f.tempo)
 if record:
  f.draw(tela)
  if frame%2==0:p.stdin.write(pygame.image.tobytes(tela,'RGB'))
 frame+=1

def pausa(seg):
 for _ in range(round(seg*60)):passo()

def esperar(cond,limite=900):
 n=0
 while not cond() and n<limite:passo();n+=1
 assert cond(),('espera',f.a.x,f.a.y,f.tempo)

def andar(x):
 n=0
 while abs(f.a.x-x)>4 and n<700:
  passo(1 if f.a.x<x else -1);n+=1
 assert abs(f.a.x-x)<=4,('andar',x,f.a.x,f.a.y)

def salto(destino,y=None,movel=None):
 esperar(lambda:f.a.no_chao)
 passo(0,True)
 n=0
 while not f.a.no_chao and n<150:
  x=movel.rect.centerx if movel else destino
  d=0 if abs(f.a.x-x)<4 else 1 if f.a.x<x else -1
  passo(d);n+=1
 assert f.a.no_chao,('nao pousou',destino,f.a.x,f.a.y)
 if y is not None:assert abs(f.a.y-y)<1,('pouso',destino,y,f.a.x,f.a.y)
 if movel:assert movel.rect.left-5<f.a.x<movel.rect.right+5,('plataforma',f.a.x,movel.rect)

def seguro(i):esperar(lambda:(f.tempo+f.grupos[i][2])%4<.18)

def percurso(quebrar):
 global permitir_dano,danos_esperados
 pausa(2)
 andar(390)
 ferry=f.mecanismos[0]
 esperar(lambda:ferry.rect.x<=440)
 n=0
 while not(f.a.no_chao and f.a.x>ferry.rect.left+35 and abs(f.a.y-ferry.rect.top)<2) and n<100:
  passo(1);n+=1
 assert n<100
 esperar(lambda:ferry.rect.x>=645)
 andar(910)
 if not quebrar:
  esperar(lambda:2.1<f.tempo%4<2.3)
  permitir_dano=True
  while f.quedas==0:passo(1)
  permitir_dano=False;danos_esperados=1
  assert f.vidas==2
  pausa(1.3);andar(910)
 seguro(0);andar(1090);seguro(1);andar(1320)
 elevador=f.mecanismos[1]
 esperar(lambda:elevador.rect.top>=590)
 salto(1420,movel=elevador)
 if quebrar:
  andar(1645);esperar(lambda:f.a.no_chao)
  passo(e=True);assert not f.nucleo_ativo
  pausa(1.5)
  andar(1500)
  esperar(lambda:elevador.rect.top>=590)
  salto(1420,movel=elevador)
 esperar(lambda:elevador.rect.top<=450)
 salto(1550,420)
 andar(1790)
 a,b=f.mecanismos[2:]
 esperar(lambda:a.rect.left<1880)
 salto(None,420,a)
 if record:
  f.draw(tela);pygame.image.save(tela,str(out.with_suffix('.png')))
 esperar(lambda:150<b.rect.centerx-f.a.x<245)
 salto(None,420,b)
 salto(2410,420)
 andar(2430);seguro(2);andar(2620);seguro(3)
 if not quebrar:
  while f.voltas==0:passo(1)
  assert f.a.x==150 and f.vidas==2
 else:
  andar(3370);pausa(1);passo(e=True);assert f.salvo
  pausa(2)
  while not f.fim:passo(1)
  pausa(3)

try:
 percurso(False)
 print('Primeira travessia completa; portal retornou sem retirar outra vida.',flush=True)
 percurso(True)
 assert partida.fase_atual==3 and partida.fase3.vidas==2
 assert partida.fase3.anotacoes=={'condicionais','loops'}
 assert f.fim and f.salvo and f.voltas==1 and not f.nucleo_ativo and f.quedas==1
 print('OK: quatro plataformas moveis, espinhos obrigatorios alternados, desvio inferior e resgate. Duracao:',frame/60,flush=True)
finally:
 if p:p.stdin.close();p.wait()
 pygame.quit()
