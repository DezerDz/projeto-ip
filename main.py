import pygame
from aluno import Aluno
from cenario import Cenario
from professor import Professor
from colecao import Colecao

LARGURA, ALTURA = 1280, 720


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    relogio = pygame.time.Clock()
    fonte = pygame.font.Font(None, 26)
    aviso = fonte.render("E: resgatar professor", True, "white")
    cenario = Cenario(LARGURA, ALTURA)
    # Adaptação local: duas partes do chão deixam uma abertura para testar vidas.
    pisos = [pygame.Rect(0, 620, 1100, 100), pygame.Rect(1240, 620, 2600, 100)]
    superficies = pisos + cenario.plataformas
    aluno = Aluno(150, 620)
    professor = Professor(1800, 620, "condicionais")
    colecao = Colecao()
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
                    aluno.velocidade_y = 0
                    vidas = 3
                    colecao = Colecao()
                    professor.resgatado = False
                    estado = "jogando"
                elif estado == "jogando":
                    if evento.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                        aluno.pular()
                    elif evento.key == pygame.K_e:
                        professor.resgatar(aluno.get_rect(), colecao)
        if estado == "jogando":
            aluno.update(dt, superficies, cenario.larguradomundo)
            if aluno.get_rect().top > ALTURA:
                vidas -= 1
                aluno.x, aluno.y = 150, 620
                aluno.velocidade_x = aluno.velocidade_y = 0
                aluno.no_chao = False
                if vidas == 0:
                    estado = "derrota"
            if professor.resgatado and aluno.x >= 2050:
                estado = "concluida"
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
        professor.desenhar(tela, cenario.camerax, aluno.get_rect(), aviso)
        aluno.draw(tela, cenario.camerax)
        colecao.desenhar(tela)
        tela.blit(fonte.render(f"PREVIA LOCAL | Fase 1 | Vidas: {vidas}", True, (25, 25, 40)), (18, 78))
        tela.blit(fonte.render("A/D: andar | Espaco: pular | E: resgatar", True, (25, 25, 40)), (18, 106))
        if professor.resgatado:
            tela.blit(fonte.render("Professor livre! Anotacao recebida. Siga para a direita.", True, (25, 25, 40)), (18, 134))
        if estado != "jogando":
            mensagem = "PRIMEIRA FASE CONCLUIDA" if estado == "concluida" else "FIM DE JOGO"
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
