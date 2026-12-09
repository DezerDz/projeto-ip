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


def escolher_placa(correta):
    placa = [p for p in fase2.placas if p["correto"] == correta][0]
    ir_para(placa["rect"].centerx, placa["rect"].bottom)
    apertar_e()


def na_porta():
    ir_para(fase2.porta.centerx, 620)
    partida.atualizar(1 / 60)


assert partida.fase1.professor.liberado

partida.entrar_fase2()

ir_para(professor.rect.centerx, 620)
apertar_e()
assert colecao.quantidades["loops"] == 0
assert not professor.resgatado

escolher_placa(False)
assert fase2.etapa == 0
assert colecao.quantidades["loops"] == 0

for etapa in range(3):
    escolher_placa(True)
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

print("ok: professor 2 trancado ate resolver as placas, resgate unico da anotacao de loops, porta so abre depois do resgate e reinicio")
pygame.quit()
