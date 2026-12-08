from __future__ import annotations

from pathlib import Path
import pygame

from src.config import PASTA_ASSETS_PROJETO

# Para não ficar consumindo muito do pc (ele não acabar lendo e relendo o disco sempre), coloca o cache na memória
_cache_imagens: dict[tuple[Path, tuple[int, int] | None, bool], pygame.Surface] = {}
_cache_fontes: dict[tuple[Path | None, int], pygame.font.Font] = {}


def carregar_imagem(caminho_relativo: str, tamanho: tuple[int, int] | None = None, recortar_borda: bool = False) -> pygame.Surface:
    caminho_completo = (PASTA_ASSETS_PROJETO / caminho_relativo).resolve()
    chave = (caminho_completo, tamanho, recortar_borda)

    if chave in _cache_imagens:
        return _cache_imagens[chave]

    if not caminho_completo.exists():
        raise FileNotFoundError(f"Imagem não encontrada: {caminho_completo}")

    # O convert_alpha() vai servir para converter a imagem uma vez só para o formato da janela, mas mantendo transparência
    imagem = pygame.image.load(str(caminho_completo)).convert_alpha()

    # Para desconsiderar os espaços vazios dos sprites
    if recortar_borda:
        area_util = imagem.get_bounding_rect()
        if area_util.width > 0 and area_util.height > 0:
            imagem = imagem.subsurface(area_util).copy()

    if tamanho is not None:
        # scale vai manter os pixeis nítidos na pixel art
        imagem = pygame.transform.scale(imagem, tamanho)

    _cache_imagens[chave] = imagem
    return imagem


def carregar_fonte(
    tamanho: int,
    caminho_relativo: str | None = None,
) -> pygame.font.Font:
    caminho_completo = (
        (PASTA_ASSETS_PROJETO / caminho_relativo).resolve()
        if caminho_relativo is not None
        else None
    )
    chave = (caminho_completo, tamanho)

    if chave in _cache_fontes:
        return _cache_fontes[chave]

    if caminho_completo is None:
        fonte = pygame.font.Font(None, tamanho)
    else:
        if not caminho_completo.exists():
            raise FileNotFoundError(f"Fonte não encontrada: {caminho_completo}")
        fonte = pygame.font.Font(str(caminho_completo), tamanho)

    _cache_fontes[chave] = fonte
    return fonte