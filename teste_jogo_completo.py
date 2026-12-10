import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from partida import Partida
from combate_dikastis import PERGUNTAS

pygame.init()
tela = pygame.display.set_mode((1280, 720))

partida = Partida(1280, 720)
DT = 1 / 60
andando = {"esquerda": False, "direita": False}


class Teclas:
    def __getitem__(self, tecla):
        if tecla in (pygame.K_a, pygame.K_LEFT):
            return andando["esquerda"]
        if tecla in (pygame.K_d, pygame.K_RIGHT):
            return andando["direita"]
        return False


pygame.key.get_pressed = lambda: Teclas()


def ir_para(x, y):
    partida.reposicionar_aluno((x, y))


def apertar(tecla):
    partida.tratar_tecla(tecla)
    partida.atualizar(DT)


def passar(quadros, direita=False):
    andando["direita"] = direita
    for _ in range(quadros):
        partida.atualizar(DT)
    andando["direita"] = False


def responder_portas():
    fase2 = partida.fase2
    for _ in range(3):
        ir_para(fase2.portas[fase2.etapa].centerx, 620)
        fase2.verificar_proximidade(partida.aluno.get_rect())
        assert fase2.painel_aberto
        indice = fase2.perguntas[fase2.etapa]["resposta"]
        fase2.tratar_tecla([pygame.K_1, pygame.K_2, pygame.K_3][indice])
    assert fase2.resolvido


# fase 1: perde uma vida caindo, resgata o professor e entra no portal
ir_para(500, 900)
partida.atualizar(DT)
assert partida.vidas == 2 and partida.fase_atual == 1

professor1 = partida.fase1.professor
ir_para(professor1.rect.centerx, 620)
apertar(pygame.K_e)
assert partida.colecao.quantidades["condicionais"] == 1
ir_para(partida.fase1.portal.rect.centerx, 620)
partida.atualizar(DT)
assert partida.fase_atual == 2

# fase 2: responde as 3 portas, resgata o professor 2 e entra na porta
responder_portas()
ir_para(partida.fase2.professor.rect.centerx, 620)
apertar(pygame.K_e)
assert partida.colecao.quantidades["loops"] == 1
ir_para(partida.fase2.porta.centerx, 620)
partida.atualizar(DT)

# fase 3 recebe as duas anotacoes e as vidas que sobraram
assert partida.fase_atual == 3
fase3 = partida.fase3
assert fase3.anotacoes == {"condicionais", "loops"}
assert fase3.vidas == 2
partida.desenhar(tela)

# a fase 3 anda pelo Partida: chao, elevador liberado pelas anotacoes
x0 = fase3.aluno.x
passar(30, direita=True)
assert fase3.aluno.x > x0
ir_para_fase3 = lambda x, y: (setattr(fase3.aluno, "x", x), setattr(fase3.aluno, "y", y), setattr(fase3.aluno, "no_chao", True))
ir_para_fase3(3305, 620)
apertar(pygame.K_e)
assert "elevador" in fase3.log and "elevador_bloqueado" not in fase3.log
passar(170)
assert abs(fase3.aluno.y - 340) < 1

# nota de funcoes, passagem e arena
ir_para_fase3(3540, 340)
apertar(pygame.K_e)
assert "funcoes" in fase3.anotacoes
ir_para_fase3(3730, 340)
passar(240, direita=True)
assert fase3.estado == "arena"

# combate: responde certo as tres perguntas e vence
apertar(pygame.K_e)
assert fase3.estado == "combate"
for pergunta in PERGUNTAS:
    apertar([pygame.K_1, pygame.K_2, pygame.K_3][pergunta["correta"]])
    passar(80)
    apertar(pygame.K_RETURN)
passar(120)
assert fase3.estado == "vitoria", fase3.estado
partida.desenhar(tela)

# R na vitoria reinicia o jogo todo
apertar(pygame.K_r)
assert partida.fase_atual == 1 and partida.vidas == 3 and partida.fase3 is None
assert all(q == 0 for q in partida.colecao.quantidades.values())

# derrota na fase 3 com uma vida so
partida.vidas = 1
partida.entrar_fase3()
assert partida.fase3.vidas == 1
partida.fase3.aluno.y = 900
partida.atualizar(DT)
assert partida.fase3.estado == "derrota"
partida.desenhar(tela)
apertar(pygame.K_r)
assert partida.fase_atual == 1 and partida.vidas == 3

print("ok: fase 1 -> 2 -> 3 com vidas e anotacoes, elevador, combate, vitoria, derrota e reinicio")
pygame.quit()
