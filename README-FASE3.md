# Protótipo da fase 3 — funções

Esta branch adiciona uma simulação automática independente. O jogo principal
continua sendo executado por main.py; esta prévia não está ligada à progressão
das fases nem permite controlar o aluno.

## Executar a simulação

Na pasta do repositório, com Python 3 e Pygame instalados:

```sh
python -m pip install pygame==2.6.1
python fase3_prototipo.py
```

A demonstração dura aproximadamente 18 segundos. Esc ou fechar a janela encerra.

Para verificar a sequência sem abrir uma janela:

```sh
python fase3_prototipo.py --sem-janela
```

Para gerar o vídeo, instale também FFmpeg e execute:

```sh
python fase3_prototipo.py --gravar --sem-janela
```

O vídeo fase-3-simulacao.mp4 será criado ao lado do script.

## Sequência demonstrada

1. mover_plataforma(destino): a alavanca chama a plataforma.
2. A bordo, outro acionamento leva a plataforma ao outro lado.
3. ativar_elevador(): exige as anotações de condicionais e loops.
4. coletar_anotacao(): registra a terceira anotação uma única vez.
5. abrir_passagem(): levanta a parede e revela o Dikastis.

As duas primeiras anotações são fornecidas no início apenas para testar a fase.
O script verifica também que o elevador não é ativado quando falta uma delas.
Os movimentos e as interações são programados por tempo para reproduzir o vídeo.

## Próximas etapas

- Trocar os comandos automáticos por interação do jogador.
- Integrar física, colisões e transporte do aluno nas plataformas.
- Receber o inventário real das fases anteriores.
- Criar as artes definitivas dos mecanismos e do Dikastis.
- Implementar o combate e conectar esta fase ao jogo principal.

Esta é uma base visual e lógica para testes, não uma fase jogável concluída.
