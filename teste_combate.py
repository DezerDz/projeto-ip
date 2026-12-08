import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import pygame
pygame.init()
pygame.display.set_mode((1280,720))
from fase3_jogavel import Fase3, DT

def arena():
    f=Fase3(('condicionais','loops'))
    f.anotacoes.add('funcoes')
    f.passagem_aberta=True
    f.parede_y=-360
    f.aluno.x,f.aluno.y=2200,340
    f.estado='arena'
    f.update(DT,[pygame.K_e])
    assert f.estado=='combate'
    return f

f=arena()
f.update(DT,[pygame.K_TAB])
assert f.consultando_nota
# Acerto, bloqueio de spam, próxima pergunta, três acertos e vitória.
for tecla in (pygame.K_2,pygame.K_3,pygame.K_1):
    vida=f.combate.vida
    f.update(DT,[tecla,tecla])
    assert f.combate.vida==vida-1
    f.update(DT,[tecla])
    assert f.combate.vida==vida-1
    f.draw(pygame.display.get_surface())
    f.update(DT,[pygame.K_RETURN])
assert f.estado=='vitoria' and f.vidas==3
f.draw(pygame.display.get_surface())
f.update(DT,[pygame.K_r])
assert f.estado=='jogando' and f.combate.vida==3
# Erro não avança; uma vida por tentativa; derrota e reinício.
f=arena()
for tentativa in range(3):
    f.update(DT,[pygame.K_1,pygame.K_3])
    assert f.vidas==2-tentativa and f.combate.indice==0 and f.combate.vida==3
    f.draw(pygame.display.get_surface())
    if tentativa<2:
        f.update(DT,[pygame.K_RETURN])
assert f.estado=='derrota'
f.update(DT,[pygame.K_r])
assert f.vidas==3 and f.combate.estado=='pergunta'
print('OK: entrada, consulta, tres acertos, anti-spam, dano, repeticao, derrota, reinicio e desenho.')
pygame.quit()
