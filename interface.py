from pathlib import Path

import pygame

FUNDO = (27, 27, 43)
CLARO = (245, 239, 216)
DOURADO = (226, 187, 91)
VERDE = (133, 227, 149)


class Interface:
    def __init__(self):
        fonte = Path(__file__).resolve().parent / "assets" / "fontes" / "PressStart2P-Regular.ttf"
        self.fontes = {tamanho: pygame.font.Font(str(fonte), tamanho) for tamanho in (10, 12, 14, 16, 20, 40)}
        self.inicio_fase = pygame.time.get_ticks()
        self.inicio_recompensa = None
        self.tipo_recebido = None
        self.controles_abertos = False
        self.coracoes = {
            (cheio, escala): self.criar_coracao(cheio, escala)
            for cheio in (False, True)
            for escala in (2, 4)
        }
        self.titulo_derrota = self.criar_titulo()
        self.icones_anotacoes = {}
        for tipo in ("condicionais", "loops", "funcoes"):
            caminho = fonte.parent.parent / "sprites" / "anotacoes" / (tipo + ".png")
            imagem = pygame.image.load(str(caminho)).convert_alpha()
            imagem = imagem.subsurface(imagem.get_bounding_rect())
            self.icones_anotacoes[tipo] = pygame.transform.smoothscale(
                imagem, (round(imagem.get_width() * 32 / imagem.get_height()), 32))

    def criar_coracao(self, cheio, escala):
        imagem = pygame.Surface((17, 16), pygame.SRCALPHA)
        pontos = [(1, 3), (3, 3), (3, 1), (6, 1), (6, 2), (8, 2), (8, 4),
                  (9, 4), (9, 2), (11, 2), (11, 1), (14, 1), (14, 3),
                  (16, 3), (16, 8), (14, 8), (14, 10), (12, 10),
                  (12, 12), (10, 12), (10, 14), (8, 15), (6, 13),
                  (6, 12), (4, 12), (4, 10), (2, 10), (2, 8), (1, 8)]
        pygame.draw.polygon(imagem, (199, 35, 54) if cheio else (15, 16, 24), pontos)
        pygame.draw.lines(imagem, CLARO, True, pontos)
        if cheio:
            pygame.draw.rect(imagem, (252, 91, 106), (3, 4, 3, 3))
            pygame.draw.rect(imagem, (255, 199, 189), (4, 2, 2, 2))
            pygame.draw.lines(imagem, (142, 21, 42), False, [(14, 4), (14, 7), (8, 13)], 2)
        return pygame.transform.scale(imagem, (17 * escala, 16 * escala))

    def criar_titulo(self):
        letras = self.fontes[40].render("GAME OVER", False, (228, 49, 65))
        tamanho = (letras.get_width() + 12, letras.get_height() + 12)
        resultado = pygame.Surface(tamanho, pygame.SRCALPHA)
        mascara = pygame.mask.from_surface(letras)
        claro = mascara.to_surface(setcolor=CLARO, unsetcolor=(0, 0, 0, 0))
        escuro = mascara.to_surface(setcolor=(7, 9, 16), unsetcolor=(0, 0, 0, 0))
        for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2)):
            resultado.blit(claro, (6 + dx, 6 + dy))
        resultado.blit(escuro, (8, 10))
        resultado.blit(letras, (6, 6))
        return pygame.transform.scale(resultado, (tamanho[0] * 2, tamanho[1] * 2))

    def texto(self, tela, texto, tamanho, posicao, cor=CLARO, centro=False):
        imagem = self.fontes[tamanho].render(texto, False, cor)
        rect = imagem.get_rect(center=posicao) if centro else imagem.get_rect(topleft=posicao)
        tela.blit(imagem, rect)
        return rect

    def registrar_coleta(self, tipo):
        self.tipo_recebido = tipo
        self.inicio_recompensa = pygame.time.get_ticks()

    def iniciar_fase(self):
        self.encerrar_fase()
        self.inicio_fase = pygame.time.get_ticks()

    def encerrar_fase(self):
        self.inicio_recompensa = None
        self.tipo_recebido = None
        self.controles_abertos = False

    def destaque_ativo(self):
        return self.inicio_recompensa is not None and pygame.time.get_ticks() - self.inicio_recompensa < 800

    def desenhar_coracoes(self, tela, vidas, posicao, escala=2):
        x, y = posicao
        for indice in range(3):
            tela.blit(self.coracoes[(indice < vidas, escala)], (x + indice * 21 * escala, y))

    def desenhar_hud(self, tela, fase, vidas, anotacoes=(), destaque=None):
        # Um único desenho para as três fases; fase permanece na assinatura por compatibilidade.
        nomes = (("condicionais", "If / Else"), ("loops", "Laços"), ("funcoes", "Funções"))
        for indice, (tipo, nome) in enumerate(nomes):
            painel = pygame.Rect(16 + indice * 180, 16, 172, 52)
            coletada = tipo in anotacoes
            pygame.draw.rect(tela, FUNDO, painel, border_radius=8)
            pygame.draw.rect(tela, DOURADO if tipo == destaque else (76, 82, 104),
                             painel, 2 if tipo == destaque else 1, border_radius=8)
            icone = self.icones_anotacoes[tipo].copy()
            if not coletada:
                icone.set_alpha(70)
            tela.blit(icone, icone.get_rect(center=(painel.x + 24, painel.centery)))
            self.texto(tela, nome, 10, (painel.x + 46, painel.y + 12),
                       CLARO if coletada else (137, 143, 161))
            self.texto(tela, "1 / 1" if coletada else "0 / 1", 10,
                       (painel.x + 46, painel.y + 32), VERDE if coletada else (137, 143, 161))
        painel = pygame.Rect(tela.get_width() - 158, 16, 142, 52)
        pygame.draw.rect(tela, FUNDO, painel, border_radius=8)
        self.desenhar_coracoes(tela, vidas, (painel.x + 12, painel.y + 10))
        ajuda = pygame.Rect(16, tela.get_height() - 40, 184, 28)
        pygame.draw.rect(tela, FUNDO, ajuda, border_radius=6)
        self.texto(tela, "[H] Controles", 12, (28, ajuda.y + 8))

    def desenhar_controles(self, tela):
        if not self.controles_abertos:
            return
        painel = pygame.Rect(0, 0, 460, 170)
        painel.midbottom = (tela.get_width() // 2, tela.get_height() - 20)
        pygame.draw.rect(tela, FUNDO, painel, border_radius=8)
        self.texto(tela, "A / D", 14, (painel.x + 18, painel.y + 19), DOURADO)
        self.texto(tela, "Movimentar", 12, (painel.x + 140, painel.y + 20))
        self.texto(tela, "ESPAÇO", 14, (painel.x + 18, painel.y + 57), DOURADO)
        self.texto(tela, "Pular", 12, (painel.x + 140, painel.y + 58))
        self.texto(tela, "E", 14, (painel.x + 18, painel.y + 95), DOURADO)
        self.texto(tela, "Interagir", 12, (painel.x + 140, painel.y + 96))
        self.texto(tela, "P", 14, (painel.x + 18, painel.y + 133), DOURADO)
        self.texto(tela, "Pausar / Retomar", 12, (painel.x + 140, painel.y + 134))

    def desenhar_recompensa(self, tela, colecao):
        if self.inicio_recompensa is None:
            return
        tempo = (pygame.time.get_ticks() - self.inicio_recompensa) / 1000
        if tempo >= 2:
            self.inicio_recompensa = None
            return
        entrada = min(tempo / 0.2, 1)
        saida = min((2 - tempo) / 0.25, 1)
        visibilidade = min(entrada, saida)
        painel = pygame.Surface((450, 144), pygame.SRCALPHA)
        pygame.draw.rect(painel, FUNDO, painel.get_rect(), border_radius=8)
        pygame.draw.rect(painel, DOURADO, painel.get_rect(), 2, border_radius=8)
        imagem = colecao.icones[self.tipo_recebido]
        escala = 72 / imagem.get_height()
        imagem = pygame.transform.scale(imagem, (round(imagem.get_width() * escala), 72))
        painel.blit(imagem, imagem.get_rect(center=(49, 72)))
        self.texto(painel, "NOVA ANOTAÇÃO!", 16, (94, 19), DOURADO)
        self.texto(painel, colecao.nome_item(self.tipo_recebido), 14, (94, 51))
        self.texto(painel, "+1 item coletado", 12, (94, 81), VERDE)
        self.texto(painel, "Professor resgatado!", 12, (94, 111))
        painel.set_alpha(round(255 * visibilidade))
        tela.blit(painel, (tela.get_width() // 2 - 225, round(120 - 18 * (1 - visibilidade))))

    def desenhar_derrota(self, tela):
        camada = pygame.Surface(tela.get_size(), pygame.SRCALPHA)
        camada.fill((8, 12, 27, 190))
        tela.blit(camada, (0, 0))
        centro = tela.get_width() // 2
        meio = tela.get_height() // 2
        tela.blit(self.titulo_derrota, self.titulo_derrota.get_rect(center=(centro, meio - 112)))
        self.texto(tela, "Você perdeu todas as vidas", 16, (centro, meio - 32), centro=True)
        self.desenhar_coracoes(tela, 0, (centro - 118, meio + 18), 4)
        partes = [("[", CLARO), ("R", (246, 72, 84)), ("] Tentar novamente", CLARO)]
        imagens = [self.fontes[20].render(texto, False, cor) for texto, cor in partes]
        x = centro - sum(imagem.get_width() for imagem in imagens) // 2
        for imagem in imagens:
            tela.blit(imagem, (x, meio + 120))
            x += imagem.get_width()
