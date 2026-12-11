import pygame

from src.cenas.cena_base import CenaBase, EstadoDoJogo
from src.config import ALTURA_TELA, COR_DESTAQUE, COR_FUNDO, COR_SECUNDARIA, COR_TEXTO, LARGURA_TELA
from src.sistemas.recursos import carregar_fonte

PASSO_VOLUME = 0.1

class TelaConfig(CenaBase):
    def __init__(self, estado: EstadoDoJogo) -> None:
        super().__init__(estado)
        self.fonte_titulo = carregar_fonte(36)
        self.fonte = carregar_fonte(24)

        if not hasattr(self.estado, "volume_musica"):
            self.estado.volume_musica = 0.7

        centro_x = LARGURA_TELA // 2
        centro_y = ALTURA_TELA // 2

        self.rect_menos = pygame.Rect(0, 0, 64, 52)
        self.rect_menos.center = (centro_x - 110, centro_y)

        self.rect_mais = pygame.Rect(0, 0, 64, 52)
        self.rect_mais.center = (centro_x + 110, centro_y)

        self.rect_voltar = pygame.Rect(0, 0, 220, 56)
        self.rect_voltar.center = (centro_x, centro_y + 130)

    def _alterar_volume(self, delta: float) -> None:
        novo_vol = max(0.0, min(1.0, round(self.estado.volume_musica + delta, 2)))
        self.estado.volume_musica = novo_vol
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(self.estado.volume_musica)

    def processar_eventos(self, eventos: list[pygame.event.Event]) -> None:
        for evento in eventos:
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.rect_menos.collidepoint(evento.pos):
                    self._alterar_volume(-PASSO_VOLUME)
                elif self.rect_mais.collidepoint(evento.pos):
                    self._alterar_volume(PASSO_VOLUME)
                elif self.rect_voltar.collidepoint(evento.pos):
                    self.proxima_cena = "inicio"

            elif evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_LEFT, pygame.K_MINUS, pygame.K_KP_MINUS):
                    self._alterar_volume(-PASSO_VOLUME)
                elif evento.key in (pygame.K_RIGHT, pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                    self._alterar_volume(PASSO_VOLUME)
                elif evento.key == pygame.K_BACKSPACE:
                    self.proxima_cena = "inicio"

    def atualizar(self, dt: float) -> None:
        pass

    def desenhar(self, tela: pygame.Surface) -> None:
        tela.fill(COR_FUNDO)
        mouse_pos = pygame.mouse.get_pos()

        titulo = self.fonte_titulo.render("CONFIGURAÇÕES", True, COR_TEXTO)
        tela.blit(titulo, titulo.get_rect(center=(LARGURA_TELA // 2, 110)))

        pct = int(round(self.estado.volume_musica * 100))
        texto_vol = self.fonte.render(f"Volume da música: {pct}%", True, COR_TEXTO)
        tela.blit(texto_vol, texto_vol.get_rect(center=(LARGURA_TELA // 2, LARGURA_TELA // 2 - 70)))

        for rect, rotulo in ((self.rect_menos, "-"), (self.rect_mais, "+"), (self.rect_voltar, "Voltar")):
            hover = rect.collidepoint(mouse_pos)
            cor_borda = COR_DESTAQUE if hover else COR_SECUNDARIA
            pygame.draw.rect(tela, (38, 42, 58), rect, border_radius=8)
            pygame.draw.rect(tela, cor_borda, rect, 2, border_radius=8)
            surf = self.fonte.render(rotulo, True, COR_TEXTO)
            tela.blit(surf, surf.get_rect(center=rect.center))