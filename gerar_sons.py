import math
import struct
import wave
from pathlib import Path

PASTA = Path(__file__).resolve().parent / "assets" / "sons"
TAXA = 22050


def nota(frequencia, duracao, volume=0.5, quadrada=False):
    quantidade = int(TAXA * duracao)
    amostras = []
    for i in range(quantidade):
        onda = math.sin(2 * math.pi * frequencia * i / TAXA)
        if quadrada:
            onda = 1 if onda > 0 else -1
        suave = min(1, i / 200, (quantidade - i) / 800)
        amostras.append(onda * volume * suave)
    return amostras


def deslizar(inicio, fim, duracao, volume=0.5):
    quantidade = int(TAXA * duracao)
    amostras = []
    fase = 0
    for i in range(quantidade):
        frequencia = inicio + (fim - inicio) * i / quantidade
        fase += 2 * math.pi * frequencia / TAXA
        suave = min(1, i / 200, (quantidade - i) / 800)
        amostras.append(math.sin(fase) * volume * suave)
    return amostras


def salvar(nome, amostras):
    with wave.open(str(PASTA / (nome + ".wav")), "wb") as arquivo:
        arquivo.setnchannels(1)
        arquivo.setsampwidth(2)
        arquivo.setframerate(TAXA)
        arquivo.writeframes(b"".join(struct.pack("<h", int(a * 32767)) for a in amostras))


PASTA.mkdir(parents=True, exist_ok=True)
salvar("pulo", deslizar(300, 600, 0.14, 0.35))
salvar("resgate", nota(523, 0.12) + nota(659, 0.12) + nota(784, 0.22))
salvar("morreu", deslizar(400, 110, 0.45, 0.4))
salvar("acerto", nota(660, 0.1) + nota(880, 0.18))
salvar("erro", nota(150, 0.28, 0.3, quadrada=True))
salvar("portal", deslizar(200, 900, 0.5, 0.35))
salvar("vitoria", nota(523, 0.15) + nota(659, 0.15) + nota(784, 0.15) + nota(1047, 0.4))
