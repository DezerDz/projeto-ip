import pygame

from partida import Partida

LARGURA, ALTURA = 1280, 720


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Projeto IP")
    relogio = pygame.time.Clock()
    partida = Partida(LARGURA, ALTURA)
    rodando = True
    while rodando:
        dt = min(relogio.tick(60) / 1000, 0.05)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    rodando = False
                else:
                    partida.tratar_tecla(evento.key)
        if not rodando:
            break
        partida.atualizar(dt)
        partida.desenhar(tela)
        pygame.display.update()
    pygame.quit()


if __name__ == "__main__":
    main()
