import pygame

from menu_pause import MenuPause
from partida import Partida

LARGURA, ALTURA = 1280, 720


def _resetar_partida_completa():
    return Partida(LARGURA, ALTURA)


def _reiniciar_fase_atual(partida):
    fase = partida.fase_atual
    vidas_atuais = partida.vidas
    colecao_atual = partida.colecao

    partida.reiniciar_jogo()
    partida.vidas = vidas_atuais
    partida.colecao = colecao_atual

    if fase == 2:
        partida.entrar_fase2()
    elif fase == 3:
        partida.entrar_fase3()


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Projeto IP")
    relogio = pygame.time.Clock()

    partida = Partida(LARGURA, ALTURA)
    ui_menu_pause = MenuPause(LARGURA, ALTURA)

    estado = "menu"
    jogo_em_andamento = False
    rodando = True

    while rodando:
        dt = min(relogio.tick(60) / 1000, 0.05)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False

            elif evento.type == pygame.KEYDOWN:
                if estado == "menu":
                    if evento.key == pygame.K_RETURN:
                        if not jogo_em_andamento:
                            partida = _resetar_partida_completa()
                            jogo_em_andamento = True
                        estado = "jogando"
                    elif evento.key == pygame.K_ESCAPE:
                        rodando = False

                elif estado == "jogando":
                    if evento.key == pygame.K_p:
                        estado = "pausado"
                    elif evento.key == pygame.K_ESCAPE:
                        rodando = False
                    else:
                        partida.tratar_tecla(evento.key)

                elif estado == "pausado":
                    if evento.key == pygame.K_p:
                        estado = "jogando"
                    elif evento.key == pygame.K_r:
                        _reiniciar_fase_atual(partida)
                        estado = "jogando"

            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                pos_clique = evento.pos

                if estado == "menu":
                    acao = ui_menu_pause.tratar_clique_menu(pos_clique)
                    if acao == "continuar":
                        estado = "jogando"
                    elif acao == "jogar":
                        partida = _resetar_partida_completa()
                        jogo_em_andamento = True
                        estado = "jogando"
                    elif acao == "sair":
                        rodando = False

                elif estado == "pausado":
                    acao = ui_menu_pause.tratar_clique_pause(pos_clique)
                    if acao == "continuar":
                        estado = "jogando"
                    elif acao == "reiniciar":
                        _reiniciar_fase_atual(partida)
                        estado = "jogando"
                    elif acao == "menu":
                        estado = "menu"

        if not rodando:
            break

        if estado == "menu":
            ui_menu_pause.desenhar_menu(
                tela, jogo_em_andamento=jogo_em_andamento, fase_atual=partida.fase_atual
            )

        elif estado == "jogando":
            partida.atualizar(dt)
            partida.desenhar(tela)

        elif estado == "pausado":
            partida.desenhar(tela)
            ui_menu_pause.desenhar_pause(tela, fase_atual=partida.fase_atual)

        pygame.display.update()

    pygame.quit()


if __name__ == "__main__":
    main()
