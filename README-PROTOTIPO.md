# Protótipo integrado provisório

Esta branch reúne a versão demonstrada no vídeo: aluno animado, cenário com
plataformas e câmera, três vidas, reinício após queda, resgate do professor com
troca de sprite e entrega da anotação de condicionais.

## Executar

Instale Python 3 e execute na pasta do projeto:

```sh
python -m pip install -r requirements.txt
python main.py
```

Controles: A/D ou setas para andar; espaço, W ou seta para cima para pular;
E perto do professor para resgatar; R na tela final para reiniciar; Esc para sair.

## Limites desta prévia

- Demonstra apenas um percurso da primeira fase; os caminhos de if/else ainda faltam.
- O cenário foi recuperado do histórico e adaptado para um teste com uma abertura no chão.
- As regras de vidas foram conectadas ao aluno; o teste original de fases continua preservado em Sistema_Fases_e_Vida.py.
- O professor permanece livre após o resgate. A anotação é concedida uma vez.
- Após resgatar o professor, avance para a direita para ver o aviso provisório de conclusão.
- As fases 2 e 3 e o chefão ainda não estão integrados.

O arquivo cenario.py contém a classe do cenário, sem o loop de teste que abria
outra janela ao importar. main.py passa a coordenar os componentes.
