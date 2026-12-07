# Fase 3 — O Salão das Funções

Versão jogável independente para computador, criada a partir do código e dos
sprites do projeto IP da equipe 10. Não modifica o jogo principal.

## Abrir

Extraia todo o ZIP, abra um terminal nessa pasta e execute:

```sh
python -m pip install -r requirements.txt
python fase3_jogavel.py
```

No Windows, caso python não funcione, use py no lugar.

## Controles

- A/D ou setas: andar.
- Espaço, W ou seta para cima: pular.
- E: interagir com manete, painel do elevador ou anotação.
- R: reiniciar a fase.
- Esc: sair.

## Percurso

1. Vá até a primeira alavanca e pressione E para chamar a plataforma.
2. Espere ela parar na margem, embarque e pressione E novamente.
3. Atravesse até o elevador e pressione E enquanto estiver sobre ele.
4. No andar superior, vá ao pedestal e pressione E para coletar a nota.
5. Aguarde a parede subir e entre na arena do Dikastis.

Há uma alavanca na entrada e um comando a bordo da plataforma. O elevador pode ser chamado dos
dois andares, impedindo que uma ativação fora da cabine bloqueie o percurso.

## Inventário e vidas

O teste independente começa com as notas de condicionais e loops, simulando
a conclusão das fases 1 e 2. Para testar o bloqueio:

```sh
python fase3_jogavel.py --sem-anotacoes
```

Ao integrar com o restante do jogo, passe o inventário real para
Fase3(anotacoes). Se o sistema anterior usa um dicionário de quantidades,
converta apenas as chaves cujo valor é maior que zero.

São três vidas. Cair no vão retorna ao início; depois da travessia, um checkpoint
é salvo próximo ao elevador. Ao perder todas as vidas, R reinicia a fase.
Coletar a terceira nota abre a passagem uma única vez.

## O que está concluído

- Movimentação, animações e pulo do aluno usando a base existente.
- Alavanca, comandos de retorno e plataforma que transporta o aluno.
- Elevador condicionado às duas notas anteriores e transporte vertical.
- Coleta, abertura gradual da parede, colisão com a passagem fechada.
- Checkpoint, vidas, derrota e reinício.
- Chegada à arena e sprite original do Dikastis.

## Limite

A sequência de exploração chega até a arena. Ataques, dano, animações de combate,
inteligência do boss e vitória do jogo não estão implementados.
O Dikastis é uma entidade abstrata e possui três sprites: normal, dano e ataque.
A fase mostra apenas o normal; os outros estão preparados como artes para o combate futuro.
Não há efeitos sonoros nesta versão.
A conexão com a progressão das fases anteriores ainda deve ser feita no main.

Atualização visual: sem título de fase no HUD e sem aviso de conclusão ao
entrar na arena. O aluno continua se movimentando; o Dikastis permanece
sem combate. O estado interno arena permite conectar a luta posteriormente.

As anotações ficam fixas no canto superior esquerdo. As tochas e os nomes
flutuantes dos mecanismos foram removidos. Não existe uma alavanca na margem de chegada.

## Verificação

```sh
python teste_fase3.py
```

Os testes verificam inventário insuficiente, transporte nas plataformas,
retorno do elevador, pulo, parede, coleta única, chegada, derrota e reinício.

Para reproduzir o vídeo com os mesmos comandos e física da fase:

```sh
python gravar_fase3.py
```

Esse comando adicional requer FFmpeg instalado. O jogo normal não requer FFmpeg.
