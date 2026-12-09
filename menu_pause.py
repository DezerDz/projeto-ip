import pygame

# Paleta estética para o menu e a tela de pause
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

    def desenhar_menu(self, tela, jogo_em_andamento=False, fase_atual=1):
        self._desenhar_fundo_estetico(tela)

        titulo = self.fonte_titulo.render("PROJETO IP", True, TEXTO_BRANCO)
        tela.blit(titulo, titulo.get_rect(center=(self.largura // 2, 185)))

        subtitulo = self.fonte_subtitulo.render(
            "Aventura em Fases  •  Salvem os professores", True, TEXTO_SUAVE
        )
        tela.blit(subtitulo, subtitulo.get_rect(center=(self.largura // 2, 235)))

        cartao = pygame.Rect(0, 0, 440, 290 if jogo_em_andamento else 220)
        cartao.center = (self.largura // 2, 395 if jogo_em_andamento else 370)
        superficie_cartao = pygame.Surface(cartao.size, pygame.SRCALPHA)
        pygame.draw.rect(
            superficie_cartao, CARTAO_FUNDO, superficie_cartao.get_rect(), border_radius=16
        )
        pygame.draw.rect(
            superficie_cartao,
            CARTAO_BORDA,
            superficie_cartao.get_rect(),
            width=2,
            border_radius=16,
        )
        tela.blit(superficie_cartao, cartao.topleft)

        botoes = {}
        y_atual = cartao.top + 62

        if jogo_em_andamento:
            botoes["continuar"] = self._desenhar_botao(
                tela,
                f"Continuar (Fase {fase_atual})",
                self.largura // 2,
                y_atual,
                340,
                52,
                TEXTO_DESTAQUE,
            )
            y_atual += 72
            botoes["jogar"] = self._desenhar_botao(
                tela, "Novo Jogo", self.largura // 2, y_atual, 340, 52, TEXTO_BRANCO
            )
            y_atual += 72
        else:
            botoes["jogar"] = self._desenhar_botao(
                tela, "Jogar", self.largura // 2, y_atual, 300, 56, TEXTO_DESTAQUE
            )
            y_atual += 78

        botoes["sair"] = self._desenhar_botao(
            tela, "Sair", self.largura // 2, y_atual, 300, 54, TEXTO_SUAVE
        )

        dica = self.fonte_hud.render(
            "Clique nos botões ou use ENTER para jogar", True, TEXTO_SUAVE
        )
        tela.blit(dica, dica.get_rect(center=(self.largura // 2, self.altura - 42)))

        self.botoes_menu = botoes
        return botoes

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
        if self.botoes_menu.get("continuar") and self.botoes_menu["continuar"].collidepoint(
            pos_clique
        ):
            return "continuar"
        if self.botoes_menu.get("jogar") and self.botoes_menu["jogar"].collidepoint(pos_clique):
            return "jogar"
        if self.botoes_menu.get("sair") and self.botoes_menu["sair"].collidepoint(pos_clique):
            return "sair"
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
