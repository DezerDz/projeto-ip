
import pygame

from professor import Professor


class fasedois:
    def __init__(self):
        self.iniciox = 2150
        self.inicioy = 620

        self.portas = [
            pygame.Rect(2400, 455, 105, 165),
            pygame.Rect(2800, 455, 105, 165),
            pygame.Rect(3200, 455, 105, 165)
        ]

        self.portal = pygame.Rect(3670, 410, 160, 210)
        self.porta = self.portal

        self.placas = []

        self.professor = Professor(3450, 620, "loops")
        self.professor.liberado = False
        self.professor.area_interacao = pygame.Rect(0, 0, 0, 0)

        self.perguntas = [
            {
                "pergunta": "Observe o codigo:\n\n"
                            "contador = 1\n"
                            "while contador <= 4:\n"
                            "    contador += 1\n\n"
                            "Quantas vezes o while executa e qual valor contador tera quando o ciclo terminar?",
                "opcoes": [
                    "4 vezes, terminando com contador igual a 4",
                    "5 vezes, terminando com contador igual a 5",
                    "4 vezes, terminando com contador igual a 5"
                ],
                "resposta": 2,
                "explicacao": "O contador comeca em 1. O while executa quando ele vale 1, 2, 3 e 4. Depois da quarta execucao, contador passa a valer 5. Como 5 <= 4 e falso, o ciclo termina."
            },
            {
                "pergunta": "Analise o trecho:\n\n"
                            "numero = 10\n"
                            "while numero > 0:\n"
                            "    numero -= 3\n\n"
                            "Quantas vezes o while executa e qual sera o valor de numero quando terminar?",
                "opcoes": [
                    "3 vezes, terminando em 1",
                    "4 vezes, terminando em -2",
                    "4 vezes, terminando em 0"
                ],
                "resposta": 1,
                "explicacao": "O numero comeca em 10. A cada repeticao, diminui 3: passa por 10, 7, 4 e 1. O bloco executa quatro vezes. Depois, numero passa a valer -2. Como -2 > 0 e falso, o ciclo termina."
            },
            {
                "pergunta": "Um programa precisa receber numeros ate que o usuario digite 0.\n\n"
                            "Qual trecho implementa corretamente essa logica?",
                "opcoes": [
                    "numero = int(input())\n"
                    "while numero == 0:\n"
                    "    numero = int(input())",

                    "numero = int(input())\n"
                    "while numero != 0:\n"
                    "    numero = int(input())",

                    "numero = int(input())\n"
                    "while numero > 0:\n"
                    "    numero = int(input())"
                ],
                "resposta": 1,
                "explicacao": "Primeiro, o programa recebe um numero. Depois, o while continua pedindo novos valores enquanto numero for diferente de zero. Quando o usuario digita 0, a condicao se torna falsa e o ciclo termina."
            }
        ]

        self.etapa = 0
        self.resolvido = False
        self.painel_aberto = False
        self.resposta_correta = False
        self.mensagem = ""
        self.portas_abertas = [False, False, False]
        self.retorno_inicio = False

        self.fonte = pygame.font.Font(None, 29)
        self.fontepequena = pygame.font.Font(None, 23)
        self.fontetitulo = pygame.font.Font(None, 38)

    def reiniciar(self):
        self.etapa = 0
        self.resolvido = False
        self.painel_aberto = False
        self.resposta_correta = False
        self.mensagem = ""
        self.portas_abertas = [False, False, False]
        self.retorno_inicio = False

        self.professor.resgatado = False
        self.professor.liberado = False
        self.professor.area_interacao = pygame.Rect(0, 0, 0, 0)

    def interagir(self, rect_aluno):
        return False

    def portaaberta(self):
        return self.resolvido and self.professor.resgatado

    def verificar_proximidade(self, rect_aluno):
        if self.resolvido or self.painel_aberto:
            return

        if self.etapa >= len(self.portas):
            return

        portaatual = self.portas[self.etapa]
        areainteracao = portaatual.inflate(100, 30)

        if rect_aluno.colliderect(areainteracao):
            self.painel_aberto = True
            self.mensagem = ""
            self.resposta_correta = False

    def tratar_tecla(self, tecla):
        if not self.painel_aberto:
            return

        if tecla == pygame.K_1:
            self.verificar_resposta(0)

        elif tecla == pygame.K_2:
            self.verificar_resposta(1)

        elif tecla == pygame.K_3:
            self.verificar_resposta(2)

    def verificar_resposta(self, escolha):
        perguntaatual = self.perguntas[self.etapa]

        if escolha == perguntaatual["resposta"]:
            self.resposta_correta = True
            self.portas_abertas[self.etapa] = True
            self.etapa += 1
            self.painel_aberto = False
            self.mensagem = ""

            if self.etapa >= len(self.portas):
                self.resolvido = True
                self.professor.liberado = True
                self.professor.area_interacao = self.professor.rect.inflate(96, 24)

        else:
            self.resposta_correta = False
            self.mensagem = "Resposta incorreta! Voce voltou ao inicio."
            self.painel_aberto = False
            self.retorno_inicio = True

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

    def desenhar_texto_quebrado(self, tela, texto, fonte, cor, x, y, largura, espacamento=5):
        linhas = []

        for trecho in texto.split("\n"):
            palavras = trecho.split(" ")
            linhatual = ""

            for palavra in palavras:
                tentativa = linhatual + palavra + " "

                if fonte.size(tentativa)[0] <= largura:
                    linhatual = tentativa

                else:
                    if linhatual:
                        linhas.append(linhatual.strip())

                    linhatual = palavra + " "

            linhas.append(linhatual.strip())

        for linha in linhas:
            imagem = fonte.render(linha, True, cor)
            tela.blit(imagem, (x, y))
            y += fonte.get_height() + espacamento

        return y

    def desenhar_portas(self, tela, camerax):
        for indice, porta in enumerate(self.portas):
            posicao = porta.move(-camerax, 0)

            pygame.draw.rect(
                tela,
                (65, 38, 23),
                posicao.inflate(22, 20),
                border_radius=8
            )

            pygame.draw.rect(
                tela,
                (130, 82, 43),
                posicao,
                border_radius=5
            )

            if self.portas_abertas[indice]:
                cordamadeira = (105, 145, 85)
                corpainel = (130, 175, 105)
            else:
                cordamadeira = (105, 58, 32)
                corpainel = (135, 78, 42)

            pygame.draw.rect(
                tela,
                cordamadeira,
                (posicao.x + 7, posicao.y + 7, posicao.width - 14, posicao.height - 7),
                border_radius=5
            )

            pygame.draw.rect(
                tela,
                corpainel,
                (posicao.x + 15, posicao.y + 18, posicao.width - 30, 65),
                4,
                border_radius=4
            )

            pygame.draw.rect(
                tela,
                corpainel,
                (posicao.x + 15, posicao.y + 98, posicao.width - 30, 65),
                4,
                border_radius=4
            )

            pygame.draw.line(
                tela,
                (75, 40, 22),
                (posicao.centerx, posicao.y + 8),
                (posicao.centerx, posicao.bottom - 8),
                3
            )

            pygame.draw.circle(
                tela,
                (235, 190, 70),
                (posicao.right - 22, posicao.centery),
                6
            )

            pygame.draw.circle(
                tela,
                (255, 225, 130),
                (posicao.right - 24, posicao.centery - 2),
                2
            )

            pygame.draw.rect(
                tela,
                (55, 35, 25),
                posicao,
                3,
                border_radius=5
            )

            if self.portas_abertas[indice]:
                texto = "ABERTA"
                cortexto = (100, 255, 130)

            elif indice == self.etapa and not self.resolvido:
                texto = "OBJETIVO"
                cortexto = (255, 220, 90)

            else:
                texto = "BLOQUEADA"
                cortexto = (255, 255, 255)

            imagem = self.fontepequena.render(texto, True, cortexto)
            tela.blit(
                imagem,
                imagem.get_rect(midbottom=(posicao.centerx, posicao.top - 12))
            )

            numero = self.fonte.render(str(indice + 1), True, (255, 255, 255))
            tela.blit(
                numero,
                numero.get_rect(center=(posicao.centerx, posicao.top - 35))
            )

    def desenhar_portal(self, tela, camerax):
        posicao = self.portal.move(-camerax, 0)

        largura = posicao.width + 50
        altura = posicao.height + 50

        brilho = pygame.Surface((largura, altura), pygame.SRCALPHA)
        centro = (largura // 2, altura // 2)

        pygame.draw.ellipse(
            brilho,
            (40, 70, 255, 45),
            (5, 5, largura - 10, altura - 10)
        )

        pygame.draw.ellipse(
            brilho,
            (80, 130, 255, 100),
            (15, 15, largura - 30, altura - 30),
            8
        )

        pygame.draw.ellipse(
            brilho,
            (130, 70, 255, 180),
            (25, 25, largura - 50, altura - 50),
            7
        )

        pygame.draw.ellipse(
            brilho,
            (15, 15, 65, 245),
            (34, 34, largura - 68, altura - 68)
        )

        pygame.draw.ellipse(
            brilho,
            (40, 120, 255, 220),
            (43, 43, largura - 86, altura - 86),
            5
        )

        pygame.draw.arc(
            brilho,
            (120, 220, 255, 230),
            (35, 45, largura - 70, altura - 90),
            0.5,
            4.8,
            5
        )

        pygame.draw.arc(
            brilho,
            (210, 120, 255, 230),
            (45, 35, largura - 90, altura - 70),
            2.0,
            5.8,
            5
        )

        pygame.draw.circle(
            brilho,
            (190, 230, 255, 220),
            (centro[0] - 22, centro[1] - 35),
            5
        )

        pygame.draw.circle(
            brilho,
            (170, 130, 255, 220),
            (centro[0] + 25, centro[1] + 30),
            6
        )

        tela.blit(brilho, (posicao.centerx - largura // 2, posicao.centery - altura // 2))

        pygame.draw.ellipse(
            tela,
            (35, 45, 100),
            posicao,
            5
        )

        if self.portaaberta():
            texto = "PORTAL LIBERADO"
            cor = (120, 255, 190)
        else:
            texto = "PORTAL BLOQUEADO"
            cor = (255, 210, 100)

        imagem = self.fontepequena.render(texto, True, cor)
        tela.blit(
            imagem,
            imagem.get_rect(midbottom=(posicao.centerx, posicao.top - 12))
        )

    def desenhar_objetivo(self, tela):
        if self.resolvido:
            texto = "Resgate o professor e encontre o portal."
        else:
            texto = "Objetivo: responda a pergunta da porta " + str(self.etapa + 1)

        imagem = self.fonte.render(texto, True, (255, 255, 255))

        fundo = pygame.Rect(
            0,
            0,
            imagem.get_width() + 30,
            imagem.get_height() + 18
        )

        fundo.midtop = (tela.get_width() // 2, 15)

        pygame.draw.rect(tela, (30, 30, 50), fundo, border_radius=8)
        tela.blit(imagem, imagem.get_rect(center=fundo.center))

    def desenhar_painel(self, tela):
        camada = pygame.Surface(tela.get_size(), pygame.SRCALPHA)
        camada.fill((0, 0, 0, 150))
        tela.blit(camada, (0, 0))

        painel = pygame.Rect(0, 0, 900, 500)
        painel.center = (tela.get_width() // 2, tela.get_height() // 2)

        pygame.draw.rect(tela, (30, 32, 52), painel, border_radius=16)
        pygame.draw.rect(tela, (220, 180, 75), painel, 4, border_radius=16)

        perguntaatual = self.perguntas[self.etapa]

        titulo = self.fontetitulo.render(
            "DESAFIO DA PORTA " + str(self.etapa + 1),
            True,
            (255, 215, 100)
        )

        tela.blit(
            titulo,
            titulo.get_rect(midtop=(painel.centerx, painel.top + 20))
        )

        y = painel.top + 85

        y = self.desenhar_texto_quebrado(
            tela,
            perguntaatual["pergunta"],
            self.fonte,
            (255, 255, 255),
            painel.left + 35,
            y,
            painel.width - 70,
            7
        )

        y += 18

        for indice, opcao in enumerate(perguntaatual["opcoes"]):
            texto = str(indice + 1) + ") " + opcao

            y = self.desenhar_texto_quebrado(
                tela,
                texto,
                self.fonte,
                (220, 220, 235),
                painel.left + 45,
                y,
                painel.width - 90
            )

            y += 9

        instrucoes = "Pressione 1, 2 ou 3 para responder."

        imagem = self.fontepequena.render(
            instrucoes,
            True,
            (255, 215, 100)
        )

        tela.blit(
            imagem,
            imagem.get_rect(midbottom=(painel.centerx, painel.bottom - 20))
        )

    def desenhar(self, tela, camerax, rect_aluno, aviso):
        self.desenharceu(tela, camerax)
        self.desenhar_portas(tela, camerax)
        self.desenhar_portal(tela, camerax)
        self.professor.desenhar(tela, camerax, rect_aluno, aviso)
        self.desenhar_objetivo(tela)

        if self.painel_aberto:
            self.desenhar_painel(tela)
