from pathlib import Path

import pygame

FUNDO_TOPO = (15, 20, 34)
FUNDO_BAIXO = (30, 18, 44)
GRADE_COR = (255, 255, 255, 10)
CARTAO_FUNDO = (20, 25, 40, 215)
CARTAO_BORDA = (95, 115, 165)

BOTAO_FUNDO = (36, 44, 68)
BOTAO_HOVER = (62, 76, 114)
BOTAO_BORDA = (135, 150, 185)
BOTAO_BORDA_HOVER = (255, 214, 92)

TEXTO_BRANCO = (245, 247, 252)
TEXTO_SUAVE = (175, 184, 206)
TEXTO_DESTAQUE = (255, 214, 92)


class MenuPause:
    def __init__(self, largura, altura):
        self.largura = largura
        self.altura = altura

        self.fonte_titulo = pygame.font.Font(None, 64)
        self.fonte_subtitulo = pygame.font.Font(None, 28)
        self.fonte_botao = pygame.font.Font(None, 34)
        self.fonte_hud = pygame.font.Font(None, 26)

        caminho = Path(__file__).resolve().parent / 'assets/sprites/telas/inicio.jpg'
        imagem = pygame.image.load(str(caminho)).convert()
        self.arte_inicio = pygame.transform.smoothscale(imagem, (largura, altura))
        self.controles_abertos = False
        self.botao_voltar_controles = pygame.Rect(0, 0, 220, 48)
        self.botao_voltar_controles.center = (largura//2, altura//2+190)
        self.botoes_menu = {}
        self.botoes_pause = {}

        self._superficie_gradiente = self._criar_gradiente()
        self._superficie_grade = self._criar_grade()

    def _criar_gradiente(self):
        superficie = pygame.Surface((self.largura, self.altura))
        for y in range(self.altura):
            t = y / max(1, self.altura - 1)
            r = int(FUNDO_TOPO[0] + (FUNDO_BAIXO[0] - FUNDO_TOPO[0]) * t)
            g = int(FUNDO_TOPO[1] + (FUNDO_BAIXO[1] - FUNDO_TOPO[1]) * t)
            b = int(FUNDO_TOPO[2] + (FUNDO_BAIXO[2] - FUNDO_TOPO[2]) * t)
            pygame.draw.line(superficie, (r, g, b), (0, y), (self.largura, y))
        return superficie

    def _criar_grade(self):
        superficie = pygame.Surface((self.largura, self.altura), pygame.SRCALPHA)
        espacamento = 48
        for x in range(0, self.largura, espacamento):
            pygame.draw.line(superficie, GRADE_COR, (x, 0), (x, self.altura), 1)
        for y in range(0, self.altura, espacamento):
            pygame.draw.line(superficie, GRADE_COR, (0, y), (self.largura, y), 1)
        return superficie

    def _desenhar_fundo_estetico(self, tela):
        tela.blit(self._superficie_gradiente, (0, 0))
        tela.blit(self._superficie_grade, (0, 0))

        linha_topo = pygame.Rect(self.largura // 2 - 180, 130, 360, 4)
        pygame.draw.rect(tela, TEXTO_DESTAQUE, linha_topo, border_radius=2)

    def _desenhar_botao(self, tela, texto, centro_x, centro_y, largura, altura, cor_texto=TEXTO_BRANCO):
        rect = pygame.Rect(0, 0, largura, altura)
        rect.center = (centro_x, centro_y)

        sobre_mouse = rect.collidepoint(pygame.mouse.get_pos())
        cor_fundo = BOTAO_HOVER if sobre_mouse else BOTAO_FUNDO
        cor_borda = BOTAO_BORDA_HOVER if sobre_mouse else BOTAO_BORDA

        sombra = rect.move(0, 4)
        pygame.draw.rect(tela, (8, 10, 18), sombra, border_radius=10)

        pygame.draw.rect(tela, cor_fundo, rect, border_radius=10)
        pygame.draw.rect(tela, cor_borda, rect, width=2 if not sobre_mouse else 3, border_radius=10)

        label = self.fonte_botao.render(texto, True, cor_texto)
        tela.blit(label, label.get_rect(center=rect.center))
        return rect

    def _area_arte(self, x, y, largura, altura):
        # Coordenadas dos botões impressos na arte, escaladas junto com a imagem.
        return pygame.Rect(round(x*self.largura/1672), round(y*self.altura/941),
                           round(largura*self.largura/1672), round(altura*self.altura/941))

    def desenhar_menu(self, tela, jogo_em_andamento=False, fase_atual=1):
        tela.blit(self.arte_inicio, (0, 0))
        self.botoes_menu = {
            'jogar': self._area_arte(98, 427, 392, 108),
            'controles': self._area_arte(98, 560, 392, 109),
            'sair': self._area_arte(98, 694, 392, 108),
        }
        if jogo_em_andamento:
            rect = self._area_arte(98, 823, 392, 70)
            pygame.draw.rect(tela, (76, 47, 80), rect, border_radius=22)
            pygame.draw.rect(tela, (38, 24, 40), rect, 3, border_radius=22)
            texto = self.fonte_subtitulo.render('CONTINUAR', True, (255, 238, 199))
            tela.blit(texto, texto.get_rect(center=rect.center))
            self.botoes_menu['continuar'] = rect
        if self.controles_abertos:
            self.desenhar_controles_menu(tela)
        else:
            for rect in self.botoes_menu.values():
                if rect.collidepoint(pygame.mouse.get_pos()):
                    pygame.draw.rect(tela, (255, 232, 175), rect.inflate(-7,-7),
                                     3, border_radius=25)
        return self.botoes_menu

    def desenhar_controles_menu(self, tela):
        sombra = pygame.Surface(tela.get_size(), pygame.SRCALPHA)
        sombra.fill((20, 12, 29, 200))
        tela.blit(sombra, (0, 0))
        painel = pygame.Rect(0, 0, 680, 510)
        painel.center = (self.largura//2, self.altura//2)
        pygame.draw.rect(tela, (66, 43, 71), painel, border_radius=20)
        pygame.draw.rect(tela, (232, 207, 169), painel, 2, border_radius=20)
        titulo = self.fonte_titulo.render('CONTROLES', True, (255, 238, 199))
        tela.blit(titulo, titulo.get_rect(midtop=(painel.centerx,painel.top+28)))
        linhas = [('A / D ou setas', 'Mover'), ('Espaço / W / seta acima', 'Pular'),
                  ('E', 'Interagir e iniciar o combate'), ('H', 'Mostrar controles na fase'),
                  ('P', 'Pausar ou continuar'), ('1 / 2 / 3', 'Responder no combate'),
                  ('Tab', 'Abrir ou fechar a pista'), ('Enter', 'Continuar após a resposta')]
        for indice, (tecla, acao) in enumerate(linhas):
            y = painel.top+110+indice*32
            texto = self.fonte_hud.render(tecla, True, (255, 224, 159))
            tela.blit(texto, (painel.x+30,y))
            texto = self.fonte_hud.render(acao, True, (245, 236, 229))
            tela.blit(texto, (painel.x+300,y))
        r = self.botao_voltar_controles
        pygame.draw.rect(tela, (100, 65, 105), r, border_radius=14)
        pygame.draw.rect(tela, (232, 207, 169), r, 2, border_radius=14)
        texto = self.fonte_botao.render('VOLTAR', True, (255, 238, 199))
        tela.blit(texto, texto.get_rect(center=r.center))

    def desenhar_pause(self, tela, fase_atual=1):
        sobreposicao = pygame.Surface((self.largura, self.altura), pygame.SRCALPHA)
        sobreposicao.fill((8, 11, 20, 175))
        tela.blit(sobreposicao, (0, 0))

        painel = pygame.Rect(0, 0, 450, 340)
        painel.center = (self.largura // 2, self.altura // 2)
        superficie_painel = pygame.Surface(painel.size, pygame.SRCALPHA)
        pygame.draw.rect(
            superficie_painel, CARTAO_FUNDO, superficie_painel.get_rect(), border_radius=16
        )
        pygame.draw.rect(
            superficie_painel,
            CARTAO_BORDA,
            superficie_painel.get_rect(),
            width=2,
            border_radius=16,
        )
        tela.blit(superficie_painel, painel.topleft)

        titulo = self.fonte_titulo.render("PAUSADO", True, TEXTO_BRANCO)
        tela.blit(titulo, titulo.get_rect(center=(self.largura // 2, painel.top + 56)))

        sub = self.fonte_subtitulo.render(f"Fase {fase_atual}", True, TEXTO_DESTAQUE)
        tela.blit(sub, sub.get_rect(center=(self.largura // 2, painel.top + 96)))

        botoes = {
            "continuar": self._desenhar_botao(
                tela,
                "Continuar",
                self.largura // 2,
                painel.top + 155,
                320,
                50,
                TEXTO_DESTAQUE,
            ),
            "reiniciar": self._desenhar_botao(
                tela,
                "Reiniciar Fase",
                self.largura // 2,
                painel.top + 218,
                320,
                50,
                TEXTO_BRANCO,
            ),
            "menu": self._desenhar_botao(
                tela,
                "Voltar ao Menu",
                self.largura // 2,
                painel.top + 281,
                320,
                50,
                TEXTO_SUAVE,
            ),
        }
        self.botoes_pause = botoes
        return botoes

    def tratar_clique_menu(self, pos_clique):
        if self.controles_abertos:
            return 'fechar_controles' if self.botao_voltar_controles.collidepoint(pos_clique) else None
        for acao, rect in self.botoes_menu.items():
            if rect.collidepoint(pos_clique):
                return acao
        return None

    def tratar_clique_pause(self, pos_clique):
        if self.botoes_pause.get("continuar") and self.botoes_pause["continuar"].collidepoint(
            pos_clique
        ):
            return "continuar"
        if self.botoes_pause.get("reiniciar") and self.botoes_pause["reiniciar"].collidepoint(
            pos_clique
        ):
            return "reiniciar"
        if self.botoes_pause.get("menu") and self.botoes_pause["menu"].collidepoint(pos_clique):
            return "menu"
        return None
