# Projeto de IP — Equipe 10

Jogo de plataforma educativo em Python e Pygame, com três fases e o chefe Dikastis.

## Executar

Use Python 3.12 e instale as dependências:

```sh
python -m pip install -r requirements.txt
python main.py
```

A/D ou setas movem o aluno; Espaço pula; E interage; H mostra os controles;
P pausa e retoma a partida. O menu de pausa permite reiniciar a fase atual.

## Fases

1. Condicionais: caminhos IF/ELSE, obstáculos e resgate do primeiro professor.
2. Repetição: quatro plataformas cíclicas, espinhos rítmicos e um percurso que
   retorna ao início enquanto o mecanismo de manutenção estiver ativo. O retorno
   não retira vidas; espinhos e quedas retiram uma vida e usam checkpoints.
   Desative o mecanismo, atravesse o portal e resgate o segundo professor para
   receber a anotação de laços e liberar a saída para a fase 3.
3. Funções: plataformas acionáveis, elevadores de subida e descida, parkour em
   dois níveis, elevador final condicionado às duas anotações e confronto com Dikastis.

As três fases compartilham a HUD de vidas e anotações. O inventário e as vidas
restantes acompanham o aluno nas transições. No combate, 1/2/3 respondem,
Tab consulta uma pista e Enter continua após a reação.

## Verificações

```sh
python teste_colisoes.py
python teste_fase2.py
python teste_percurso_fase2.py
python teste_fase3.py
python teste_elevadores.py
python teste_combate.py
python teste_jogo_completo.py
```

O teste de percurso da fase 2 atravessa fisicamente o mapa duas vezes, verifica
uma repetição sem dano adicional, desativa o mecanismo, resgata o professor e
confere a entrada na fase 3 com as duas anotações e as vidas restantes.
