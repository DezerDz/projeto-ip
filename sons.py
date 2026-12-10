from pathlib import Path

import pygame

PASTA = Path(__file__).resolve().parent / "assets" / "sons"
efeitos = {}


def carregar():
    try:
        pygame.mixer.init()
    except pygame.error:
        return
    for arquivo in PASTA.glob("*.wav"):
        som = pygame.mixer.Sound(str(arquivo))
        som.set_volume(0.4)
        efeitos[arquivo.stem] = som


def tocar(nome):
    if nome in efeitos:
        efeitos[nome].play()
