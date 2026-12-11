import pygame

from src.cenas.cena_base import CenaBase, EstadoDoJogo
from src.config import ALTURA_TELA, COR_DESTAQUE, COR_FUNDO, COR_TEXTO, LARGURA_TELA
from src.sistemas.recursos import carregar_fonte, carregar_imagem


class TelaInicial(CenaBase):
    def __init__(self, estado: EstadoDoJogo) -> None:
        super().__init__(estado)
        self.fonte_dica = carregar_fonte(24)

        #caminho pro arquivo
        try:
            self.imagem_fundo = carregar_imagem("telas/tela_inicial.jpg", (LARGURA_TELA, ALTURA_TELA))
        except FileNotFoundError:
            self.imagem_fundo = None

        #suposição de onde fica o botão por hora
        #o formato é esse aq: pygame.rect(0, 0, LARGURA_TELA, ALTURA_TELA)
        self.rect_iniciar = pygame.Rect(0, 0, 350, 64)
        self.rect_iniciar.center = (LARGURA_TELA - 815, ALTURA_TELA // 2 + 25)

    def processar_eventos(self, eventos: list[pygame.event.Event]) -> None:
        for evento in eventos:
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.rect_iniciar.collidepoint(evento.pos):
                    self.proxima_cena = "cad"
            elif evento.type == pygame.KEYDOWN and evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.proxima_cena = "cad"

    def atualizar(self, dt: float) -> None:
        pass

    def desenhar(self, tela: pygame.Surface) -> None:
        tela.fill(COR_FUNDO)

        if self.imagem_fundo is not None:
            tela.blit(self.imagem_fundo, (0, 0))