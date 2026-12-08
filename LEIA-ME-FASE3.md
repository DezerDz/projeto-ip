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
.\.venv\Scripts\python.exe fase3_jogavel.py
```

## Ajustes de estrutura e recursos

O bloco do andar superior bloqueia o personagem pelas laterais. O piso inferior
foi estendido e há proteção visível na lateral superior do elevador e no fim do mundo.
Os testes verificam os limites e impedem pular a animação com ENTER.

O arquivo assets/sprites/cenario/portal_fechado.png contém a variante inativa
do portal. É um recurso disponível; as transições por portal ainda precisam ser integradas.
