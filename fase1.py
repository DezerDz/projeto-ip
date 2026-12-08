from pathlib import Path

import pygame

from cenario import Cenario
from professor import Professor

LARGURA_MUNDO = 5000
INICIO = (150, 620)
POSICAO_PROFESSOR = (4440, 620)
POSICAO_PORTAL = (4770, 620)
ALTURA_PORTAL = 228
TRECHOS_CHAO = (
    (0, 1000),
    (1140, 1450),
    (1610, 2180),
    (2340, 2660),
    (2840, 3200),
    (3400, 3780),
    (3970, 5000),
)
PLATAFORMAS = (
    (1320, 500, 180, 26),
    (1970, 490, 190, 26),
    (2230, 385, 135, 26),
    (2495, 335, 120, 26),
    (2750, 380, 115, 26),
    (3010, 315, 105, 26),
    (3260, 365, 120, 26),
    (3500, 370, 150, 26),
    (3750, 500, 180, 26),
)
ESPINHOS = (
    (700, 620, 96),
    (1740, 620, 108),
    (2450, 620, 118),
    (2950, 620, 140),
    (3510, 620, 150),
    (4160, 620, 108),
)
PLACAS = (
    (2050, 490, "IF", "cima"),
    (2050, 620, "ELSE", "direita"),
)
PASTA = Path(__file__).resolve().parent / "assets"


class Espinhos:
    def __init__(self, original, x, y, largura):
        altura = round(original.get_height() * largura / original.get_width())
        self.imagem = pygame.transform.scale(original, (largura, altura))
        self.rect = self.imagem.get_rect(bottomleft=(x, y))
        self.mascara = pygame.mask.from_surface(self.imagem, 127)

    def colide(self, rect_aluno):
        corpo = rect_aluno.inflate(-8, -6)
        if not self.rect.colliderect(corpo):
            return False
        mascara_corpo = pygame.mask.Mask(corpo.size, fill=True)
        deslocamento = (corpo.x - self.rect.x, corpo.y - self.rect.y)
        return self.mascara.overlap(mascara_corpo, deslocamento) is not None

    def desenhar(self, tela, camerax):
        tela.blit(self.imagem, self.rect.move(-camerax, 0))


class PlacaCaminho:
    def __init__(self, x, y, texto, direcao, fonte):
        self.imagem = pygame.Surface((100, 68), pygame.SRCALPHA)
        pygame.draw.rect(self.imagem, (68, 43, 35), (44, 30, 12, 38))
        pygame.draw.rect(self.imagem, (145, 95, 53), (47, 32, 6, 36))
        pygame.draw.rect(self.imagem, (48, 34, 32), (0, 0, 100, 40))
        pygame.draw.rect(self.imagem, (181, 129, 69), (3, 3, 94, 34))
        pygame.draw.rect(self.imagem, (117, 74, 43), (6, 6, 88, 28))
        pygame.draw.rect(self.imagem, (217, 170, 100), (3, 3, 94, 3))
        for ponto in ((7, 10), (89, 29)):
            pygame.draw.rect(self.imagem, (49, 40, 40), (*ponto, 3, 3))
        rotulo = fonte.render(texto, False, (255, 242, 197))
        self.imagem.blit(rotulo, rotulo.get_rect(center=(39, 21)))
        if direcao == "cima":
            pontos = ((78, 10), (68, 20), (74, 20), (74, 30), (82, 30), (82, 20), (88, 20))
        else:
            pontos = ((88, 20), (78, 10), (78, 16), (68, 16), (68, 24), (78, 24), (78, 30))
        pygame.draw.polygon(self.imagem, (152, 229, 170), pontos)
        self.rect = self.imagem.get_rect(midbottom=(x, y))

    def desenhar(self, tela, camerax):
        tela.blit(self.imagem, self.rect.move(-camerax, 0))


class Portal:
    def __init__(self, x, y, altura):
        originais = {
            estado: pygame.image.load(str(PASTA / "sprites" / "cenario" / arquivo)).convert_alpha()
            for estado, arquivo in ((False, "portal_fechado.png"), (True, "portal.png"))
        }
        recorte = originais[False].get_bounding_rect(min_alpha=64)
        recorte.union_ip(originais[True].get_bounding_rect(min_alpha=64))
        tamanho = (round(recorte.width * altura / recorte.height), altura)
        self.imagens = {
            estado: pygame.transform.scale(imagem.subsurface(recorte), tamanho)
            for estado, imagem in originais.items()
        }
        self.rect = pygame.Rect((0, 0), tamanho)
        self.rect.midbottom = (x, y)
        self.area_ativacao = pygame.Rect(0, 0, 48, 144)
        self.area_ativacao.midbottom = (x, y - 4)
        fonte = pygame.font.Font(None, 24)
        self.aviso = fonte.render("Resgate o professor para liberar o portal.", True, (245, 239, 216))

    def pode_entrar(self, rect_aluno, liberado):
        return liberado and self.area_ativacao.colliderect(rect_aluno)

    def desenhar(self, tela, camerax, liberado, rect_aluno):
        rect = self.rect.move(-camerax, 0)
        tela.blit(self.imagens[liberado], rect)
        if not liberado and self.rect.inflate(160, 0).colliderect(rect_aluno):
            aviso_rect = self.aviso.get_rect(midbottom=(rect.centerx, rect.top - 12))
            aviso_rect.clamp_ip(tela.get_rect().inflate(-24, -24))
            pygame.draw.rect(tela, (27, 27, 43), aviso_rect.inflate(16, 12), border_radius=5)
            tela.blit(self.aviso, aviso_rect)


class FaseUm:
    def __init__(self, largura, altura):
        self.cenario = Cenario(largura, altura, LARGURA_MUNDO)
        self.inicio = INICIO
        self.pisos = [pygame.Rect(esquerda, 620, direita - esquerda, altura - 620) for esquerda, direita in TRECHOS_CHAO]
        self.cenario.pisos = self.pisos
        self.cenario.plataformas = [pygame.Rect(dados) for dados in PLATAFORMAS]
        self.superficies = self.pisos + self.cenario.plataformas
        self.cenario.superficies = self.superficies
        self.professor = Professor(*POSICAO_PROFESSOR, "condicionais")
        self.portal = Portal(*POSICAO_PORTAL, ALTURA_PORTAL)
        original = pygame.image.load(str(PASTA / "sprites" / "obstaculos" / "espinhos.png")).convert_alpha()
        original = original.subsurface(original.get_bounding_rect(min_alpha=100)).copy()
        self.espinhos = [Espinhos(original, *dados) for dados in ESPINHOS]
        self.cenario.areas_sem_vegetacao = [espinho.rect for espinho in self.espinhos]
        fonte = pygame.font.Font(str(PASTA / "fontes" / "PressStart2P-Regular.ttf"), 12)
        self.placas = [PlacaCaminho(*dados, fonte) for dados in PLACAS]

    def tocou_perigo(self, rect_aluno):
        return any(espinhos.colide(rect_aluno) for espinhos in self.espinhos)

    def desenhar(self, tela, rect_aluno, aviso):
        camera = self.cenario.camerax
        for espinhos in self.espinhos:
            espinhos.desenhar(tela, camera)
        for placa in self.placas:
            placa.desenhar(tela, camera)
        self.portal.desenhar(tela, camera, self.professor.resgatado, rect_aluno)
        self.professor.desenhar(tela, camera, rect_aluno, aviso)
