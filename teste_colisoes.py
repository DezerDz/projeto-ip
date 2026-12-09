import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from aluno import Aluno

pygame.init()
pygame.display.set_mode((1280, 720))

DT = 1 / 60
CHAO_Y = 620
chao = pygame.Rect(0, CHAO_Y, 3000, 100)
aluno = Aluno(0, 0)


def comecar(x, direcao):
    aluno.x, aluno.y = x, CHAO_Y
    aluno.velocidade_x = aluno.velocidade_y = 0
    aluno.no_chao = True
    aluno.mover = lambda: setattr(aluno, "velocidade_x", 340 * direcao)


def rodar(quadros, superficies=(chao,), paredes=(), perigos=(), pular_em=None):
    tocou = False
    caiu = False
    for quadro in range(quadros):
        if quadro == pular_em:
            aluno.pular()
        aluno.update(DT, list(superficies), 3000, paredes)
        tocou = tocou or aluno.tocou_perigo(perigos)
        caiu = caiu or aluno.get_rect().top > 720
    return tocou, caiu


def conseguiu_passar(superficies, perigos, destino):
    for quadro in range(60, 130):
        comecar(150, 1)
        tocou, caiu = rodar(250, superficies, perigos=perigos, pular_em=quadro)
        if not tocou and not caiu and aluno.x > destino:
            return True
    return False


parede = pygame.Rect(800, 470, 30, 150)

comecar(150, 1)
rodar(300, paredes=[parede])
assert aluno.get_rect().right <= parede.left

comecar(1500, -1)
rodar(300, paredes=[parede])
assert aluno.get_rect().left >= parede.right

comecar(150, 1)
rodar(300, paredes=[])
assert aluno.x > parede.right

comecar(790, -1)
rodar(5, paredes=[parede])
assert aluno.get_rect().right <= parede.left

comecar(825, 1)
rodar(5, paredes=[parede])
assert aluno.get_rect().left >= parede.right

espinhos = pygame.Rect(800, CHAO_Y - 30, 170, 30)

comecar(150, 1)
tocou, caiu = rodar(250, perigos=[espinhos])
assert tocou

assert conseguiu_passar([chao], [espinhos], espinhos.right + 30)

pisos = [pygame.Rect(0, CHAO_Y, 800, 100), pygame.Rect(1020, CHAO_Y, 2000, 100)]
assert conseguiu_passar(pisos, [], 1020)

print("ok: paredes, barreira aberta, aluno preso na parede, espinhos, pulo sobre espinhos (170 px) e sobre vao (220 px)")
pygame.quit()