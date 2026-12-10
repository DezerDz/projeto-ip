"""Fase de funções: mecanismos acionáveis, travessias e confronto final."""
from pathlib import Path
import argparse
import math
import pygame
from aluno import Aluno
from interface import Interface
from combate_dikastis import CombateDikastis
import sons

ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT, WORLD = 1280, 720, 4260
DT = 1 / 60


def toward(value, target, step):
    return min(value + step, target) if value < target else max(value - step, target)


class MovingPlatform:
    def __init__(self, x, y, width, destination, speed):
        self.start = (x, y)
        self.end = destination
        self.x, self.y = float(x), float(y)
        self.target = self.start
        self.width = width
        self.speed = speed

    @property
    def rect(self):
        return pygame.Rect(round(self.x), round(self.y), self.width, 20)

    @property
    def moving(self):
        return (self.x, self.y) != self.target

    def update(self, dt, aluno):
        old = self.rect
        rider = (abs(aluno.y - old.top) <= 3 and aluno.no_chao
                 and aluno.x + aluno.largura / 2 > old.left
                 and aluno.x - aluno.largura / 2 < old.right
                 and aluno.velocidade_y >= 0)
        old_x, old_y = self.x, self.y
        self.x = toward(self.x, self.target[0], self.speed * dt)
        self.y = toward(self.y, self.target[1], self.speed * dt)
        if rider:
            aluno.x += self.x - old_x
            # Colisão usa Rect inteiro; alinhar evita perder o apoio por arredondamento.
            aluno.y = self.rect.top
        return rider


class Fase3:
    def __init__(self, anotacoes=(), vidas=3):
        self.interface = Interface()
        self.inventario_inicial = set(anotacoes)
        self.vidas_iniciais = vidas
        self.font = pygame.font.Font(None, 25)
        self.title = pygame.font.Font(None, 44)
        self.small = pygame.font.Font(None, 20)
        self.icons = {}
        for nome in ("condicionais", "loops", "funcoes"):
            im = pygame.image.load(str(ROOT / "assets/sprites/anotacoes" / (nome + ".png"))).convert_alpha()
            im = im.subsurface(im.get_bounding_rect())
            self.icons[nome] = pygame.transform.smoothscale(im, (30, 36))
        self.boss_sprites = {}
        for estado in ("normal", "dano", "ataque"):
            im = pygame.image.load(str(ROOT / f"assets/sprites/boss/dikastis_{estado}.png")).convert_alpha()
            im = im.subsurface(im.get_bounding_rect())
            self.boss_sprites[estado] = pygame.transform.smoothscale(
                im, (round(im.get_width() * 174 / im.get_height()), 174))
        self.boss = self.boss_sprites["normal"]
        arte = pygame.image.load(str(ROOT / "assets/sprites/telas/vitoria.png")).convert_alpha()
        arte = arte.subsurface(arte.get_bounding_rect())
        proporcao = min(720 / arte.get_width(), 445 / arte.get_height())
        self.arte_vitoria = pygame.transform.smoothscale(
            arte, (round(arte.get_width()*proporcao), round(arte.get_height()*proporcao)))
        self.reiniciar()

    def reiniciar(self):
        self.interface.iniciar_fase()
        self.aluno = Aluno(220, 620)
        self.anotacoes = set(self.inventario_inicial)
        self.plataforma = MovingPlatform(820, 620, 140, (460, 620), 185)
        self.elevador = MovingPlatform(3250, 620, 110, (3250, 340), 115)
        self.elevador_subida = MovingPlatform(1220, 620, 140, (1220, 340), 145)
        self.elevador_descida = MovingPlatform(2440, 340, 140, (2440, 620), 145)
        self.plataforma_extra = MovingPlatform(1960, 340, 140, (1540, 340), 200)
        self.pisos = [pygame.Rect(0, 620, 460, 100),
                      pygame.Rect(1000, 620, 220, 100),
                      pygame.Rect(3340, 340, 920, 380),
                      pygame.Rect(1360, 340, 180, 22),
                      pygame.Rect(2100, 340, 140, 22),
                      pygame.Rect(2360, 340, 80, 22),
                      pygame.Rect(2580, 620, 200, 100),
                      pygame.Rect(2940, 550, 160, 170),
                      pygame.Rect(3160, 620, WORLD - 3160, 100)]
        # Estes limites são desenhados e usados na colisão: a parede não é só visual.
        self.limites = [pygame.Rect(3228, 230, 18, 110),
                        pygame.Rect(WORLD - 18, 190, 18, 430)]
        self.tempo_vitoria = 0.0
        self.vidas = self.vidas_iniciais
        self.checkpoint = (220, 620)
        self.parede_y = 0.0
        self.passagem_aberta = False
        self.estado = "jogando"
        self.camera = 0
        self.tempo = 0
        self.mensagem = ""
        self.aviso_tempo = 0
        self.log = []
        self.combate = CombateDikastis()
        self.consultando_nota = False

    def avisar(self, texto):
        self.mensagem = texto
        self.aviso_tempo = 3

    def mover_plataforma(self):
        if self.plataforma.moving:
            return False
        if self.plataforma.target == self.plataforma.end:
            self.plataforma.target = (880, 620)
        else:
            self.plataforma.target = self.plataforma.end
        sons.tocar("mecanismo")
        self.log.append("plataforma")
        return True

    def mover_plataforma_extra(self):
        plataforma = self.plataforma_extra
        if plataforma.moving:
            return False
        plataforma.target = (plataforma.start if plataforma.target == plataforma.end
                              else plataforma.end)
        sons.tocar("mecanismo")
        self.log.append("plataforma_extra")
        return True

    def acionar_elevador(self, elevador):
        if elevador.moving:
            return False
        elevador.target = (elevador.start if elevador.target == elevador.end else elevador.end)
        sons.tocar("mecanismo")
        return True

    def perto_elevador(self, elevador):
        a = self.aluno
        return (abs(a.x - elevador.rect.centerx) < 150
                and any(abs(a.y - y) < 25 for y in
                        (elevador.y, elevador.start[1], elevador.end[1])))

    def ativar_elevador(self):
        if not {"condicionais", "loops"} <= self.anotacoes:
            self.avisar("Faltam anotações: resgate os dois professores primeiro.")
            sons.tocar("erro")
            self.log.append("elevador_bloqueado")
            return False
        if not self.acionar_elevador(self.elevador):
            return False
        self.log.append("elevador")
        return True

    def coletar_anotacao(self):
        if "funcoes" in self.anotacoes:
            return False
        if not {"condicionais", "loops"} <= self.anotacoes:
            self.avisar("Complete as duas fases anteriores.")
            return False
        self.anotacoes.add("funcoes")
        sons.tocar("coleta")
        self.log.append("coleta")
        self.abrir_passagem()
        return True

    def abrir_passagem(self):
        self.passagem_aberta = True
        sons.tocar("passagem")
        self.log.append("parede")

    @property
    def wall(self):
        return pygame.Rect(3760, round(self.parede_y), 55, 340)

    def interagir(self):
        a = self.aluno
        # Uma alavanca na entrada; o segundo comando fica a bordo.
        if abs(a.y - 620) < 25 and abs(a.x - 410) < 80:
            self.mover_plataforma()
        elif abs(a.y - self.plataforma.y) < 5 and self.plataforma.rect.left < a.x < self.plataforma.rect.right:
            self.mover_plataforma()
        elif self.perto_elevador(self.elevador_subida):
            if self.acionar_elevador(self.elevador_subida):
                self.log.append("subida")
        elif self.perto_elevador(self.elevador_descida):
            if self.acionar_elevador(self.elevador_descida):
                self.log.append("descida")
        elif (abs(a.x - 1490) < 65 and abs(a.y - 340) < 25
              or self.plataforma_extra.rect.left < a.x < self.plataforma_extra.rect.right
              and abs(a.y - self.plataforma_extra.y) < 5):
            self.mover_plataforma_extra()
        elif (abs(a.x - self.elevador.rect.centerx) < 90
              and (abs(a.y - self.elevador.y) < 25
                   or abs(a.y - 620) < 25 or abs(a.y - 340) < 25)):
            self.ativar_elevador()
        elif abs(a.x - 3540) < 70 and abs(a.y - 340) < 25:
            self.coletar_anotacao()

    def perder_vida(self):
        self.vidas -= 1
        sons.tocar("morreu")
        self.log.append("queda")
        if self.vidas <= 0:
            self.estado = "derrota"
            return
        self.aluno.x, self.aluno.y = self.checkpoint
        self.aluno.velocidade_x = self.aluno.velocidade_y = 0
        self.aluno.no_chao = False

    def update(self, dt, keys=(), esquerda=False, direita=False):
        if pygame.K_h in keys:
            self.interface.controles_abertos = not self.interface.controles_abertos
        if pygame.K_r in keys:
            self.reiniciar()
            return
        self.tempo += dt
        self.aviso_tempo = max(0, self.aviso_tempo - dt)
        if self.estado == "dissolvendo":
            self.tempo_vitoria += dt
            if self.tempo_vitoria >= 1.6:
                self.estado = "vitoria"
                self.log.append("vitoria")
                sons.tocar("vitoria")
            return
        if self.estado in ("derrota", "vitoria"):
            return
        if self.estado == "arena" and pygame.K_e in keys:
            self.estado = "combate"
            sons.tocar("ataque")
            self.aluno.x, self.aluno.y = 3960, 340
            self.aluno.no_chao = True
            self.aluno.sprite_atual = "parado"
            self.aluno.velocidade_x = self.aluno.velocidade_y = 0
            return
        if self.estado == "combate":
            self.combate.atualizar(dt)
            if self.vidas == 0 and self.combate.estado == "resultado":
                self.estado = "derrota"
                return
            if pygame.K_TAB in keys and self.combate.estado == "pergunta":
                self.consultando_nota = not self.consultando_nota
            if pygame.K_RETURN in keys:
                self.combate.continuar()
                self.consultando_nota = False
                if self.combate.estado == "vitoria":
                    self.estado = "dissolvendo"
                    self.tempo_vitoria = 0.0
                return
            opcoes = ((pygame.K_1, pygame.K_KP1), (pygame.K_2, pygame.K_KP2), (pygame.K_3, pygame.K_KP3))
            for indice, atalhos in enumerate(opcoes):
                if any(k in keys for k in atalhos):
                    acerto = self.combate.responder(indice)
                    if acerto is not None:
                        sons.tocar("acerto" if acerto else "erro")
                    if acerto is False:
                        sons.tocar("ataque")
                        self.vidas = max(0, self.vidas - 1)

                    if acerto is not None:
                        self.consultando_nota = False
            return
        a = self.aluno
        if pygame.K_e in keys:
            self.interagir()
        if any(k in keys for k in (pygame.K_SPACE, pygame.K_w, pygame.K_UP)):
            a.pular()
        self.plataforma.update(dt, a)
        self.elevador.update(dt, a)
        self.plataforma_extra.update(dt, a)
        self.elevador_subida.update(dt, a)
        self.elevador_descida.update(dt, a)
        if self.passagem_aberta:
            self.parede_y = toward(self.parede_y, -360, 140 * dt)
        superficies = self.pisos + [p.rect for p in (self.plataforma, self.plataforma_extra, self.elevador, self.elevador_subida, self.elevador_descida)]
        # A mesma física do aluno, com entrada explícita para testes reproduzíveis.
        a.velocidade_x = (int(direita) - int(esquerda)) * 340
        if a.velocidade_x:
            a.olhando_direita = a.velocidade_x > 0
        a.aplicar_gravidade(dt)
        old_bottom = a.y
        a.x += a.velocidade_x * dt
        a.bloquear_paredes([self.wall] + self.pisos + self.limites)
        a.y += a.velocidade_y * dt
        a.checar_colisao(old_bottom, sorted(superficies, key=lambda r: r.top))
        a.limitar_bordas(WORLD)
        a.atualizar_animacao(dt)
        if a.no_chao and 1060 < a.x < 1260 and a.y == 620:
            self.checkpoint = (1100, 620)
        elif a.no_chao and 1380 < a.x < 1530 and a.y == 340:
            self.checkpoint = (1420, 340)
        elif a.no_chao and 2600 < a.x < 2760 and a.y == 620:
            self.checkpoint = (2660, 620)
        elif a.no_chao and 3160 < a.x < 3300 and a.y == 620:
            self.checkpoint = (3200, 620)
        if a.get_rect().top > HEIGHT + 40:
            self.perder_vida()
        if (self.estado == "jogando" and a.x > 3910 and a.y <= 345
                and self.passagem_aberta and self.wall.bottom < 240):
            self.estado = "arena"
            self.log.append("arena")
        self.camera = max(0, min(WORLD - WIDTH, a.x - 440))

    def text(self, tela, s, xy, color=(231,235,244), font=None):
        tela.blit((font or self.font).render(s, True, color), xy)

    def draw(self, tela):
        c = round(self.camera)
        # Paleta de biblioteca arcana: mecanismos turquesa e luz âmbar.
        tela.fill((20, 25, 43))
        for x in range(-100, WORLD, 180):
            xx = x - int(c * 0.35)
            pygame.draw.rect(tela, (31,39,60), (xx,145,110,485), border_radius=45)
            pygame.draw.rect(tela, (43,54,76), (xx+7,152,96,470), 2, border_radius=43)
            for yy in (250,390,530):
                pygame.draw.line(tela,(40,49,69),(xx+10,yy),(xx+100,yy),2)
        def rect(color, r, radius=0):
            pygame.draw.rect(tela,color,pygame.Rect(r).move(-c,0),border_radius=radius)
        for p in self.pisos:
            rect((58,65,83),p)
            rect((118,126,140),(p.x,p.y,p.width,8))
            for bx in range(p.left, p.right, 90):
                rect((43,50,69),(bx,p.y+14,2,p.height-14))
        for limite in self.limites:
            rect((91, 109, 135), limite, 3)
            rect((158, 186, 203), (limite.x, limite.y, limite.width, 6))
        # Estrutura do elevador com viga e encaixe no andar superior.
        rect((71, 90, 111), (3228, 190, 138, 12), 3)
        rect((118, 126, 140), (3340, 340, 150, 12))
        # Vão e trilhos.
        for yy in (646,656):
            pygame.draw.line(tela,(70,85,106),(460-c,yy),(1000-c,yy),3)
        for rail_x in (3256,3348):
            rect((71,90,111),(rail_x,190,6,447))
        for mecanismo in (self.elevador_subida, self.elevador_descida):
            topo = min(mecanismo.start[1], mecanismo.end[1]) - 75
            fundo = max(mecanismo.start[1], mecanismo.end[1]) + 20
            for trilho in (mecanismo.start[0]+6, mecanismo.start[0]+mecanismo.width-6):
                rect((71, 90, 111), (trilho, topo, 5, fundo-topo))
            rect((118, 126, 140), (mecanismo.start[0]-8, topo, mecanismo.width+16, 10), 3)
        for p in (self.plataforma,self.plataforma_extra,self.elevador,self.elevador_subida,self.elevador_descida):
            rect((71,204,190),p.rect,5)
            rect((153,247,220),(p.rect.left+6,p.rect.top+2,p.width-12,4),2)
            rect((39,85,98),(p.rect.left+10,p.rect.top+12,p.width-20,8),3)
        # Manetes e painel a bordo.
        for lx,ly in ((410,620),(1490,340),(self.plataforma.rect.centerx,round(self.plataforma.y)),(self.plataforma_extra.rect.centerx,round(self.plataforma_extra.y))):
            rect((85,100,119),(lx-12,ly-28,24,28),3)
            tip=(lx+10-c,ly-53)
            pygame.draw.line(tela,(206,212,209),(lx-c,ly-27),tip,5)
            pygame.draw.circle(tela,(241,181,77),tip,6)
        # Botões de chamada nos dois andares de cada elevador.
        for mecanismo in (self.elevador_subida, self.elevador_descida):
            for y in (mecanismo.start[1], mecanismo.end[1]):
                x = mecanismo.start[0] - 18 if y == mecanismo.start[1] else mecanismo.start[0] + mecanismo.width + 18
                rect((85,100,119), (x-8,y-38,16,26), 3)
                pygame.draw.circle(tela, (241,181,77), (x-c,y-29), 4)
        # Pedestal e nota de funções.
        rect((116,102,82),(3508,312,64,28),5)
        rect((218,180,111),(3503,307,74,7),3)
        if "funcoes" not in self.anotacoes:
            yy=285+int(math.sin(self.tempo*3)*4)
            tela.blit(self.icons["funcoes"],self.icons["funcoes"].get_rect(midbottom=(3540-c,yy)))
        # Arena só fica visível quando a parede começa a subir.
        rect((47,30,52),(3815,125,445,215))
        for bx in (3920,4190):
            rect((79,54,73),(bx,150,18,190))
        if self.passagem_aberta:
            estado_sprite = self.combate.sprite if self.estado in ("combate", "derrota", "dissolvendo", "vitoria") else "normal"
            sprite = self.boss_sprites[estado_sprite].copy()
            flutuar = math.sin(self.tempo * 2.7) * 7
            impulso = 0
            tremor = 0
            if self.combate.estado == "animacao":
                t = min(1, self.combate.tempo_reacao / 1.1)
                onda = math.sin(t * math.pi)
                impulso = 27 * onda if self.combate.acertou else -95 * onda
                tremor = math.sin(t * 95) * 5 * (1-t) if self.combate.acertou else 0
                if self.combate.acertou and int(t*16) % 2 == 0:
                    sprite.fill((80, 50, 90, 0), special_flags=pygame.BLEND_RGBA_ADD)
            escala = 1 + 0.025 * math.sin(self.tempo * 3)
            sprite = pygame.transform.smoothscale(sprite, (round(sprite.get_width()*escala), round(sprite.get_height()*escala)))
            if self.estado in ("dissolvendo", "vitoria"):
                sprite.set_alpha(round(255 * max(0, 1-self.tempo_vitoria/1.6)))
                flutuar -= self.tempo_vitoria * 28
            tela.blit(sprite, sprite.get_rect(midbottom=(round(4100-c+impulso+tremor), round(335+flutuar))))
            if self.combate.estado == "animacao" and not self.combate.acertou:
                t = min(1, self.combate.tempo_reacao/1.1)
                if t < 0.7:
                    origem = pygame.Vector2(4080-c, 260)
                    destino = pygame.Vector2(self.aluno.x-c, 300)
                    ponto = origem.lerp(destino, min(1,t/0.7))
                    pygame.draw.circle(tela, (214, 132, 245), ponto, 8)
                    pygame.draw.circle(tela, (255, 227, 255), ponto, 4)
        else:
            rect((45,47,63),(3815,125,445,215))
        rect((99,110,132),self.wall)
        for yy in range(round(self.parede_y)+18,self.wall.bottom,40):
            rect((60,73,98),(3765,yy,45,3))
        a=self.aluno
        recuo = 0
        piscar = False
        if self.estado == "combate" and self.combate.estado == "animacao" and not self.combate.acertou:
            t = min(1, self.combate.tempo_reacao/1.1)
            recuo = math.sin(t*math.pi) * 18
            piscar = int(t*14)%2 == 0
        if not piscar:
            a.draw(tela, c + recuo)
        self.interface.desenhar_hud(tela, 3, self.vidas, self.anotacoes)
        if self.estado in ("jogando", "arena"):
            self.interface.desenhar_controles(tela)
        if self.aviso_tempo>0 and self.estado in ("jogando", "arena"):
            text=self.font.render(self.mensagem,True,(241,217,176))
            box=text.get_rect(center=(WIDTH//2,HEIGHT-34)).inflate(30,18)
            pygame.draw.rect(tela,(14,22,36),box,border_radius=9)
            tela.blit(text,text.get_rect(center=box.center))
        if self.estado == "dissolvendo":
            self.text(tela, "As anotações desfazem o poder de Dikastis...", (350, 440), (219, 192, 245))
        if self.estado == "combate":
            self.combate.desenhar(tela, self.font, self.small)
            if self.consultando_nota:
                pygame.draw.rect(tela, (28, 45, 58), (135, 279, 1010, 73), border_radius=9)
                self.text(tela, "ANOTAÇÃO DE " + self.combate.pergunta["tema"].upper() + "  •  TAB: fechar", (150, 290), (103, 227, 187), self.small)
                self.text(tela, self.combate.pergunta["dica"], (150, 320), font=self.small)
        if self.estado == "vitoria":
            # Tela final usa a ilustração existente, sem modificar o arquivo original.
            tela.fill((16, 22, 38))
            pygame.draw.rect(tela, (28, 37, 57), (165, 25, 950, 670), border_radius=24)
            pygame.draw.rect(tela, (102, 166, 159), (165, 25, 950, 670), 2, border_radius=24)
            titulo = self.title.render("DIKASTIS DERROTADO!", True, (135, 235, 204))
            tela.blit(titulo, titulo.get_rect(midtop=(WIDTH//2, 48)))
            subtitulo = self.font.render("Professores resgatados. Conhecimento recuperado.", True, (231, 235, 244))
            tela.blit(subtitulo, subtitulo.get_rect(midtop=(WIDTH//2, 100)))
            pygame.draw.ellipse(tela, (17, 24, 39), (425, 555, 430, 30))
            tela.blit(self.arte_vitoria, self.arte_vitoria.get_rect(midbottom=(WIDTH//2, 575)))
            for i, nome in enumerate(("condicionais", "loops", "funcoes")):
                tela.blit(self.icons[nome], (WIDTH//2 - 75 + i*60, 593))
            rodape = self.font.render("R: jogar novamente   •   ESC: sair", True, (214, 220, 233))
            tela.blit(rodape, rodape.get_rect(midtop=(WIDTH//2, 650)))
        if self.estado == "derrota":
            box=pygame.Rect(250,390,780,136)
            pygame.draw.rect(tela,(12,18,31),box,border_radius=14)
            pygame.draw.rect(tela,(185,151,93),box,2,border_radius=14)
            titulo="FIM DE JOGO"
            subtitulo="R: tentar novamente"
            self.text(tela,titulo,(292,413),(240,210,148),self.title)
            self.text(tela,subtitulo,(292,462))
            self.text(tela,"R: reiniciar   •   ESC: sair",(292,493),(143,162,182),self.small)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sem-anotacoes",action="store_true",help="Testa bloqueio do elevador")
    args=parser.parse_args()
    pygame.init()
    sons.carregar()
    tela=pygame.display.set_mode((WIDTH,HEIGHT))
    pygame.display.set_caption("Projeto IP • Fase 3")
    clock=pygame.time.Clock()
    notas=() if args.sem_anotacoes else ("condicionais","loops")
    fase=Fase3(notas)
    running=True
    while running:
        dt=min(clock.tick(60)/1000,0.035)
        pressed=[]
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                running=False
            elif event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE:
                    running=False
                pressed.append(event.key)
        keys=pygame.key.get_pressed()
        fase.update(dt,pressed,keys[pygame.K_a] or keys[pygame.K_LEFT],keys[pygame.K_d] or keys[pygame.K_RIGHT])
        fase.draw(tela)
        pygame.display.flip()
    pygame.quit()


if __name__=="__main__":
    main()
