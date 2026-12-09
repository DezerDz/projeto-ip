import pygame

from professor import Professor

class fasedois:
    def __init__(self):
        self.codigos = [
            [
                ("while cicloativo:", True, "cima"),
                ("for i in range(5):", False, "direita"),
                ("if contador < 5:", False, "baixo")
            ],
            [
                ("continue", False, "cima"),
                ("executar_codigo()", True, "direita"),
                ("contador += 1", False, "baixo")
            ],
            [
                ("else:", False, "cima"),
                ("print('fim')", False, "direita"),
                ("cicloativo = False", True, "baixo")
            ]
        ]

        self.posicoes = {
            "cima": pygame.Rect(2400, 320, 190, 90),
            "direita": pygame.Rect(2750, 410, 190, 90),
            "baixo": pygame.Rect(2400, 500, 190, 90)
        }

        self.iniciox = 2150
        self.inicioy = 620

        self.porta = pygame.Rect(3300, 470, 90, 150)

        self.etapa = 0
        self.placas = []
        self.resolvido = False

        self.professor = Professor(3150, 620, "loops", 2)
        self.professor.liberado = False

        self.atualizarplacas()

    def atualizarplacas(self):
        self.placas = []

        for codigo, correto, posicao in self.codigos[self.etapa]:
            placa = {
                "codigo": codigo,
                "correto": correto,
                "rect": self.posicoes[posicao]
            }

            self.placas.append(placa)

    def interagir(self, retangulodoaluno):
        if self.resolvido:
            return False

        indiceescolhido = -1

        for indice in range(len(self.placas)):
            if retangulodoaluno.colliderect(self.placas[indice]["rect"]):
                indiceescolhido = indice

        if indiceescolhido == -1:
            return False

        placaescolhida = self.placas[indiceescolhido]

        if placaescolhida["correto"]:
            if self.etapa < 2:
                self.etapa += 1
                self.atualizarplacas()
            else:
                self.resolvido = True
                self.professor.liberado = True
        else:
            return True

        return False

    def reiniciar(self):
        self.etapa = 0
        self.resolvido = False
        self.professor.resgatado = False
        self.professor.liberado = False
        self.atualizarplacas()

    def portaaberta(self):
        return self.resolvido and self.professor.resgatado

    def desenhar(self, tela, camerax, retangulodoaluno, aviso):
        fonte = pygame.font.Font(None, 25)

        for placa in self.placas:
            posicao = placa["rect"].move(-camerax, 0)

            pygame.draw.rect(
                tela,
                (80, 35, 35),
                posicao,
                border_radius=10
            )

            pygame.draw.rect(
                tela,
                (230, 190, 100),
                posicao,
                4,
                border_radius=10
            )

            texto = fonte.render(
                placa["codigo"],
                True,
                (255, 255, 255)
            )

            tela.blit(
                texto,
                texto.get_rect(center=posicao.center)
            )

        portavisual = self.porta.move(-camerax, 0)

        if self.portaaberta():
            corporta = (40, 170, 70)
        else:
            corporta = (70, 70, 70)

        pygame.draw.rect(
            tela,
            corporta,
            portavisual,
            border_radius=8
        )

        pygame.draw.rect(
            tela,
            (230, 190, 100),
            portavisual,
            4,
            border_radius=8
        )

        self.professor.desenhar(tela, camerax, retangulodoaluno, aviso)

        if self.resolvido and not self.professor.resgatado:
            mensagem = fonte.render(
                "PLACAS CONCLUIDAS! RESGATE O PROFESSOR",
                True,
                (255, 255, 255)
            )

            caixa = mensagem.get_rect(
                center=(tela.get_width() // 2, 130)
            )

            fundo = caixa.inflate(30, 20)

            pygame.draw.rect(
                tela,
                (30, 30, 50),
                fundo,
                border_radius=10
            )

            pygame.draw.rect(
                tela,
                (230, 190, 100),
                fundo,
                2,
                border_radius=10
            )

            tela.blit(mensagem, caixa)
