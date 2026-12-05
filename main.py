
import pygame
from aluno import Aluno
from cenario import Cenario
from professor import Professor
from colecao import Colecao
from interface import Interface
from fase2 import fasedois

LARGURA, ALTURA = 1280, 720


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    relogio = pygame.time.Clock()
    fonte = pygame.font.Font(None, 26)
    aviso = fonte.render("E: resgatar professor", True, "white")
    cenario = Cenario(LARGURA, ALTURA)
    pisos = [pygame.Rect(0, 620, 1100, 100), pygame.Rect(1240, 620, 2600, 100)]
    superficies = pisos + cenario.plataformas
    aluno = Aluno(150, 620)
    professor = Professor(1800, 620, "condicionais")
    colecao = Colecao()
    interface = Interface()
    fase2 = fasedois()
    fase_atual = 1
    vidas = 3
    estado = "jogando"
    rodando = True

    while rodando:
        dt = min(relogio.tick(60) / 1000, 0.05)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    rodando = False
                elif evento.key == pygame.K_r and estado != "jogando":
                    aluno.x, aluno.y = 150, 620
                    aluno.velocidade_x = aluno.velocidade_y = 0
                    aluno.no_chao = False
                    aluno.olhando_direita = True
                    aluno.sprite_atual = "parado"
                    aluno.tempo_animacao = 0
                    vidas = 3
                    colecao = Colecao()
                    professor.resgatado = False
                    interface = Interface()
                    fase2.reiniciar()
                    fase_atual = 1
                    estado = "jogando"
                elif estado == "jogando":
                    if evento.key == pygame.K_h:
                        interface.controles_abertos = not interface.controles_abertos
                    elif evento.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                        aluno.pular()
                    elif evento.key == pygame.K_e:
                        if fase_atual == 1:
                            if professor.pode_resgatar(aluno.get_rect()):
                                professor.resgatar(aluno.get_rect(), colecao)
                                interface.registrar_coleta(professor.tipo_item)
                        elif fase_atual == 2:
                            if fase2.interagir(aluno.get_rect()):
                                aluno.x, aluno.y = fase2.iniciox, fase2.inicioy
                                aluno.velocidade_x = aluno.velocidade_y = 0
                                aluno.no_chao = False

        if estado == "jogando":
            aluno.update(dt, superficies, cenario.larguradomundo)

            if aluno.get_rect().top > ALTURA:
                vidas -= 1

                if fase_atual == 1:
                    aluno.x, aluno.y = 150, 620
                else:
                    aluno.x, aluno.y = fase2.iniciox, fase2.inicioy

                aluno.velocidade_x = aluno.velocidade_y = 0
                aluno.no_chao = False

                if vidas == 0:
                    estado = "derrota"
                    interface.encerrar_fase()

            if fase_atual == 1:
                if professor.resgatado and aluno.x >= 2050:
                    fase_atual = 2
                    aluno.x, aluno.y = fase2.iniciox, fase2.inicioy
                    aluno.velocidade_x = aluno.velocidade_y = 0
                    aluno.no_chao = False

            elif fase_atual == 2:
                if fase2.resolvido:
                    if aluno.get_rect().colliderect(fase2.porta):
                        estado = "concluida"
                        interface.encerrar_fase()

        cenario.atualizarcamera(aluno.get_rect())
        cenario.desenharceu(tela)
        cenario.desenharnuvens(tela)
        cenario.desenharmontanhas(tela)
        cenario.desenharcolinas(tela)

        for piso in pisos:
            pygame.draw.rect(tela, cenario.corterra, piso.move(-cenario.camerax, 0))
            grama = pygame.Rect(piso.x - cenario.camerax, piso.y, piso.width, 12)
            pygame.draw.rect(tela, cenario.corgrama, grama)

        cenario.desenharvegetacao(tela)
        cenario.desenharplataformas(tela)

        if fase_atual == 1:
            professor.desenhar(tela, cenario.camerax, aluno.get_rect(), aviso)
        else:
            fase2.desenhar(tela, cenario.camerax)

        aluno.draw(tela, cenario.camerax)
        interface.desenhar_hud(tela, fase_atual, vidas)
        destaque = interface.tipo_recebido if interface.destaque_ativo() else None
        colecao.desenhar(tela, destaque)

        if estado == "jogando":
            interface.desenhar_controles(tela)
            interface.desenhar_recompensa(tela, colecao)

        if estado == "derrota":
            interface.desenhar_derrota(tela)
        elif estado == "concluida":
            mensagem = "JOGO CONCLUIDO!"
            caixa = pygame.Rect(300, 265, 680, 125)
            pygame.draw.rect(tela, (30, 30, 50), caixa, border_radius=12)
            texto = fonte.render(mensagem, True, "white")
            tela.blit(texto, texto.get_rect(center=(640, 305)))
            texto = fonte.render("R: reiniciar | ESC: sair", True, "white")
            tela.blit(texto, texto.get_rect(center=(640, 350)))

        pygame.display.update()

    pygame.quit()


if __name__ == "__main__":
    main()
