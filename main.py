import pygame

from src.cenas.cena_base import CenaBase, CenaPlaceholder, EstadoDoJogo
from src.config import ALTURA_TELA, FPS, LARGURA_TELA, NOME_JOGO

# Importação das cenas
from src.cenas.tela_config import TelaConfig
from src.cenas.tela_inicial import TelaInicial
from src.cenas.cena_md import CenaMD
from src.cenas.cena_sd import CenaSD
from src.cenas.cena_ip import CenaIP
from src.cenas.cena_cad import CenaCAD
from src.cenas.vitoria_derrota import CenaVIT, CenaDER


# Tocar a música de fundo do jogo
def tocar_musica(nome_arquivo, estado:EstadoDoJogo): # função que vai tocar as músicas de fundo
    pygame.mixer.music.fadeout(500) # faz a musica anterior parar sem um corte brusco
    pygame.mixer.music.load(nome_arquivo) # carrega o arquivo da musica
    pygame.mixer.music.set_volume(estado.volume_musica) # define o volume da musica
    pygame.mixer.music.play(-1) # o -1 serve para que a música toque em loop caso acabe

def criar_cena(nome: str, estado: EstadoDoJogo) -> CenaBase:
    # Instancia a cena pelo nome dela
    # Cada dupla substitui o placeholder pela sua fase
    # Vale lembrar que o placeholder da cena ela tem os seguintes parâmetros:
        # código da fase
        # titulo da fase
        # subtítulo da fase
        # para onde aquela fase leva (talvez, no pós-mvp, a gente não precise disso - pois o mapa seria aberto)
        # caminho do sprite (usa assim: caminho_sprite = "sprite/personagens/sprite.png")
    if nome == "config":
        return TelaConfig(estado)
    if nome == "inicio":
        tocar_musica("assets/trilha sonora/Menu Theme.mp3.mpeg", estado)
        return TelaInicial(estado)
    if nome == "cad":
        tocar_musica("assets/trilha sonora/Fase 1.mp3.mpeg", estado) # seleciona a musica a ser tocada
        return CenaCAD(estado)
    if nome == "sd":
        tocar_musica("assets/trilha sonora/Fase 2.mp3.mpeg", estado) # seleciona a musica a ser tocada
        return CenaSD(estado)
    if nome == "md":
        tocar_musica("assets/trilha sonora/Fase 3.mp3.mpeg", estado) # seleciona a musica a ser tocada
        return CenaMD(estado)
    if nome == "ip":
        tocar_musica("assets/trilha sonora/Fase 4.mp3.mpeg", estado) # seleciona a musica a ser tocada
        return CenaIP(estado)
    if nome == 'vitoria':
        tocar_musica("assets/trilha sonora/Menu Theme.mp3.mpeg", estado)
        return CenaVIT(estado)
    if nome == 'derrota':
        tocar_musica("assets/trilha sonora/Fase 2.mp3.mpeg", estado)
        return CenaDER(estado)
    
    # Exibe a tela final do jogo + música de fundo (a música tema do game)
    
    return CenaPlaceholder(
        estado, "FIM", "VITÓRIAA!", "Todos os professores foram salvos (fim do MVP)", None,
        caminho_sprite="sprites/personagens/player_v1.png",
    )


def main() -> None:
    pygame.init()
    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA), pygame.SCALED)
    pygame.display.set_caption(NOME_JOGO)
    clock = pygame.time.Clock()

    estado = EstadoDoJogo()
    cena_atual: CenaBase = criar_cena("inicio", estado)
    rodando = True

    while rodando:
        dt = clock.tick(FPS) / 1000.0
        eventos = pygame.event.get()

        for evento in eventos:
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                rodando = False

        cena_atual.processar_eventos(eventos)
        if estado.sair:
            rodando = False
            continue
        cena_atual.atualizar(dt)
        cena_atual.desenhar(tela)

        if cena_atual.proxima_cena is not None:
            cena_atual = criar_cena(cena_atual.proxima_cena, estado)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()