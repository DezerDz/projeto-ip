from pathlib import Path

import pygame

import sons

COR_ROUPA = (109, 53, 140)
COR_PELE = (241, 194, 150)


class Professor:
    def __init__(self, x, y, tipo_item, numero=1):

        self.rect = pygame.Rect(0, 0, 42, 64)
        self.rect.midbottom = (x, y)
        self.area_interacao = self.rect.inflate(96, 24)
        self.tipo_item = tipo_item
        self.resgatado = False
        self.liberado = True
        pasta = Path(__file__).resolve().parent / "assets" / "sprites" / "professores"
        self.imagens = {}
        for estado in ("amarrado", "livre"):
            imagem = pygame.image.load(str(pasta / f"professor_{numero:02d}_{estado}.png")).convert_alpha()
            self.imagens[estado] = pygame.transform.smoothscale(imagem, (29, 88))


    def pode_resgatar(self, rect_aluno):
        return self.liberado and not self.resgatado and self.area_interacao.colliderect(rect_aluno)

    def resgatar(self, rect_aluno, colecao):
        if not self.pode_resgatar(rect_aluno):
            return

        colecao.adicionar(self.tipo_item)
        self.resgatado = True
        sons.tocar("resgate")

    def desenhar(self, tela, camerax, rect_aluno, aviso_resgate):
        rect = self.rect.move(-camerax, 0)
        imagem = self.imagens["livre" if self.resgatado else "amarrado"]
        tela.blit(imagem, imagem.get_rect(midbottom=rect.midbottom))

        if self.pode_resgatar(rect_aluno):
            aviso_rect = aviso_resgate.get_rect(midbottom=(rect.centerx, rect.top - 8))
            aviso_rect.clamp_ip(tela.get_rect())
            fundo = aviso_rect.inflate(14, 8)
            fundo.clamp_ip(tela.get_rect())
            pygame.draw.rect(tela, (36, 32, 55), fundo, border_radius=5)
            tela.blit(aviso_resgate, aviso_rect)
