
import pygame

from menu_pause import MenuPause
from partida import Partida
import sons

LARGURA, ALTURA = 1280, 720


def resetar_partida_completa():
    return Partida(LARGURA, ALTURA)


def reiniciar_fase_atual(partida):
    fase = partida.fase_atual
    vidasatuais = partida.vidas
    quantidadesatuais = partida.colecao.quantidades.copy()

    partida.reiniciar()
    partida.vidas = vidasatuais
    partida.colecao.quantidades.update(quantidadesatuais)

    if fase == 2:
        partida.entrar_fase2()
    elif fase == 3:
        partida.entrar_fase3()


def main():
    pygame.init()
    sons.carregar()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Projeto IP")
    relogio = pygame.time.Clock()

    partida = Partida(LARGURA, ALTURA)
    ui_menu_pause = MenuPause(LARGURA, ALTURA)

    estado = "menu"
    jogoemandamento = False
    rodando = True

    while rodando:
        dt = min(relogio.tick(60) / 1000, 0.05)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False

            elif evento.type == pygame.KEYDOWN:
                if estado == "menu":
                    if evento.key == pygame.K_RETURN:
                        if not jogoemandamento:
                            partida = resetar_partida_completa()
                            jogoemandamento = True
                        estado = "jogando"

                    elif evento.key == pygame.K_ESCAPE:
                        rodando = False

                elif estado == "jogando":
                    if evento.key == pygame.K_p:
                        estado = "pausado"

                    elif evento.key == pygame.K_ESCAPE:
                        rodando = False

                    elif partida.fase_atual == 2 and partida.fase2.painel_aberto:
                        partida.fase2.tratar_tecla(evento.key)

                        if partida.fase2.retorno_inicio:
                            partida.reposicionar_aluno(
                                (partida.fase2.iniciox, partida.fase2.inicioy)
                            )
                            partida.fase2.retorno_inicio = False

                    else:
                        partida.tratar_tecla(evento.key)

                elif estado == "pausado":
                    if evento.key == pygame.K_p:
                        estado = "jogando"

                    elif evento.key == pygame.K_r:
                        reiniciar_fase_atual(partida)
                        estado = "jogando"

            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                pos_clique = evento.pos

                if estado == "menu":
                    acao = ui_menu_pause.tratar_clique_menu(pos_clique)

                    if acao == "continuar":
                        estado = "jogando"

                    elif acao == "jogar":
                        partida = resetar_partida_completa()
                        jogoemandamento = True
                        estado = "jogando"

                    elif acao == "sair":
                        rodando = False

                elif estado == "pausado":
                    acao = ui_menu_pause.tratar_clique_pause(pos_clique)

                    if acao == "continuar":
                        estado = "jogando"

                    elif acao == "reiniciar":
                        reiniciar_fase_atual(partida)
                        estado = "jogando"

                    elif acao == "menu":
                        estado = "menu"

        if not rodando:
            break

        if estado == "menu":
            ui_menu_pause.desenhar_menu(
                tela,
                jogo_em_andamento=jogoemandamento,
                fase_atual=partida.fase_atual
            )

        elif estado == "jogando":
            if partida.fase_atual == 2 and partida.fase2.painel_aberto:
                partida.desenhar(tela)

            else:
                partida.atualizar(dt)

                if partida.fase_atual == 2:
                    partida.fase2.verificar_proximidade(
                        partida.aluno.get_rect()
                    )

                partida.desenhar(tela)

        elif estado == "pausado":
            partida.desenhar(tela)
            ui_menu_pause.desenhar_pause(
                tela,
                fase_atual=partida.fase_atual
            )

        pygame.display.update()

    pygame.quit()


if __name__ == "__main__":
    main()
