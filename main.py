
import pygame

from menus import MenuPause
from partida import Partida
import sons

LARGURA, ALTURA = 1280, 720


def resetar_partida_completa():
    return Partida(LARGURA, ALTURA)


def reiniciar_fase_atual(partida):
    fase = partida.fase_atual
    vidasatuais = partida.fase3.vidas if fase == 3 else partida.vidas
    quantidadesatuais = partida.colecao.quantidades.copy()

    # Ao reiniciar a fase, mantém apenas as anotações das etapas anteriores.
    anteriores = {1: set(), 2: {"condicionais"}, 3: {"condicionais", "loops"}}[fase]
    quantidadesatuais = {tipo: quantidade if tipo in anteriores else 0
                         for tipo, quantidade in quantidadesatuais.items()}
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
    pygame.display.set_caption("Dikástofre")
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
                    if ui_menu_pause.controles_abertos:
                        if evento.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_h):
                            ui_menu_pause.controles_abertos = False
                            sons.tocar("interface")
                    elif evento.key == pygame.K_h:
                        ui_menu_pause.controles_abertos = True
                        sons.tocar("interface")
                    elif evento.key == pygame.K_RETURN:
                        if not jogoemandamento:
                            partida = resetar_partida_completa()
                            jogoemandamento = True
                        sons.tocar("interface")
                        estado = "jogando"

                    elif evento.key == pygame.K_ESCAPE:
                        rodando = False

                elif estado == "jogando":
                    if evento.key == pygame.K_p:
                        sons.tocar("interface")
                        estado = "pausado"

                    elif evento.key == pygame.K_ESCAPE:
                        rodando = False

                    else:
                        partida.tratar_tecla(evento.key)

                elif estado == "pausado":
                    if evento.key == pygame.K_p:
                        sons.tocar("interface")
                        estado = "jogando"

                    elif evento.key == pygame.K_r:
                        reiniciar_fase_atual(partida)
                        sons.tocar("interface")
                        estado = "jogando"

            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                pos_clique = evento.pos

                if estado == "menu":
                    acao = ui_menu_pause.tratar_clique_menu(pos_clique)

                    if acao in ("controles", "fechar_controles"):
                        ui_menu_pause.controles_abertos = acao == "controles"
                        sons.tocar("interface")
                    elif acao == "continuar":
                        sons.tocar("interface")
                        estado = "jogando"

                    elif acao == "jogar":
                        partida = resetar_partida_completa()
                        jogoemandamento = True
                        sons.tocar("interface")
                        estado = "jogando"

                    elif acao == "sair":
                        rodando = False

                elif estado == "pausado":
                    acao = ui_menu_pause.tratar_clique_pause(pos_clique)

                    if acao == "continuar":
                        sons.tocar("interface")
                        estado = "jogando"

                    elif acao == "reiniciar":
                        reiniciar_fase_atual(partida)
                        sons.tocar("interface")
                        estado = "jogando"

                    elif acao == "menu":
                        sons.tocar("interface")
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
            partida.atualizar(dt)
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
