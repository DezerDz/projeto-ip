"""Carregamento de efeitos e emissão única nas interações da fase 3."""
import os
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
from unittest.mock import patch
import pygame
pygame.init();pygame.display.set_mode((1280,720))
import sons
from fase3 import Fase3
sons.carregar()
originais={'pulo','resgate','morreu','portal','acerto','erro','vitoria'}
novos={'mecanismo','coleta','passagem','ataque','interface'}
assert originais|novos <= sons.efeitos.keys()
for som in sons.efeitos.values():
    assert som.get_length()>0 and any(som.get_raw())
f=Fase3(('condicionais','loops'))
with patch.object(sons,'tocar') as tocar:
    assert f.mover_plataforma()
    assert not f.mover_plataforma()
    assert tocar.call_count==1 and tocar.call_args.args==('mecanismo',)
with patch.object(sons,'tocar') as tocar:
    assert f.acionar_elevador(f.elevador_subida)
    assert not f.acionar_elevador(f.elevador_subida)
    assert tocar.call_count==1
with patch.object(sons,'tocar') as tocar:
    assert f.coletar_anotacao()
    assert not f.coletar_anotacao()
    assert [c.args[0] for c in tocar.call_args_list]==['coleta','passagem']
with patch.object(sons,'tocar') as tocar:
    f.perder_vida()
    tocar.assert_called_once_with('morreu')
# A ausência de dispositivo de áudio não impede iniciar o jogo.
with patch.object(pygame.mixer,'init',side_effect=pygame.error('sem dispositivo')):
    sons.carregar()
print('OK: 12 efeitos, áudio não vazio, acionamento único, coleta, dano e ausência de dispositivo.')
pygame.quit()
