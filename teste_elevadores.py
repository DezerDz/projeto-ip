"""Transporte e recuperação dos elevadores intermediários da fase 3."""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import pygame
pygame.init()
pygame.display.set_mode((1280, 720))
from fase3 import Fase3, DT

for nome in ('elevador_subida', 'elevador_descida'):
    f = Fase3(('condicionais', 'loops'))
    elevador = getattr(f, nome)
    a = f.aluno
    a.x, a.y = elevador.rect.centerx, elevador.start[1]
    a.no_chao = True
    f.interagir()
    assert elevador.moving
    destino = elevador.target
    f.interagir()
    assert elevador.target == destino  # Não inverter durante o transporte.
    for _ in range(130):
        f.update(DT)
    assert elevador.y == elevador.end[1] and a.y == elevador.end[1]
    assert f.vidas == 3
    # Chamar do andar de origem mesmo com a cabine no outro andar.
    a.x, a.y = elevador.rect.centerx - 100, elevador.start[1]
    a.no_chao = True
    f.interagir()
    assert elevador.target == elevador.start
    # Chamar a partir do outro andar também funciona.
    for _ in range(130):
        elevador.update(DT, a)
    a.x, a.y = elevador.rect.centerx + 100, elevador.end[1]
    f.interagir()
    assert elevador.target == elevador.end
    f.reiniciar()
    assert getattr(f, nome).target == getattr(f, nome).start
print('OK: subida, descida, transporte, anti-inversão, chamadas dos dois andares e reinício.')
pygame.quit()
