import pygame
from NRainhas import busca_tabu

# cores
COR_CASA_CLARA = (255, 242, 230)
COR_CASA_ESCURA = (32, 29, 31)
COR_FUNDO_INFO = (30, 30, 30)
COR_TEXTO = (255, 255, 255)

# tamanhos
ALTURA_BARRA_INFO = 40
TAMANHO_MAX_JANELA = 800
TAMANHO_MIN_CASA = 4
TAMANHO_MAX_CASA = 150


def calcular_tamanho_casa(n):
    tamanho = TAMANHO_MAX_JANELA // n
    tamanho = max(TAMANHO_MIN_CASA, min(TAMANHO_MAX_CASA, tamanho))
    return tamanho


# sprites (cores solidas se nao achar as imagens)
def carregar_sprites_tabuleiro(tamanho_casa):
    try:
        img_clara = pygame.image.load("tabuleiro2.png").convert()
        img_escura = pygame.image.load("tabuleiro3.png").convert()
        sprite_clara = pygame.transform.scale(img_clara, (tamanho_casa, tamanho_casa))
        sprite_escura = pygame.transform.scale(img_escura, (tamanho_casa, tamanho_casa))
        return sprite_clara, sprite_escura
    except (pygame.error, FileNotFoundError):
        print("Aviso: Nao encontrei 'tabuleiro2.png' ou 'tabuleiro3.png'. Usando cores solidas.")
        return None, None


def carregar_sprite_rainha(tamanho_casa):
    try:
        sprite = pygame.image.load("rainha.png").convert_alpha()
        lado = max(1, int(tamanho_casa * 0.9))
        sprite = pygame.transform.scale(sprite, (lado, lado))
        return sprite
    except (pygame.error, FileNotFoundError):
        print("Aviso: nao encontrei 'rainha.png' na pasta atual, usando um circulo no lugar")
        lado = max(1, int(tamanho_casa * 0.8))
        sprite = pygame.Surface((lado, lado), pygame.SRCALPHA)
        pygame.draw.circle(sprite, (200, 30, 30), (lado // 2, lado // 2), lado // 2)
        fonte = pygame.font.SysFont(None, max(10, int(lado * 0.7)))
        texto = fonte.render("D", True, (255, 255, 255))
        sprite.blit(texto, texto.get_rect(center=(lado // 2, lado // 2)))
        return sprite


# desenho
def desenhar_tabuleiro(tela, n, tamanho_casa, offset_y, sprites_casas):
    sprite_clara, sprite_escura = sprites_casas

    for linha in range(n):
        for coluna in range(n):
            x = coluna * tamanho_casa
            y = offset_y + linha * tamanho_casa
            e_casa_clara = (linha + coluna) % 2 == 0

            if sprite_clara and sprite_escura:
                sprite_atual = sprite_clara if e_casa_clara else sprite_escura
                tela.blit(sprite_atual, (x, y))
            else:
                cor = COR_CASA_CLARA if e_casa_clara else COR_CASA_ESCURA
                rect = pygame.Rect(x, y, tamanho_casa, tamanho_casa)
                pygame.draw.rect(tela, cor, rect)


def desenhar_rainhas(tela, solucao, tamanho_casa, sprite, offset_y):
    for linha, coluna in enumerate(solucao):
        centro_x = coluna * tamanho_casa + tamanho_casa // 2
        centro_y = offset_y + linha * tamanho_casa + tamanho_casa // 2
        rect_sprite = sprite.get_rect(center=(centro_x, centro_y))
        tela.blit(sprite, rect_sprite)


def desenhar_barra_info(tela, largura, resultado):
    pygame.draw.rect(tela, COR_FUNDO_INFO, pygame.Rect(0, 0, largura, ALTURA_BARRA_INFO))
    fonte = pygame.font.SysFont(None, 24)
    texto = (f"N={resultado['n']}  conflitos={resultado['melhor_custo']}  "
             f"iteracoes={resultado['iteracoes']}  tempo={resultado['tempo_total']:.3f}s")
    superficie_texto = fonte.render(texto, True, COR_TEXTO)
    tela.blit(superficie_texto, (10, ALTURA_BARRA_INFO // 2 - superficie_texto.get_height() // 2))


# entrada
def ler_n():
    while True:
        entrada = input("Digite o numero de rainhas (N): ")
        try:
            n = int(entrada)
        except ValueError:
            print("Isso nao e um numero inteiro, tente novamente")
            continue
        if n < 1:
            print("N tem que ser >= 1")
            continue
        return n


# execucao
def main():
    n = ler_n()

    # parametros
    max_iteracoes = 1000
    tenure = max(n, 5)
    limite_estagnacao = 10 * n

    print(f"\nRodando Busca Tabu para N = {n} rainhas...\n")
    resultado = busca_tabu(n, max_iteracoes, tenure, limite_estagnacao, verboso=False)
    print(f"Conflitos finais: {resultado['melhor_custo']}  "
          f"Iteracoes: {resultado['iteracoes']}  Tempo: {resultado['tempo_total']:.4f}s")

    pygame.init()
    tamanho_casa = calcular_tamanho_casa(n)
    largura = tamanho_casa * n
    altura = tamanho_casa * n + ALTURA_BARRA_INFO

    tela = pygame.display.set_mode((largura, altura))
    pygame.display.set_caption(f"N-Rainhas com Busca Tabu (N={n})")

    sprite_rainha = carregar_sprite_rainha(tamanho_casa)
    sprites_casas = carregar_sprites_tabuleiro(tamanho_casa)

    rodando = True
    relogio = pygame.time.Clock()
    while rodando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                rodando = False

        desenhar_barra_info(tela, largura, resultado)
        desenhar_tabuleiro(tela, n, tamanho_casa, ALTURA_BARRA_INFO, sprites_casas)
        desenhar_rainhas(tela, resultado["melhor_solucao"], tamanho_casa, sprite_rainha, ALTURA_BARRA_INFO)

        pygame.display.flip()
        relogio.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()