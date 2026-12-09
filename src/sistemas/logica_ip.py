import pygame
from src.entidades.jogador import Jogador
from src.entidades.bloco import Bloco
from src.entidades.objeto_jogo import ObjetoDeJogo

#Função para retornar o jogador 
def criar_jogador() -> Jogador:

    return Jogador((200, 5510), 48, 80, 'midbottom', 12, 25)


#Função para retornar a lista de pisos (colisões) e quantos deles não precisam de sprites extras
def criar_lista_pisos() -> list[Bloco | str]:
    
    lista:list[Bloco | str] = list()

    lista.append('desligar sprites')

    lista.append(Bloco((0, 0), 100, 10000, 'topright'))

    lista.append(Bloco((0, 5510), 10000, 100, 'topleft'))

    lista.append(Bloco((476, 5510), 75, 100, 'midbottom'))

    lista.append(Bloco((220, 5390), 290, 1, 'midbottom'))

    lista.append(Bloco((1200, 5390), 290, 1, 'midbottom'))

    lista.append(Bloco((2075, 5510), 75, 95, 'midbottom'))

    lista.append(Bloco((3030, 5390), 290, 1, 'midbottom'))

    lista.append(Bloco((3700, 5390), 290, 1, 'midbottom'))

    lista.append(Bloco((4575, 5510), 75, 95, 'midbottom'))

    lista.append(Bloco((5535, 5390), 290, 1, 'midbottom'))

    lista.append(Bloco((5205, 5000), 100, 10000, 'bottomright'))

    lista.append(Bloco((5945, 5500), 100, 4985, 'bottomleft'))

    lista.append(Bloco((6000, 515), 2000, 100, 'topleft'))

    lista.append(Bloco((7136, 0), 100, 1000, 'topleft'))

    lista.append(Bloco((6722, 400), 290, 1, 'midbottom'))

    lista.append('ligar sprites')  

    lista.append(Bloco((1750, 5510), 30, 220, 'midbottom'))

    lista.append(Bloco((5750, 5200), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 5000), 150, 30, 'midbottom'))
    
    lista.append(Bloco((5750, 4800), 150, 30, 'midbottom'))
        
    lista.append(Bloco((5450, 4600), 150, 30, 'midbottom'))
        
    lista.append(Bloco((5450, 4400), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 4200), 150, 30, 'midbottom'))
        
    lista.append(Bloco((5450, 4000), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 3800), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 3600), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 3400), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 3200), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 3000), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 2800), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 2600), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 2400), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 2200), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 2000), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 1800), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 1600), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 1400), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 1200), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 1000), 150, 30, 'midbottom'))

    lista.append(Bloco((5450, 800), 150, 30, 'midbottom'))

    return lista

#Função para retornar lista com os retângulos de todos laptops para interação
def criar_lista_portais() -> list[ObjetoDeJogo]:

    lista:list[ObjetoDeJogo] = list()

    lista.append(Bloco((180,5350), 135, 70, 'midbottom'))

    lista.append(Bloco((5468, 5350), 135, 70, 'midbottom'))

    return lista

#Função para mudar o tamanho da imagem dos pisos para caber na caixa de colisão
def scale_bloco(imagem:pygame.Surface, bloco:Bloco) -> pygame.Surface:

    return pygame.transform.scale(imagem, (bloco._comprimento, bloco._altura))