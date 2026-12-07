import os
os.environ["SDL_VIDEODRIVER"]="dummy"
os.environ["SDL_AUDIODRIVER"]="dummy"
import pygame
pygame.init()
pygame.display.set_mode((1280,720))
from fase3_jogavel import Fase3, DT

def tests():
    f=Fase3()
    f.aluno.x,f.aluno.y=1050,620
    f.interagir()
    assert "plataforma" not in f.log
    assert not f.ativar_elevador()
    assert f.elevador.target==f.elevador.start
    f.anotacoes={"condicionais"}
    assert not f.ativar_elevador()
    f.anotacoes={"condicionais","loops"}
    assert f.ativar_elevador()
    # Um segundo acionamento durante o movimento não inverte o elevador.
    assert not f.ativar_elevador()
    assert f.elevador.target==f.elevador.end
    f=Fase3(("condicionais","loops"))
    assert f.mover_plataforma()
    assert not f.mover_plataforma()
    for _ in range(150):f.update(DT)
    assert f.plataforma.x==460
    f.aluno.x,f.aluno.y=530,620
    f.aluno.no_chao=True
    assert f.mover_plataforma()
    for _ in range(170):f.update(DT)
    assert f.plataforma.x==880 and abs(f.aluno.x-950)<1
    assert f.aluno.no_chao and abs(f.aluno.y-620)<1
    # Sair da plataforma e pular não prende o aluno ao mecanismo.
    f.aluno.pular()
    f.update(DT)
    assert f.aluno.y<620
    f=Fase3(("condicionais","loops"))
    f.aluno.x,f.aluno.y=1505,620
    f.aluno.no_chao=True
    f.ativar_elevador()
    for _ in range(170):f.update(DT)
    assert f.elevador.y==340 and abs(f.aluno.y-340)<1
    # É possível chamar o elevador de volta mesmo após acioná-lo sem embarcar.
    f.aluno.x,f.aluno.y=1505,620
    f.interagir()
    assert f.elevador.target==f.elevador.start
    for _ in range(170):f.update(DT)
    assert f.elevador.y==620
    f.aluno.no_chao=True
    f.ativar_elevador()
    for _ in range(170):f.update(DT)
    assert abs(f.aluno.y-340)<1
    # Parede bloqueia a passagem antes de obter a nota.
    f.aluno.x,f.aluno.y=1930,340
    f.aluno.velocidade_y=0
    for _ in range(60):f.update(DT,direita=True)
    assert f.aluno.get_rect().right<=1960
    assert f.coletar_anotacao() and not f.coletar_anotacao()
    assert f.log.count("parede")==1
    for _ in range(180):f.update(DT,direita=True)
    assert f.estado=="arena"
    anterior=f.aluno.x
    f.update(DT,esquerda=True)
    assert f.aluno.x<anterior
    f.reiniciar()
    assert f.estado=="jogando" and "funcoes" not in f.anotacoes and not f.passagem_aberta
    for _ in range(3):
        f.aluno.y=900
        f.update(DT)
    assert f.estado=="derrota" and f.vidas==0
    f.update(DT,[pygame.K_r])
    assert f.estado=="jogando" and f.vidas==3
    print("OK: inventario, bloqueio, transporte, pulo, elevador, parede, coleta unica, arena, derrota e reinicio.")

if __name__=="__main__":
    tests()
    pygame.quit()
