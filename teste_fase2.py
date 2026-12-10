"""Regressão do loop, perigos, resgate e transferência de estado."""
import os
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
import pygame
pygame.init();tela=pygame.display.set_mode((1280,720))
from partida import Partida
from main import reiniciar_fase_atual
from fase2 import FaseDois
from aluno import Aluno
p=Partida(1280,720);p.colecao.adicionar('condicionais');p.entrar_fase2();f=p.fase2
assert len(f.mecanismos)==4 and not f.professor.liberado
p.reposicionar_aluno((3390,420));p.tratar_tecla(pygame.K_e)
assert p.colecao.quantidades['loops']==0
p.reposicionar_aluno((2945,420));p.atualizar(1/60)
assert f.voltas==1 and p.aluno.x==150 and p.vidas==3
assert p.colecao.quantidades['condicionais']==1
assert not f.interagir(p.aluno.get_rect())
p.reposicionar_aluno((1645,620));p.tratar_tecla(pygame.K_e)
assert not f.nucleo_ativo
p.reposicionar_aluno((2945,420));p.atualizar(1/60)
assert f.passou_portal and f.professor.liberado
p.reposicionar_aluno((3390,420));p.tratar_tecla(pygame.K_e);p.tratar_tecla(pygame.K_e)
assert p.colecao.quantidades['loops']==1
p.vidas=2;p.reposicionar_aluno((3550,420));p.atualizar(1/60)
assert p.fase_atual==3 and p.fase3.vidas==2
assert p.fase3.anotacoes=={'condicionais','loops'}
p.desenhar(tela)
# Retração: só a parte desenhada do espinho pode causar contato.
f=FaseDois();a=Aluno(1000,620)
f.tempo=0;assert f.altura_espinho(0)==0 and not f.tocou_espinho(a.get_rect(),0)
f.tempo=2.4;assert f.altura_espinho(0)==34 and f.tocou_espinho(a.get_rect(),0)
f.tempo=1.75;assert 0<f.altura_espinho(0)<34
assert not f.tocou_espinho(pygame.Rect(990,570,12,12),0)
# Dano retorna ao checkpoint e não restaura vidas ao reiniciar pelo menu.
p=Partida(1280,720);p.colecao.adicionar('condicionais');p.entrar_fase2();p.fase2.checkpoint=(820,620)
p.aluno.y=900;p.atualizar(1/60)
assert p.vidas==2 and (p.aluno.x,p.aluno.y)==(820,620)
p.colecao.adicionar('loops');reiniciar_fase_atual(p)
assert p.vidas==2 and p.colecao.quantidades['loops']==0 and p.colecao.quantidades['condicionais']==1
assert p.fase2.nucleo_ativo and p.fase2.voltas==0
p.fase2.invulneravel=0;p.vidas=1;p.aluno.y=900;p.atualizar(1/60)
assert p.estado=='derrota' and p.vidas==0
p.desenhar(tela);p.tratar_tecla(pygame.K_r)
assert p.fase_atual==1 and p.vidas==3
# Plataforma móvel carrega o passageiro e deixa de carregá-lo ao pular.
f=FaseDois();plat=f.mecanismos[0];plat.atualizar(0,a)
a.x,a.y=plat.rect.centerx,plat.rect.top;a.no_chao=True;a.velocidade_y=0
old=a.x;plat.atualizar(.2,a);assert a.x!=old and a.y==plat.rect.top
a.pular();old=a.x;plat.atualizar(.4,a);assert a.x==old
print('OK: loop sem dano, núcleo, quatro plataformas, espinhos, checkpoint, resgate único, transição, HUD, reinício e derrota.')
pygame.quit()
