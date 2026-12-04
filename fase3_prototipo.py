import argparse
import os

parser = argparse.ArgumentParser(description="Simulacao automatica do prototipo da fase 3")
parser.add_argument("--gravar", action="store_true", help="Exporta MP4; requer FFmpeg")
parser.add_argument("--sem-janela", action="store_true", help="Executa sem janela visivel")
args = parser.parse_args()
if args.sem_janela:
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"
from pathlib import Path
import subprocess
import pygame

pygame.init()
W, H, FPS = 1280, 720, 30
tela = pygame.display.set_mode((W, H))
pygame.display.set_caption("Fase 3 - prototipo automatico")
relogio = pygame.time.Clock()
fonte = pygame.font.Font(None, 26)
grande = pygame.font.Font(None, 36)
base = Path(__file__).parent / "assets/sprites"

def carregar(path, altura):
    imagem = pygame.image.load(str(path)).convert_alpha()
    imagem = imagem.subsurface(imagem.get_bounding_rect()).copy()
    return pygame.transform.smoothscale(imagem, (round(imagem.get_width()*altura/imagem.get_height()), altura))

poses = {nome: carregar(base/"aluno"/(nome+".png"),64)
         for nome in ["parado","andando_01","andando_02","andando_03","andando_04"]}
icones = [carregar(base/"anotacoes"/(nome+".png"),32)
          for nome in ["condicionais","loops","funcoes"]]

def texto(s,x,y,cor=(235,239,248),f=fonte):
    tela.blit(f.render(s,True,cor),(x,y))

def aproximar(a,b,v):
    return min(a+v,b) if a<b else max(a-v,b)

class Fase:
    def __init__(self):
        self.plataforma_x=500
        self.destino_plataforma=500
        self.elevador_y=620
        self.destino_elevador=620
        self.parede_y=130
        self.anotacoes={"condicionais","loops"}
        self.passagem_aberta=False
        self.chamadas=[]
    def mover_plataforma(self,destino):
        self.destino_plataforma=destino
        self.chamadas.append("mover_plataforma")
    def ativar_elevador(self):
        if {"condicionais","loops"} <= self.anotacoes:
            self.destino_elevador=330
            self.chamadas.append("ativar_elevador")
            return True
        return False
    def coletar_anotacao(self):
        if "funcoes" not in self.anotacoes:
            self.anotacoes.add("funcoes")
            self.abrir_passagem()
    def abrir_passagem(self):
        self.passagem_aberta=True
        self.chamadas.append("abrir_passagem")
    def update(self):
        self.plataforma_x=aproximar(self.plataforma_x,self.destino_plataforma,4)
        self.elevador_y=aproximar(self.elevador_y,self.destino_elevador,5)
        if self.passagem_aberta:self.parede_y=aproximar(self.parede_y,-110,4)

fase=Fase()
# Testa a condição de acesso antes de gravar a demonstração.
teste=Fase()
teste.anotacoes={"condicionais"}
assert not teste.ativar_elevador() and teste.destino_elevador==620
assert fase.anotacoes=={"condicionais","loops"}

saida=Path(__file__).parent/"fase-3-simulacao.mp4"
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pixel_format","rgb24",
    "-video_size","1280x720","-framerate",str(FPS),"-i","-","-an","-c:v","libx264",
    "-pix_fmt","yuv420p","-movflags","+faststart",str(saida)],stdin=subprocess.PIPE) if args.gravar else None
x,y=185,620
ultimo_x=x
interrompido = False
for frame in range(540):
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT or (evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE):
            interrompido = True
    if interrompido:
        continue
    t=frame/FPS
    if frame==30:fase.mover_plataforma(260)
    if frame==120:fase.mover_plataforma(520)
    if frame==240:assert fase.ativar_elevador()
    if frame==345:fase.coletar_anotacao()
    fase.update()
    if t<3:
        legenda="1. A alavanca chama a plataforma ate a margem."
        codigo="mover_plataforma(margem)"
    elif t<4:
        x=aproximar(x,305,4)
        legenda="O aluno embarca. Ha outro comando acessivel a bordo."
        codigo="Plataforma parada: aguardando novo acionamento."
    elif t<6.5:
        x=fase.plataforma_x+45
        legenda="2. O segundo acionamento leva a plataforma para o outro lado."
        codigo="mover_plataforma(destino)"
    elif t<8:
        x=aproximar(x,755,5)
        legenda="3. O elevador verifica as duas anotacoes anteriores."
        codigo="if condicionais and loops: ativar_elevador()"
    elif t<10.5:
        x=755
        y=fase.elevador_y
        legenda="Acesso liberado! O elevador sobe levando o aluno."
        codigo="ativar_elevador()"
    elif t<11.5:
        y=330
        x=aproximar(x,900,5)
        legenda="4. Na sala superior, o aluno encontra a anotacao de funcoes."
        codigo="coletar_anotacao()"
    elif t<14:
        legenda="5. A terceira anotacao chama a abertura da parede."
        codigo="coletar_anotacao() -> abrir_passagem()"
    else:
        x=aproximar(x,1080,3)
        legenda="6. A passagem revela a arena do Dikastis."
        codigo="Proxima etapa: implementar a luta final."

    tela.fill((25,29,49))
    for bx in range(0,W,80):
        for by in range(120,620,50):
            pygame.draw.rect(tela,(32,38,60),(bx+(40 if by%100 else 0),by,78,48),1)
    # Terreno inferior, vao e andar superior.
    for rect in [(0,620,240,100),(640,620,640,100),(800,330,480,24)]:
        pygame.draw.rect(tela,(66,74,99),rect)
        pygame.draw.rect(tela,(111,132,165),(rect[0],rect[1],rect[2],7))
    pygame.draw.rect(tela,(13,16,30),(240,647,400,73))
    texto("VAO",420,679,(150,160,185))
    px=round(fase.plataforma_x)
    pygame.draw.line(tela,(72,88,111),(260,640),(640,640),3)
    pygame.draw.rect(tela,(219,167,73),(px,620,120,18),border_radius=4)
    # Alavanca na margem e painel a bordo.
    pygame.draw.rect(tela,(105,116,139),(192,588,29,32),border_radius=3)
    pygame.draw.line(tela,(230,210,170),(206,590),(193 if t<1 else 218,568),6)
    pygame.draw.circle(tela,(241,155,65),(193 if t<1 else 218,568),7)
    pygame.draw.rect(tela,(80,95,120),(px+86,593,24,27),border_radius=3)
    pygame.draw.circle(tela,(92,219,176),(px+98,602),6)
    # Elevador.
    pygame.draw.line(tela,(105,120,146),(720,160),(720,620),4)
    pygame.draw.line(tela,(105,120,146),(790,160),(790,620),4)
    ey=round(fase.elevador_y)
    pygame.draw.rect(tela,(85,191,183),(710,ey,90,17),border_radius=3)
    texto("ELEVADOR",693,645)
    texto("2 anotacoes",696,672,(113,224,187))
    # Dikastis provisório: silhueta, sem representar arte final.
    pygame.draw.ellipse(tela,(11,12,24),(1110,303,120,19))
    pygame.draw.polygon(tela,(91,42,71),[(1167,212),(1123,320),(1213,320)])
    pygame.draw.rect(tela,(17,19,32),(1143,236,48,65),border_radius=8)
    pygame.draw.circle(tela,(17,19,32),(1167,215),25)
    pygame.draw.line(tela,(229,96,130),(1154,215),(1162,215),3)
    pygame.draw.line(tela,(229,96,130),(1172,215),(1180,215),3)
    # Arena fica coberta pela parede até a coleta.
    if not fase.passagem_aberta:
        pygame.draw.rect(tela,(39,43,64),(1045,140,235,190))
    wy=round(fase.parede_y)
    pygame.draw.rect(tela,(119,129,151),(1000,wy,45,200))
    for yy in range(wy+12,wy+200,30):
        pygame.draw.line(tela,(74,86,111),(1003,yy),(1042,yy),3)
    if fase.passagem_aberta:
        texto("DIKASTIS",1118,158,(241,146,168),grande)
        texto("visual provisorio",1100,188,(173,177,195))
    else:
        tela.blit(icones[2],icones[2].get_rect(midbottom=(900,310)))
        texto("FUNCOES",853,250,(233,202,108))
    movendo=abs(x-ultimo_x)>0.1
    nome=f"andando_{int(t/0.12)%4+1:02d}" if movendo else "parado"
    tela.blit(poses[nome],poses[nome].get_rect(midbottom=(round(x),round(y))))
    ultimo_x=x
    # HUD e roteiro da demonstração.
    pygame.draw.rect(tela,(15,18,32),(0,0,W,112))
    texto("FASE 3: FUNCOES | SIMULACAO AUTOMATICA",20,15,(241,220,165),grande)
    for i,nome in enumerate(["condicionais","loops","funcoes"]):
        xx=720+i*180
        tela.blit(icones[i],(xx,17))
        texto(nome,xx+36,22,(111,226,182) if nome in fase.anotacoes else (110,116,140))
    texto(legenda,22,65)
    pygame.draw.rect(tela,(15,18,32),(0,700,W,20))
    texto(codigo,22,115,(132,218,210))
    pygame.display.flip()
    if p is not None:
        p.stdin.write(pygame.image.tobytes(tela,"RGB"))
    elif not args.sem_janela:
        relogio.tick(FPS)
if p is not None:
    p.stdin.close()
    assert p.wait()==0
assert interrompido or (fase.elevador_y==330 and len(fase.anotacoes)==3 and fase.parede_y==-110)
assert interrompido or fase.chamadas==["mover_plataforma","mover_plataforma","ativar_elevador","abrir_passagem"]
pygame.quit()
print("OK: plataforma acionada duas vezes; elevador condicionado; coleta e abertura da passagem.")
