import pygame

from src.cenas.cena_base import CenaBase, CenaPlaceholder, EstadoDoJogo
from src.config import ALTURA_TELA, FPS, LARGURA_TELA, NOME_JOGO


def criar_cena(nome: str, estado: EstadoDoJogo) -> CenaBase:
    # Instancia a cena pelo nome dela
    # Cada dupla substitui o placeholder pela sua fase
    # Vale lembrar que o placeholder da cena ela tem os seguintes parâmetros:
        # código da fase
        # titulo da fase
        # subtítulo da fase
        # para onde aquela fase leva (talvez, no pós-mvp, a gente não precise disso - pois o mapa seria aberto)
        # caminho do sprite (usa assim: caminho_sprite = "sprite/personagens/sprite.png")
    if nome == "cad":
        return CenaPlaceholder(
            estado, "CAD", "Fase 1: CAD (Empatize)", "Date-sim para achar Alex", "sd",
            caminho_sprite="sprites/personagens/Alex.png",
        )
    if nome == "sd":
        return CenaPlaceholder(
            estado, "SD", "Fase 2: SD (Uns e Zeros)", "Portas lógicas e 3 circuitos até Stefan", "md",
            caminho_sprite = "sprites/personagens/Stefan.png",
        )
    if nome == "md":
        return CenaPlaceholder(
            estado, "MD", "Fase 3: MD (A Fase Trivial)", "5 equações para libertar Nivan", "ip",
            caminho_sprite = "sprites/personagens/Nivan.png",
        )
    if nome == "ip":
        return CenaPlaceholder(
            estado, "IP", "Fase 4: IP (Epílogo à Programação)", "Plataforma e hackeando o jogo :O", "fim",
            caminho_sprite="sprites/personagens/Navin.png",
        )
    return CenaPlaceholder(
        estado, "FIM", "VITÓRIAA!", "Todos os professores foram salvos (fim do MVP)", None,
        caminho_sprite = "sprites/personagens/player_v1.png",
    )


def main() -> None:
    pygame.init()
    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA), pygame.SCALED)
    pygame.display.set_caption(NOME_JOGO)
    clock = pygame.time.Clock()

    estado = EstadoDoJogo()
    cena_atual: CenaBase = criar_cena("cad", estado)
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
        cena_atual.atualizar(dt)
        cena_atual.desenhar(tela)

        if cena_atual.proxima_cena is not None:
            cena_atual = criar_cena(cena_atual.proxima_cena, estado)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()