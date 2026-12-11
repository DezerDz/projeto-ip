"""Menu ilustrado: clique alinhado, modal e fluxo real de pausa e retomada."""
import os
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
from unittest.mock import patch
from types import SimpleNamespace
import pygame
pygame.init();tela=pygame.display.set_mode((1280,720))
from menus import MenuPause
m=MenuPause(1280,720)
for largura,altura in ((1280,720),(960,540)):
    ui=MenuPause(largura,altura);t=pygame.Surface((largura,altura));ui.desenhar_menu(t)
    for acao in ('jogar','controles','sair'):
        assert ui.tratar_clique_menu(ui.botoes_menu[acao].center)==acao
    ui.controles_abertos=True;ui.desenhar_menu(t)
    assert ui.tratar_clique_menu(ui.botoes_menu['jogar'].center) is None
    assert ui.tratar_clique_menu(ui.botao_voltar_controles.center)=='fechar_controles'
    ui.controles_abertos=False;ui.desenhar_menu(t,True,3)
    assert ui.tratar_clique_menu(ui.botoes_menu['continuar'].center)=='continuar'
# Executa o main verdadeiro com eventos de teclado e mouse.
import main
instancias=[]
class MenuObservado(MenuPause):
    def __init__(self,*args):
        super().__init__(*args);instancias.append(self)
    def desenhar_menu(self,*args,**kwargs):
        super().desenhar_menu(*args,**kwargs)
    def desenhar_pause(self,*args,**kwargs):
        return super().desenhar_pause(*args,**kwargs)
key=lambda k:pygame.event.Event(pygame.KEYDOWN,key=k)
click=lambda x,y:pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=(x,y))
eventos=[[],[click(220,470)],[key(pygame.K_ESCAPE)],[key(pygame.K_RETURN)],
         [key(pygame.K_p)],[click(640,471)],[click(220,655)],
         [key(pygame.K_p)],[key(pygame.K_r)],[key(pygame.K_ESCAPE)]]
indice=0
def proximo():
    global indice
    assert indice<len(eventos),'O loop não encerrou corretamente'
    e=eventos[indice];indice+=1;return e
with patch.object(main,'MenuPause',MenuObservado), patch.object(pygame.event,'get',proximo), \
     patch.object(pygame.time,'Clock',return_value=SimpleNamespace(tick=lambda _:16)), \
     patch.object(main.sons,'tocar') as tocar:
    main.main()
    assert indice==10 and tocar.call_count>=6
    assert not instancias[0].controles_abertos
print('OK: arte, botões em duas resoluções, bloqueio do modal, Enter, controles, pausa, voltar ao menu, continuar e reiniciar.')
