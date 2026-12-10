# Fase 3 — O Salão das Funções

Fase integrada ao jogo principal da equipe 10, com execução independente para testes.
Para jogar as três fases em sequência, execute `python main.py`.

## Abrir

Extraia todo o ZIP, abra um terminal nessa pasta e execute:

```sh
python -m pip install -r requirements.txt
python fase3.py
```

No Windows, caso python não funcione, use py no lugar.

## Controles

- A/D ou setas: andar.
- Espaço, W ou seta para cima: pular.
- E: interagir com manete, painel do elevador ou anotação.
- H: abrir ou fechar os controles.
- R: reiniciar a fase.
- Esc: sair.

## Percurso

1. Chame a plataforma inicial pela alavanca, embarque e acione o comando a bordo.
2. Use o elevador de subida para alcançar o caminho superior.
3. Chame a segunda plataforma, atravesse e salte até o elevador de descida.
4. Desça e percorra o caminho inferior até o elevador final.
5. Com as duas anotações anteriores, suba, colete a nota de funções e entre na arena.
6. Pressione E para enfrentar Dikastis; use Tab para consultar a pista durante as perguntas.

Os elevadores intermediários podem ser chamados dos dois andares. Há checkpoints
na chegada ao caminho superior, no caminho inferior e antes do elevador final.
A HUD é compartilhada pelas três fases; os controles aparecem apenas ao pressionar H.

## Inventário e vidas

O teste independente começa com as notas de condicionais e loops, simulando
a conclusão das fases 1 e 2. Para testar o bloqueio:

```sh
python fase3.py --sem-anotacoes
```

No jogo integrado, Partida já transfere as anotações coletadas e as vidas restantes
para Fase3(anotacoes, vidas). O modo independente simula apenas o estado inicial.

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

A exploração agora termina com um combate didático de três perguntas.
Na arena, pressione E para começar. Cada pergunta corresponde a uma anotação:
condicionais, laços e funções. Responda com 1/2/3 (teclado numérico também).
TAB mostra ou oculta uma dica da anotação atual. ENTER continua após a explicação.
Cada acerto remove uma das três vidas de Dikastis e avança a pergunta.
Cada erro remove uma vida do aluno e mantém a pergunta para nova tentativa.
As vidas restantes da exploração são mantidas. Três acertos levam à vitória;
sem vidas, há derrota. R reinicia toda a fase, inventário e combate.
Os sprites normal, dano e ataque representam espera, acerto e erro. O chefe flutua e pulsa; acertos provocam recuo, tremor e brilho. Erros acionam avanço do chefe, efeito de energia e reação visual do aluno. Cada reação dura 1,1 segundo e bloqueia novas respostas até terminar. Após o terceiro acerto e ENTER, o chefe desaparece gradualmente antes da tela de vitória.
A vitória exibe a ilustração do aluno com os dois professores e as três anotações.
Não há projéteis, ataques físicos em tempo real nem efeitos sonoros.
A conexão com a progressão das fases anteriores ainda deve ser feita no main.
Não há título da fase nem aviso de conclusão ao entrar na arena.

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

## Testar o combate

Execute python teste_combate.py. Verifica início na arena, consulta, três acertos,
respostas repetidas, perda de vidas, repetição de pergunta, derrota e reinício.

## Windows — Python compatível

Use Python 3.12 com Pygame 2.6.1. No PowerShell dentro desta pasta:

```powershell
py install 3.12
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv\Scripts\python.exe fase3.py
```

## Ajustes de estrutura e recursos

O bloco do andar superior bloqueia o personagem pelas laterais. O piso inferior
foi estendido e há proteção visível na lateral superior do elevador e no fim do mundo.
Os testes verificam os limites e impedem pular a animação com ENTER.

O arquivo assets/sprites/cenario/portal_fechado.png contém a variante inativa
do portal. É um recurso disponível; as transições por portal ainda precisam ser integradas.
