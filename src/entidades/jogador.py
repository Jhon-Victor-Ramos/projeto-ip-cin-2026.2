from __future__ import annotations

import pygame

from .objeto_jogo import ObjetoDeJogo

class Jogador(ObjetoDeJogo): #Classe filha de Objeto de Jogo. Possui velocidades e um método para movimentação

    def __init__(self, pos_inicial:tuple[float,float], comprimento:float, altura:float, modo:str, velocidade_andar:float, velocidade_pulo:float):
        
        super().__init__(pos_inicial, comprimento, altura, modo)

        self._velocidade_andar:float = velocidade_andar

        self._velocidade_horizontal:float = 0

        self._velocidade_pulo:float = velocidade_pulo #Note que um pulo para cima tem que usar a negação deste valor

        self._velocidade_vertical:float = 0

        self._sprite_esquerda: pygame.Surface | None = None
        self._sprite_direita: pygame.Surface | None = None


    def definir_sprite(self, caminho_relativo: str, tamanho: tuple[int,int] | None = None, direcao_original: str = "esquerda", recortar_borda: bool = False) -> None:
        super().definir_sprite(caminho_relativo, tamanho, recortar_borda=recortar_borda)
        sprite_contrario = pygame.transform.flip(self._surface, True, False)

        if direcao_original == "esquerda":
            self._sprite_esquerda = self._surface
            self._sprite_direita = sprite_contrario
        else:
            self._sprite_direita = self._surface
            self._sprite_esquerda = sprite_contrario


    def _atualiza_direcao(self) -> None:
        if (not self._usando_sprite or self._sprite_esquerda is None or self._sprite_direita is None):
            return

        # olha para onde o jogador está andando e atualiza
        if self._velocidade_horizontal > 0:
            self._surface = self._sprite_direita
        elif self._velocidade_horizontal < 0:
            self._surface = self._sprite_esquerda

    def mover(self) -> None:
        self._atualiza_direcao()
        self._pos_atual = (self._pos_atual[0] + self._velocidade_horizontal, self._pos_atual[1] + self._velocidade_vertical)

    def mover_horizontal(self) -> None: #Método para movimentar apenas no eixo horizontal
        self._atualiza_direcao()
        self._pos_atual = (self._pos_atual[0] + self._velocidade_horizontal, self._pos_atual[1])

    def mover_vertical(self) -> None: #Método para movimentar apenas no eixo vertical

        self._pos_atual = (self._pos_atual[0], self._pos_atual[1] + self._velocidade_vertical)

    #Separar a movimentação em dois instantes diferentes facilita muito checar e lidar com colisões
