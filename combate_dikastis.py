"""Regras e painel do combate didático contra Dikastis."""
import pygame

PERGUNTAS = (
    {
        "tema": "Condicionais",
        "dica": "Observe se a condição é verdadeira ou falsa. Se for falsa, siga o bloco else.",
        "pergunta": "Se possui_chave é False, qual mensagem será exibida?",
        "codigo": ("if possui_chave:", "    print('Aberta')", "else:", "    print('Trancada')"),
        "alternativas": ("Aberta", "Trancada", "As duas mensagens"),
        "correta": 1,
        "explicacao": "A condição é falsa, então o bloco else exibe Trancada.",
    },
    {
        "tema": "Laços",
        "dica": "Conte as repetições do range e acompanhe quanto passos aumenta em cada uma.",
        "pergunta": "Qual é o valor de passos ao final do laço?",
        "codigo": ("passos = 0", "for i in range(3):", "    passos += 2"),
        "alternativas": ("3", "2", "6"),
        "correta": 2,
        "explicacao": "São três repetições somando 2: 0 + 2 + 2 + 2 = 6.",
    },
    {
        "tema": "Funções",
        "dica": "Substitua o parâmetro pelo valor passado na chamada e acompanhe a expressão do return.",
        "pergunta": "Qual é o valor devolvido por mover_plataforma(4)?",
        "codigo": ("def mover_plataforma(posicao):", "    return posicao + 3", "", "mover_plataforma(4)"),
        "alternativas": ("7", "4", "3"),
        "correta": 0,
        "explicacao": "A chamada passa 4 à função, que devolve 4 + 3 = 7.",
    },
)


class CombateDikastis:
    def __init__(self):
        self.indice = 0
        self.vida = len(PERGUNTAS)
        self.estado = "pergunta"
        self.mensagem = ""
        self.sprite = "normal"
        self.selecionada = None
        self.acertou = False
        self.tempo_reacao = 0.0

    @property
    def pergunta(self):
        return PERGUNTAS[self.indice]

    def responder(self, alternativa):
        # Apenas uma resposta por rodada, mesmo com várias teclas no mesmo frame.
        if self.estado != "pergunta" or alternativa not in range(3):
            return None
        self.selecionada = alternativa
        self.acertou = alternativa == self.pergunta["correta"]
        self.sprite = "dano" if self.acertou else "ataque"
        if self.acertou:
            self.vida -= 1
        self.mensagem = ("Acertou! Dikastis perdeu uma vida. " if self.acertou
                         else "Dikastis atacou! Você perdeu uma vida. ")
        self.mensagem += self.pergunta["explicacao"]
        self.estado = "animacao"
        self.tempo_reacao = 0.0
        return self.acertou

    def atualizar(self, dt):
        if self.estado == "animacao":
            self.tempo_reacao += dt
            if self.tempo_reacao >= 1.1:
                self.estado = "resultado"

    def continuar(self):
        if self.estado != "resultado":
            return
        if self.vida == 0:
            self.estado = "vitoria"
            return
        if self.acertou:
            self.indice += 1
        self.estado = "pergunta"
        self.sprite = "normal"
        self.selecionada = None

    def desenhar(self, tela, fonte, pequena):
        box = pygame.Rect(135, 360, 1010, 340)
        pygame.draw.rect(tela, (12, 18, 31), box, border_radius=14)
        pygame.draw.rect(tela, (151, 108, 192), box, 2, border_radius=14)
        def texto(s, x, y, cor=(231, 235, 244), f=None):
            tela.blit((f or fonte).render(s, True, cor), (x, y))
        q = self.pergunta
        texto(f"DIKASTIS  |  Vida: {self.vida}/3  |  Pergunta {self.indice + 1}/3 — {q['tema']}", 157, 374)
        texto(q["pergunta"], 157, 407)
        for i, linha in enumerate(q["codigo"]):
            texto(linha, 175, 440 + i * 21, (239, 215, 166), pequena)
        for i, alternativa in enumerate(q["alternativas"]):
            cor = (103, 227, 187) if self.estado == "resultado" and i == q["correta"] else (231, 235, 244)
            texto(f"[{i + 1}] {alternativa}", 175 + i * 310, 536, cor)
        if self.estado == "resultado":
            linhas = []
            linha = ""
            for palavra in self.mensagem.split():
                proposta = (linha + " " + palavra).strip()
                if pequena.size(proposta)[0] > 960:
                    linhas.append(linha)
                    linha = palavra
                else:
                    linha = proposta
            linhas.append(linha)
            for i, linha in enumerate(linhas):
                texto(linha, 157, 574 + i * 21, (239, 215, 166), pequena)
            texto("ENTER: continuar", 157, 635)
        elif self.estado == "animacao":
            texto("Sua resposta atingiu Dikastis!" if self.acertou else "Dikastis está atacando!", 157, 580, (239, 215, 166))
        else:
            texto("Responda com 1, 2 ou 3.  |  TAB: consultar a anotação", 157, 580, f=pequena)
        texto("R: reiniciar a fase   •   ESC: sair", 157, 671, (143, 162, 182), pequena)
