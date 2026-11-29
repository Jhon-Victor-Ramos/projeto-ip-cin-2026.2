from __future__ import annotations

from abc import ABC, abstractmethod
import pygame

from src.config import COR_DESTAQUE, COR_FUNDO, COR_SECUNDARIA, COR_TEXTO


class EstadoDoJogo:
    # Dados que serão compartilhados entre todas as fases do MVP
    def __init__(self) -> None:
        self.fases_concluidas: list[str] = []
        self.professores_resgatados: list[str] = []
        self.operadores_restantes: list[str] = []
        self.atributos_jogador: dict[str, float] = {
            "velocidade_andar": 4.0,
            "velocidade_pulo": 12.0,
        }


class CenaBase(ABC):
    # Um contrato padrão que todas as fases precisam/devem herdar
    def __init__(self, estado: EstadoDoJogo) -> None:
        self.estado: EstadoDoJogo = estado
        self.proxima_cena: str | None = None

    @abstractmethod
    def processar_eventos(self, eventos: list[pygame.event.Event]) -> None:
        pass

    @abstractmethod
    def atualizar(self, dt: float) -> None:
        pass

    @abstractmethod
    def desenhar(self, tela: pygame.Surface) -> None:
        pass


class CenaPlaceholder(CenaBase):
    # Tela temporária só para validar o fluxo e o EstadoDoJogo antes das fases de verdade mesmo
    def __init__(
        self,
        estado: EstadoDoJogo,
        codigo_fase: str,
        titulo: str,
        subtitulo: str,
        destino: str | None,
    ) -> None:
        super().__init__(estado)
        self._codigo_fase = codigo_fase
        self._titulo = titulo
        self._subtitulo = subtitulo
        self._destino = destino
        self._fonte_titulo = pygame.font.Font(None, 56)
        self._fonte_texto = pygame.font.Font(None, 32)
        self._fonte_menor = pygame.font.Font(None, 26)

    def processar_eventos(self, eventos: list[pygame.event.Event]) -> None:
        for evento in eventos:
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_RETURN:
                if self._destino is not None:
                    if self._codigo_fase not in self.estado.fases_concluidas:
                        self.estado.fases_concluidas.append(self._codigo_fase)
                    self.proxima_cena = self._destino

    def atualizar(self, dt: float) -> None:
        pass

    def desenhar(self, tela: pygame.Surface) -> None:
        tela.fill(COR_FUNDO)
        largura, altura = tela.get_size()

        texto_tela_titulo = self._fonte_titulo.render(self._titulo, True, COR_DESTAQUE)
        texto_tela_subtitulo = self._fonte_texto.render(self._subtitulo, True, COR_TEXTO)

        qtd_fases_concluidas = len(self.estado.fases_concluidas) if self.estado.fases_concluidas else "Nenhuma"
        texto_tela_qtd_fases_concluidas = self._fonte_menor.render(
            f"EstadoDoJogo | Quantidade de fases concluídas: {qtd_fases_concluidas}",
            True,
            COR_SECUNDARIA,
        )

        aviso = (
            "Pressione ENTER para avançar"
            if self._destino
            else "Fim do jogo :D"
        )
        texto_tela_aviso = self._fonte_texto.render(aviso, True, COR_SECUNDARIA)

        tela.blit(texto_tela_titulo, texto_tela_titulo.get_rect(center=(largura // 2, altura // 2 - 70)))
        tela.blit(texto_tela_subtitulo, texto_tela_subtitulo.get_rect(center=(largura // 2, altura // 2 - 10)))
        tela.blit(texto_tela_qtd_fases_concluidas, texto_tela_qtd_fases_concluidas.get_rect(center=(largura // 2, altura // 2 + 45)))
        tela.blit(texto_tela_aviso, texto_tela_aviso.get_rect(center=(largura // 2, altura // 2 + 105)))