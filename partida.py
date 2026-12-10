
import pygame

from aluno import Aluno
from cenario import Cenario
from inventario import Colecao
from fase1 import FaseUm
from fase2 import fasedois
from fase3 import Fase3
from interface import Interface
import sons


class Partida:
    def __init__(self, largura, altura):
        self.largura = largura
        self.altura = altura
        self.fase1 = FaseUm(largura, altura)
        self.fase2 = fasedois()
        self.cenario_fase2 = Cenario(largura, altura)
        self.pisos_fase2 = [pygame.Rect(0, 620, 1100, 100), pygame.Rect(1240, 620, 2600, 100)]
        self.cenario_fase2.pisos = self.pisos_fase2
        self.superficies_fase2 = self.pisos_fase2
        self.cenario_fase2.superficies = self.superficies_fase2
        self.aluno = Aluno(*self.fase1.inicio)
        self.colecao = Colecao()
        self.interface = Interface()
        self.fonte = pygame.font.Font(None, 26)
        self.aviso = self.fonte.render("E: resgatar professor", True, "white")
        self.aviso_fase2 = self.fonte.render("E: escolher código", True, "white")
        self.reiniciar()

    @property
    def cenario(self):
        return self.fase1.cenario if self.fase_atual == 1 else self.cenario_fase2

    @property
    def pisos(self):
        return self.fase1.pisos if self.fase_atual == 1 else self.pisos_fase2

    @property
    def superficies(self):
        return self.fase1.superficies if self.fase_atual == 1 else self.superficies_fase2

    def reposicionar_aluno(self, posicao):
        self.aluno.x, self.aluno.y = posicao
        self.aluno.velocidade_x = 0
        self.aluno.velocidade_y = 0
        self.aluno.no_chao = False
        self.aluno.olhando_direita = True
        self.aluno.sprite_atual = "parado"
        self.aluno.tempo_animacao = 0
        self.cenario.atualizarcamera(self.aluno.get_rect())

    def reiniciar(self):
        self.fase_atual = 1
        self.vidas = 3
        self.estado = "jogando"
        self.colecao.quantidades = {tipo: 0 for tipo in self.colecao.quantidades}
        self.fase1.professor.resgatado = False
        self.fase2.reiniciar()
        self.fase3 = None
        self.teclas_fase3 = []
        self.interface.iniciar_fase()
        self.reposicionar_aluno(self.fase1.inicio)

    def tratar_tecla(self, tecla):
        if self.fase_atual == 3:
            if tecla == pygame.K_r and self.fase3.estado in ("derrota", "vitoria"):
                self.reiniciar()
            else:
                self.teclas_fase3.append(tecla)
            return
        if tecla == pygame.K_r and self.estado != "jogando":
            self.reiniciar()
        elif self.estado == "jogando":
            if tecla == pygame.K_h:
                self.interface.controles_abertos = not self.interface.controles_abertos
            elif tecla in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                self.aluno.pular()
            elif tecla == pygame.K_e:
                if self.fase_atual == 1:
                    professor = self.fase1.professor
                    if professor.pode_resgatar(self.aluno.get_rect()):
                        professor.resgatar(self.aluno.get_rect(), self.colecao)
                        self.interface.registrar_coleta(professor.tipo_item)
                elif self.fase2.professor.pode_resgatar(self.aluno.get_rect()):
                    professor = self.fase2.professor
                    professor.resgatar(self.aluno.get_rect(), self.colecao)
                    self.interface.registrar_coleta(professor.tipo_item)
                elif self.fase2.interagir(self.aluno.get_rect()):
                    self.reposicionar_aluno((self.fase2.iniciox, self.fase2.inicioy))

    def perder_vida(self):
        self.vidas -= 1
        sons.tocar("morreu")
        inicio = self.fase1.inicio if self.fase_atual == 1 else (self.fase2.iniciox, self.fase2.inicioy)
        self.reposicionar_aluno(inicio)
        if self.vidas == 0:
            self.estado = "derrota"
            self.interface.encerrar_fase()

    def entrar_fase2(self):
        sons.tocar("portal")
        self.fase_atual = 2
        self.reposicionar_aluno((self.fase2.iniciox, self.fase2.inicioy))
        self.interface.iniciar_fase()

    def entrar_fase3(self):
        sons.tocar("portal")
        anotacoes = [tipo for tipo, quantidade in self.colecao.quantidades.items() if quantidade > 0]
        self.fase3 = Fase3(anotacoes, self.vidas)
        self.fase_atual = 3

    def atualizar_fase3(self, dt):
        teclas = pygame.key.get_pressed()
        esquerda = teclas[pygame.K_a] or teclas[pygame.K_LEFT]
        direita = teclas[pygame.K_d] or teclas[pygame.K_RIGHT]
        self.fase3.update(dt, self.teclas_fase3, esquerda, direita)
        self.teclas_fase3 = []

    def atualizar(self, dt):
        if self.fase_atual == 3:
            self.atualizar_fase3(dt)
            return
        if self.estado != "jogando":
            return
        self.aluno.update(dt, self.superficies, self.cenario.larguradomundo)
        rect = self.aluno.get_rect()
        caiu = rect.top > self.altura
        espinhos = self.fase_atual == 1 and self.fase1.tocou_perigo(rect)
        if caiu or espinhos:
            self.perder_vida()
            return
        if self.fase_atual == 1:
            liberado = self.fase1.professor.resgatado and self.colecao.quantidades["condicionais"] > 0
            if self.fase1.portal.pode_entrar(rect, liberado):
                self.entrar_fase2()
        elif self.fase2.portaaberta() and rect.colliderect(self.fase2.porta):
            self.entrar_fase3()
            return
        self.cenario.atualizarcamera(self.aluno.get_rect())

    def desenhar(self, tela):
        if self.fase_atual == 3:
            self.fase3.draw(tela)
            return
        cenario = self.cenario
        cenario.desenharceu(tela)
        cenario.desenharnuvens(tela)
        cenario.desenharmontanhas(tela)
        cenario.desenharcolinas(tela)
        for piso in self.pisos:
            posicao = piso.move(-cenario.camerax, 0)
            pygame.draw.rect(tela, cenario.corterra, posicao)
            pygame.draw.rect(tela, cenario.corgrama, (posicao.x, posicao.y, posicao.width, 12))
            pygame.draw.rect(tela, cenario.corgramaclara, (posicao.x, posicao.y, posicao.width, 3))
        cenario.desenharvegetacao(tela)
        if self.fase_atual == 1:
            cenario.desenharplataformas(tela)
            self.fase1.desenhar(tela, self.aluno.get_rect(), self.aviso)
        else:
            self.fase2.desenhar(tela, cenario.camerax, self.aluno.get_rect(), self.aviso)
            if self.estado == "jogando" and not self.fase2.resolvido:
                for placa in self.fase2.placas:
                    if self.aluno.get_rect().colliderect(placa["rect"]):
                        aviso_rect = self.aviso_fase2.get_rect(midbottom=(placa["rect"].centerx - cenario.camerax, placa["rect"].top - 8))
                        pygame.draw.rect(tela, (27, 27, 43), aviso_rect.inflate(12, 8), border_radius=5)
                        tela.blit(self.aviso_fase2, aviso_rect)
        self.aluno.draw(tela, cenario.camerax)
        destaque = self.interface.tipo_recebido if self.interface.destaque_ativo() else None
        anotacoes = {tipo for tipo, quantidade in self.colecao.quantidades.items() if quantidade > 0}
        self.interface.desenhar_hud(tela, self.fase_atual, self.vidas, anotacoes, destaque)
        if self.estado == "jogando":
            self.interface.desenhar_controles(tela)
            self.interface.desenhar_recompensa(tela, self.colecao)
        elif self.estado == "derrota":
            self.interface.desenhar_derrota(tela)
        elif self.estado == "concluida":
            caixa = pygame.Rect(300, 265, 680, 125)
            pygame.draw.rect(tela, (30, 30, 50), caixa, border_radius=12)
            texto = self.fonte.render("FASE 2 CONCLUIDA", True, "white")
            tela.blit(texto, texto.get_rect(center=(640, 305)))
            texto = self.fonte.render("R: reiniciar | ESC: sair", True, "white")
            tela.blit(texto, texto.get_rect(center=(640, 350)))
