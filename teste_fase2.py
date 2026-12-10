import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from partida import Partida

pygame.init()
pygame.display.set_mode((1280, 720))

partida = Partida(1280, 720)
fase2 = partida.fase2
colecao = partida.colecao
professor = fase2.professor


def ir_para(x, y):
    partida.reposicionar_aluno((x, y))


def apertar_e():
    partida.tratar_tecla(pygame.K_e)


def abrir_painel():
    ir_para(fase2.portas[fase2.etapa].centerx, 620)
    fase2.verificar_proximidade(partida.aluno.get_rect())


def responder(certa):
    indice = fase2.perguntas[fase2.etapa]["resposta"]
    if not certa:
        indice = (indice + 1) % 3
    fase2.tratar_tecla([pygame.K_1, pygame.K_2, pygame.K_3][indice])


def na_porta():
    ir_para(fase2.porta.centerx, 620)
    partida.atualizar(1 / 60)


assert partida.fase1.professor.liberado

partida.entrar_fase2()

ir_para(professor.rect.centerx, 620)
apertar_e()
assert colecao.quantidades["loops"] == 0
assert not professor.resgatado

abrir_painel()
assert fase2.painel_aberto
responder(False)
assert fase2.etapa == 0 and fase2.retorno_inicio
assert colecao.quantidades["loops"] == 0

for etapa in range(3):
    abrir_painel()
    assert fase2.painel_aberto
    responder(True)
assert fase2.resolvido
assert professor.liberado

na_porta()
assert partida.estado == "jogando"

ir_para(professor.rect.centerx, 620)
apertar_e()
apertar_e()
assert professor.resgatado
assert colecao.quantidades["loops"] == 1
assert partida.interface.tipo_recebido == "loops"

na_porta()
assert partida.fase_atual == 3

partida.reiniciar()
assert partida.fase_atual == 1
assert not fase2.resolvido
assert not professor.resgatado
assert not professor.liberado
assert colecao.quantidades["loops"] == 0

print("ok: professor 2 trancado ate responder as portas, resgate unico da anotacao de loops, porta so abre depois do resgate e reinicio")
pygame.quit()
