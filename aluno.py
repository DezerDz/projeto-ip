from pathlib import Path

import pygame

import sons


GRAVIDADE = 2200
VELOCIDADE = 340
FORCA_PULO = 1000
VELOCIDADE_MAX_QUEDA = 1400


class Aluno:
    def __init__(self, x, y):

        self.x = x
        self.y = y
        self.largura = 36
        self.altura = 64

        self.velocidade_x = 0
        self.velocidade_y = 0
        self.no_chao = False

        pasta_sprites = Path(__file__).resolve().parent / "assets" / "sprites" / "aluno"
        nomes = ["parado", "andando_01", "andando_02", "andando_03", "andando_04", "pulando"]
        imagens = {
            nome: pygame.image.load(str(pasta_sprites / f"{nome}.png")).convert_alpha()
            for nome in nomes
        }
        # Usa o mesmo recorte e escala para todas as poses, evitando saltos no tamanho.
        recorte = imagens["parado"].get_bounding_rect()
        for imagem in imagens.values():
            recorte.union_ip(imagem.get_bounding_rect())
        tamanho = (
            round(recorte.width * self.altura / recorte.height),
            self.altura,
        )
        self.sprites_direita = {
            nome: pygame.transform.smoothscale(imagem.subsurface(recorte), tamanho)
            for nome, imagem in imagens.items()
        }
        self.sprites_esquerda = {
            nome: pygame.transform.flip(imagem, True, False)
            for nome, imagem in self.sprites_direita.items()
        }
        self.olhando_direita = True
        self.sprite_atual = "parado"
        self.tempo_animacao = 0
        self.intervalo_animacao = 0.12

    def get_rect(self):
        return pygame.Rect(
            int(self.x - self.largura / 2),
            int(self.y - self.altura),
            self.largura,
            self.altura
        )


    def mover(self):
        teclas = pygame.key.get_pressed()

        self.velocidade_x = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            self.velocidade_x -= VELOCIDADE
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            self.velocidade_x += VELOCIDADE

        if self.velocidade_x > 0:
            self.olhando_direita = True
        elif self.velocidade_x < 0:
            self.olhando_direita = False


    def pular(self):
        if self.no_chao:
            self.velocidade_y = -FORCA_PULO
            self.no_chao = False
            sons.tocar("pulo")


    def aplicar_gravidade(self, dt):
        self.velocidade_y += GRAVIDADE * dt
        if self.velocidade_y > VELOCIDADE_MAX_QUEDA:
            self.velocidade_y = VELOCIDADE_MAX_QUEDA


    def checar_colisao(self, y_antes, superficies):
        self.no_chao = False


        if self.velocidade_y < 0:
            return

        esquerda = self.x - self.largura / 2
        direita = self.x + self.largura / 2

        for superficie in superficies:
            em_cima = direita > superficie.left and esquerda < superficie.right
            passou_do_topo = y_antes <= superficie.top <= self.y

            if em_cima and passou_do_topo:
                self.y = superficie.top
                self.velocidade_y = 0
                self.no_chao = True
                return


    def bloquear_paredes(self, paredes):
        for parede in paredes:
            if self.get_rect().colliderect(parede):
                if self.x < parede.centerx:
                    self.x = parede.left - self.largura / 2
                else:
                    self.x = parede.right + self.largura / 2

    def tocou_perigo(self, perigos):
        caixa = self.get_rect().inflate(-12, -8)
        for perigo in perigos:
            if caixa.colliderect(perigo):
                return True
        return False


    def limitar_bordas(self, largura_mundo):
        metade = self.largura / 2
        if self.x < metade:
            self.x = metade
        if self.x > largura_mundo - metade:
            self.x = largura_mundo - metade

    def update(self, dt, superficies, largura_mundo, paredes=()):
        self.mover()
        self.aplicar_gravidade(dt)

        self.x += self.velocidade_x * dt
        self.bloquear_paredes(paredes)

        y_antes = self.y
        self.y += self.velocidade_y * dt

        self.checar_colisao(y_antes, superficies)
        self.limitar_bordas(largura_mundo)
        self.atualizar_animacao(dt)


    def atualizar_animacao(self, dt):
        if not self.no_chao:
            self.sprite_atual = "pulando"
            self.tempo_animacao = 0
        elif self.velocidade_x != 0:
            self.tempo_animacao = (self.tempo_animacao + dt) % (4 * self.intervalo_animacao)
            quadro = int(self.tempo_animacao / self.intervalo_animacao) + 1
            self.sprite_atual = f"andando_{quadro:02d}"
        else:
            self.sprite_atual = "parado"
            self.tempo_animacao = 0

    def draw(self, tela, camerax):
        sprites = self.sprites_direita if self.olhando_direita else self.sprites_esquerda
        imagem = sprites[self.sprite_atual]
        rect = imagem.get_rect(
            midbottom=(round(self.x - camerax), round(self.y))
        )
        tela.blit(imagem, rect)