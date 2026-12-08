import pygame
from src.entidades.jogador import Jogador
from src.entidades.bloco import Bloco
from src.entidades.objeto_jogo import ObjetoDeJogo

#Função para retornar o jogador 
def criar_jogador() -> Jogador:

    return Jogador((200, 504), 64, 80, 'midbottom', 12, 25)


#Função para retornar a lista de pisos (colisões) e quantos deles não precisam de sprites extras
def criar_lista_pisos() -> tuple[list[Bloco], int]:

    n:int = 3
    
    lista:list[Bloco] = list()

    lista.append(Bloco((0, 576), 1024, 72, 'bottomleft'))

    lista.append(Bloco((495, 504), 75, 95, 'midbottom'))

    lista.append(Bloco((230, 385), 300, 1, 'midbottom'))

    return (lista, n)

#Função para retornar lista com os retângulos de todos laptops para interação
def criar_lista_portais() -> list[ObjetoDeJogo]:

    lista:list[ObjetoDeJogo] = list()

    lista.append(Bloco((180,350), 135, 70, 'midbottom'))

    return lista

#Função para mudar o tamanho da imagem dos pisos para caber na caixa de colisão
def scale_bloco(imagem:pygame.Surface, bloco:Bloco) -> pygame.Surface:

    return pygame.transform.scale(imagem, (bloco._comprimento, bloco._altura))