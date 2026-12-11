"""Fase de repetição: ciclos de plataformas, espinhos e retorno ao início."""
from pathlib import Path
import pygame
from professor import Professor
import sons

WORLD = 3660
BASE = Path(__file__).resolve().parent

class PlataformaCiclica:
    def __init__(self,x,y,dx,dy,periodo=6,defasagem=0):
        self.x,self.y=x,y;self.dx,self.dy=dx,dy
        self.periodo=periodo;self.defasagem=defasagem
        self.rect=pygame.Rect(x,y,140,20)
    def atualizar(self,tempo,aluno):
        old=self.rect.copy()
        passageiro=aluno.no_chao and abs(aluno.y-old.top)<=3 and aluno.velocidade_y>=0 and aluno.x+aluno.largura/2>old.left and aluno.x-aluno.largura/2<old.right
        t=((tempo+self.defasagem)%self.periodo)/(self.periodo/2)
        proporcao=t if t<=1 else 2-t
        self.rect.x=round(self.x+self.dx*proporcao)
        self.rect.y=round(self.y+self.dy*proporcao)
        if passageiro:
            aluno.x+=self.rect.x-old.x
            aluno.y=self.rect.top


class FaseDois:
    def __init__(self):
        originais = {
            aberto: pygame.image.load(str(BASE / 'assets/sprites/cenario' / arquivo)).convert_alpha()
            for aberto, arquivo in ((True, 'portal.png'), (False, 'portal_fechado.png'))
        }
        recorte = originais[True].get_bounding_rect(min_alpha=100)
        recorte.union_ip(originais[False].get_bounding_rect(min_alpha=100))
        self.portais = {
            aberto: pygame.transform.smoothscale(imagem.subsurface(recorte), (110, 190))
            for aberto, imagem in originais.items()
        }
        imagem = pygame.image.load(str(BASE / 'assets/sprites/obstaculos/espinhos.png')).convert_alpha()
        self.espinho_im = pygame.transform.smoothscale(imagem, (110, 34))
        self.mascara_espinho = pygame.mask.from_surface(self.espinho_im, 127)
        self.iniciox, self.inicioy = 150, 620
        self.reiniciar()

    def reiniciar(self):
        self.tempo = 0
        self.pisos = [pygame.Rect(0,620,420,100), pygame.Rect(780,620,580,100),
                      pygame.Rect(1500,420,340,22), pygame.Rect(2360,420,WORLD-2360,300)]
        self.manutencao = pygame.Rect(1460,620,280,22)
        self.mecanismos = [PlataformaCiclica(420,620,240,0,6,3),
                           PlataformaCiclica(1360,620,0,-200),
                           PlataformaCiclica(1840,420,170,0),
                           PlataformaCiclica(2150,420,70,0,6,3)]
        self.grupos = [(950,620,0),(1130,620,2),(2480,420,0),(2670,420,2)]
        self.nucleo = pygame.Rect(1660,580,24,30)
        self.nucleo_ativo = True
        self.passou_portal = False
        self.voltas = 0
        self.checkpoint = (150,620)
        self.invulneravel = 0
        self.professor = Professor(3390,420,'loops',numero=2)
        self.professor.liberado = False
        self.porta = pygame.Rect(3500,276,100,144)

    @property
    def portal_im(self):
        return self.portais[self.nucleo_ativo]

    @property
    def superficies(self):
        return self.pisos + [self.manutencao] + [p.rect for p in self.mecanismos]

    def interagir(self, rect_aluno):
        if self.nucleo_ativo and rect_aluno.inflate(50,10).colliderect(self.nucleo):
            self.nucleo_ativo = False
            sons.tocar('acerto')
            return True
        return False

    def portaaberta(self):
        return not self.nucleo_ativo and self.passou_portal and self.professor.resgatado

    def atualizar(self, dt, aluno):
        self.tempo += dt
        self.invulneravel = max(0, self.invulneravel-dt)
        for plataforma in self.mecanismos:
            plataforma.atualizar(self.tempo, aluno)
        aluno.update(dt, sorted(self.superficies,key=lambda r:r.top), WORLD)
        if 790 < aluno.x < 930 and aluno.no_chao:
            self.checkpoint = (820,620)
        if 2370 < aluno.x < 2450 and aluno.no_chao:
            self.checkpoint = (2400,420)
        perigo = any(self.tocou_espinho(aluno.get_rect(),i) for i in range(len(self.grupos)))
        if self.invulneravel <= 0 and (perigo or aluno.get_rect().top > 720):
            self.invulneravel = 1
            return 'dano'
        if aluno.x >= 2940 and not self.passou_portal:
            if self.nucleo_ativo:
                self.voltas += 1
                self.checkpoint = (150,620)
                self.invulneravel = .5
                sons.tocar('portal')
                return 'loop'
            self.passou_portal = True
            self.professor.liberado = True
        if self.portaaberta() and aluno.get_rect().colliderect(self.porta):
            return 'saida'
        return None

    def altura_espinho(self,i):
        t=(self.tempo+self.grupos[i][2])%4
        if t<1.65:f=0
        elif t<1.85:f=(t-1.65)/.2
        elif t<3.8:f=1
        else:f=(4-t)/.2
        return round(34*max(0,min(1,f)))
    def tocou_espinho(self,rect,i):
        x,y,_=self.grupos[i];h=self.altura_espinho(i)
        if not h:return False
        corpo=rect.inflate(-8,-6).clip(pygame.Rect(x,y-h,110,h))
        if corpo.width==0 or corpo.height==0:return False
        return self.mascara_espinho.overlap(pygame.mask.Mask(corpo.size,fill=True),(corpo.x-x,corpo.y-y+h)) is not None

    def desenharceu(self, tela, camerax):
        largura = tela.get_width()
        altura = tela.get_height()
        limiteceu = altura - 100

        corceu = (65, 35, 105)
        corhorizonte = (255, 125, 75)

        for indice in range(30):
            proporcao = indice / 29

            cor = (
                int(corceu[0] + (corhorizonte[0] - corceu[0]) * proporcao),
                int(corceu[1] + (corhorizonte[1] - corceu[1]) * proporcao),
                int(corceu[2] + (corhorizonte[2] - corceu[2]) * proporcao)
            )

            alturafaixa = limiteceu // 30 + 1

            pygame.draw.rect(
                tela,
                cor,
                (0, indice * alturafaixa, largura, alturafaixa)
            )

        posicaosol = int(largura * 0.78 - camerax * 0.04)
        posicaoy = int(altura * 0.55)

        pygame.draw.circle(
            tela,
            (255, 125, 75),
            (posicaosol, posicaoy),
            85
        )

        pygame.draw.circle(
            tela,
            (255, 165, 95),
            (posicaosol, posicaoy),
            70
        )

        pygame.draw.circle(
            tela,
            (255, 215, 145),
            (posicaosol, posicaoy),
            55
        )

        deslocamento = int(camerax * 0.2)

        pygame.draw.polygon(
            tela,
            (120, 65, 100),
            [
                (-300 - deslocamento, limiteceu),
                (100 - deslocamento, 350),
                (450 - deslocamento, limiteceu),
                (800 - deslocamento, 380),
                (1150 - deslocamento, limiteceu),
                (1500, limiteceu)
            ]
        )

        pygame.draw.polygon(
            tela,
            (65, 45, 80),
            [
                (-300 - deslocamento, limiteceu),
                (250 - deslocamento, 430),
                (650 - deslocamento, limiteceu),
                (1000 - deslocamento, 400),
                (1400 - deslocamento, limiteceu),
                (1800, limiteceu)
            ]
        )

    def desenhar(self,tela,camerax):
        c=round(camerax)
        self.desenharceu(tela,c)
        for r in self.pisos:
            rr=r.move(-c,0)
            pygame.draw.rect(tela,(67,56,66),rr,border_radius=3 if r.height<30 else 0)
            pygame.draw.rect(tela,(131,157,137),(rr.x,rr.y,rr.width,6))
        # Pequeno corredor de manutenção abaixo do caminho principal.
        pygame.draw.rect(tela,(52,40,54),(1530-c,540,210,80),border_radius=5)
        rr=self.manutencao.move(-c,0)
        pygame.draw.rect(tela,(82,72,80),rr,border_radius=3)
        pygame.draw.rect(tela,(132,119,123),(rr.x,rr.y,rr.width,5))
        for plat in self.mecanismos:
            rr=plat.rect.move(-c,0)
            pygame.draw.rect(tela,(52,76,91),rr,border_radius=4)
            pygame.draw.rect(tela,(117,192,164),(rr.x,rr.y,rr.width,5),border_radius=3)
            for x in range(rr.x+12,rr.right-6,25):pygame.draw.line(tela,(70,100,111),(x,rr.y+10),(x+10,rr.y+10),2)
        for i,(x,y,_) in enumerate(self.grupos):
            h=self.altura_espinho(i)
            pygame.draw.rect(tela,(40,34,45),(x-4-c,y-4,118,9),border_radius=3)
            pygame.draw.line(tela,(121,107,116),(x-c,y-3),(x+110-c,y-3),2)
            if h:
                clip=tela.get_clip();tela.set_clip(pygame.Rect(x-c,y-h,110,h).clip(clip))
                tela.blit(self.espinho_im,(x-c,y-h));tela.set_clip(clip)
        # Componente de manutenção discreto; o efeito só indica a interação de perto.
        rr=self.nucleo.move(-c,0)
        pygame.draw.rect(tela,(84,73,82),rr,border_radius=2)
        pygame.draw.rect(tela,(124,110,118),rr,2,border_radius=2)
        pygame.draw.line(tela,(145,124,134),(rr.x+6,rr.y+10),(rr.right-6,rr.y+10),2)
        pygame.draw.circle(tela,(136,99,126) if self.nucleo_ativo else (85,143,121),(rr.centerx,rr.y+21),3)
        tela.blit(self.portal_im,self.portal_im.get_rect(midbottom=(2980-c,420)))
        pygame.draw.ellipse(tela,(161,100,179) if self.nucleo_ativo else (113,216,171),
                            (2920-c,220,120,200),2)
        imagem = self.professor.imagens['livre' if self.professor.resgatado else 'amarrado']
        tela.blit(imagem,imagem.get_rect(midbottom=(3390-c,420)))


# Compatibilidade com demonstrações que reutilizam o background original.
fasedois = FaseDois
