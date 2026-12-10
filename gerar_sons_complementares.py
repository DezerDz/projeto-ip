"""Gera apenas os efeitos complementares, preservando os WAVs originais."""
from array import array
import math
from pathlib import Path
import wave

PASTA = Path(__file__).resolve().parent / 'assets' / 'sons'
TAXA = 22050


def efeito(nome, trechos):
    amostras = array('h')
    fase = 0
    for inicio, fim, duracao in trechos:
        tamanho = round(TAXA*duracao)
        for i in range(tamanho):
            frequencia = inicio+(fim-inicio)*i/max(1,tamanho-1)
            fase += 2*math.pi*frequencia/TAXA
            volume = min(1,i/110,(tamanho-i)/330)*.32
            onda = .75*math.sin(fase)+.25*math.sin(2*fase)
            amostras.append(round(32767*volume*onda))
    with wave.open(str(PASTA/(nome+'.wav')), 'wb') as arquivo:
        arquivo.setnchannels(1)
        arquivo.setsampwidth(2)
        arquivo.setframerate(TAXA)
        arquivo.writeframes(amostras.tobytes())


def main():
    PASTA.mkdir(parents=True,exist_ok=True)
    efeito('mecanismo', [(95,155,.16),(155,105,.14)])
    efeito('coleta', [(659,659,.09),(880,880,.09),(1318,1318,.16)])
    efeito('passagem', [(85,185,.42),(185,100,.15)])
    efeito('ataque', [(680,90,.28)])
    efeito('interface', [(700,1000,.06)])


if __name__ == '__main__':
    main()
