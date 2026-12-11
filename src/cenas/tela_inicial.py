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
        self.rect_iniciar = pygame.Rect(0, 0, 360, 64)
        self.rect_iniciar.center = (LARGURA_TELA - 815, ALTURA_TELA // 2 + 20)

        self.rect_config = pygame.Rect(0, 0, 360, 64)
        self.rect_config.center = (LARGURA_TELA - 815, ALTURA_TELA // 2 + 100)

    def processar_eventos(self, eventos: list[pygame.event.Event]) -> None:
        self.rect_sair = pygame.Rect(0, 0, 360, 64)
        self.rect_sair.center = (LARGURA_TELA - 815, ALTURA_TELA // 2 + 181)
        for evento in eventos:
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.rect_iniciar.collidepoint(evento.pos):
                    self.proxima_cena = "cad"
                elif self.rect_config.collidepoint(evento.pos):
                    self.proxima_cena = "config"
                elif self.rect_sair.collidepoint(evento.pos):
                    self.estado.sair = True
    def atualizar(self, dt: float) -> None:
        pass

    def desenhar(self, tela: pygame.Surface) -> None:
        tela.fill(COR_FUNDO)

        if self.imagem_fundo is not None:
            tela.blit(self.imagem_fundo, (0, 0))

        mouse_pos = pygame.mouse.get_pos()

        if self.rect_iniciar.collidepoint(mouse_pos):
            pygame.draw.rect(tela, COR_DESTAQUE, self.rect_iniciar, 2, border_radius=8)

        if self.rect_sair.collidepoint(mouse_pos):
            pygame.draw.rect(tela, COR_DESTAQUE, self.rect_sair, 2, border_radius=8)

        mouse_pos = pygame.mouse.get_pos()

        for rect in (self.rect_iniciar, self.rect_config, self.rect_sair):
            if rect.collidepoint(mouse_pos):
                pygame.draw.rect(tela, COR_DESTAQUE, rect, 2, border_radius=8)