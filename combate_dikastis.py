"""Regras e painel do combate didático contra Dikastis."""
import pygame

PERGUNTAS = (
    {
        "tema": "Condicionais",
        "dica": "if executa quando a condição é verdadeira; else cobre o caso contrário.",
        "pergunta": "Se possui_chave é False, qual mensagem será exibida?",
        "codigo": ("if possui_chave:", "    print('Aberta')", "else:", "    print('Trancada')"),
        "alternativas": ("Aberta", "Trancada", "As duas mensagens"),
        "correta": 1,
        "explicacao": "A condição é falsa, então o bloco else exibe Trancada.",
    },
    {
        "tema": "Laços",
        "dica": "range(3) produz 0, 1 e 2: o bloco se repete três vezes.",
        "pergunta": "Qual é o valor de passos ao final do laço?",
        "codigo": ("passos = 0", "for i in range(3):", "    passos += 2"),
        "alternativas": ("3", "2", "6"),
        "correta": 2,
        "explicacao": "São três repetições somando 2: 0 + 2 + 2 + 2 = 6.",
    },
    {
        "tema": "Funções",
        "dica": "def define a função; a chamada executa seu corpo e return devolve o resultado.",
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
        self.estado = "resultado"
        return self.acertou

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
            texto(self.mensagem, 157, 574, (239, 215, 166), pequena)
            texto("ENTER: continuar", 157, 615)
        else:
            texto("Responda com 1, 2 ou 3.  |  TAB: consultar a anotação", 157, 580, f=pequena)
        texto("R: reiniciar a fase   •   ESC: sair", 157, 671, (143, 162, 182), pequena)
