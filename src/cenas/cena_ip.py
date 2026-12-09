import pygame
from src.cenas.cena_base import CenaBase, EstadoDoJogo

#Funções para carregar texto e imagens
from src.sistemas.recursos import carregar_fonte, carregar_imagem

#Funções para facilitar a movimentação do jogador
from src.sistemas.controles import *

#Funções de colisão para as plataformas e interação
from src.sistemas.colisao import *

#Importando as classes das entidades do mapa
from src.entidades import *

#Importando as configurações globais
from src.config import *

#Importando as mecânicas da fase
from src.sistemas.logica_ip import *

#Cena da fase de IP. Responsável por lidar com o movimento, colisões, desenhar na tela e o menu.
class CenaIP(CenaBase):

    def __init__(self, estado: EstadoDoJogo) -> None:

        super().__init__(estado)

        #Atributos para comunicar entre os eventos e a movimentação. Indicam se o jogador pressionou algum botão de movimento, e em qual direção. 0 é sem movimento.
        self._movimento_horizontal:int = 0
        self._movimento_vertical:int = 0

        #Atributos relacionados com o pulo. A quantidade de pulos que o jogador pode realizar, sua gravidade, e se o botão de pulo foi solto para que outro possa ser realizado
        self._pulo_solto:bool = True
        self._qnt_pulo_max:int = 1
        self._qnt_pulo:int = self._qnt_pulo_max
        self._gravidade:float = 120

        #O objeto Jogador da fase
        self._jogador:Jogador = criar_jogador()

        #Uma lista de pisos: retângulos para colisão. Quando recebe str, troca entre colocar ou não sprites extras, mudando self._colocar_sprite
        self._pisos:list[Bloco | str] = criar_lista_pisos()
        self._apenas_pisos:list[Bloco] = [piso for piso in self._pisos if isinstance(piso, Bloco)]
        self._colocar_sprite:bool = True

        #'Lista' do pygame com todas as chaves atualmente pressionadas
        self._keys:pygame.key.ScancodeWrapper = pygame.key.get_pressed()

        #Sprite do jogador, do plano de fundo e das plataformas extras respectivamente
        self._jogador_sprite:pygame.Surface = carregar_imagem("sprites/personagens/player_v1.png", self._jogador.retangulo().size)
        self._fundo_sprite = carregar_imagem("mapas/mapa_ip.png", None, True)
        self._fundo_sprite = pygame.transform.scale_by(self._fundo_sprite, 2.5)
        self._piso_sprite = carregar_imagem("mapas/platform1.png")

        #Atributo para que o sprite do jogador mude de direção
        self._flip:bool = True

        #Menu bullshit
        self._portais:list[ObjetoDeJogo] = criar_lista_portais()
        self._interagir_solto:bool = True
        self._menu_aberto:bool = False


    def menu(self) -> None:

        pass


    def processar_eventos(self, eventos: list[pygame.event.Event]) -> None:

        #A todo frame a lista de teclas pressionadas é atualizada
        self._keys = pygame.key.get_pressed()

        #Lidar com os eventos
        for event in eventos:

            #Se algum botão de pulo foi solto, então permitir que o próximo pulo seja realizado
            if event.type == pygame.KEYUP and event.__dict__['key'] in [32, 119, 1073741906]:

                self._pulo_solto = True

            #Se o botão de interação foi solto, permitir que seja usado novamente (evitar ficar abrindo e fechando o menu)
            if event.type == pygame.KEYUP and event.__dict__['key'] == 101:

                print(self._jogador.get_pos())
                self._interagir_solto = True

        #Lidar com o movimento horizontal
        if teclado_direita(self._keys):
            self._movimento_horizontal = 1
        elif teclado_esquerda(self._keys):
            self._movimento_horizontal = -1
        else:
            self._movimento_horizontal = 0

        #Lógica para permitir o pulo. Pular se houver pulos restantes, o botão já foi liberado antes, e 'cima' foi apertado
        if teclado_cima(self._keys) and self._qnt_pulo > 0 and self._pulo_solto:
            #Acionar a flag movimento vertical para -1, reduzir quantos pulos o jogador tem em 1, e não permitir outro pulo sem o jogador liberar a tecla primeiro
            self._movimento_vertical = -1
            self._qnt_pulo -= 1
            self._pulo_solto = False

        #Para cada portal (computador): se o jogador estiver colidindo com ele, pode abrir o menu 
        for portal in self._portais:

            if portal.checar_colisao(self._jogador.retangulo()):

                if self._keys[pygame.K_e] and self._interagir_solto:

                    self._interagir_solto = False

                    self._menu_aberto = not self._menu_aberto


    def atualizar(self, dt: float) -> None:

        #Se o menu não estiver aberto, realizar os movimentos e as colisões
        if not self._menu_aberto:

            #Se o movimento vertical for -1, um pulo foi acionado
            if self._movimento_vertical == -1:
                self._jogador._velocidade_vertical = -1 * self._jogador._velocidade_pulo

            #Se um jogador estiver em cima de um chão, e sua velocidade for nula ou positiva (pra baixo), restaurar os pulos
            if checar_chao(self._jogador, self._apenas_pisos) and self._jogador._velocidade_vertical >= 0:
                self._qnt_pulo = self._qnt_pulo_max
            else: #Senão, somar força da gravidade à velocidade vertical
                self._jogador._velocidade_vertical += self._gravidade * dt

            #Lidar com a velocidade horizontal. A própria flag determina o sentido do movimento
            self._jogador._velocidade_horizontal = self._movimento_horizontal * self._jogador._velocidade_andar

            #Realizar o movimento horizontal e checar por colisões
            self._jogador.mover_horizontal()
            checar_empurrar_horizontal(self._jogador, self._apenas_pisos)

            #Realizar o movimento vertical e checar por colisões
            self._jogador.mover_vertical()
            checar_empurrar_vertical(self._jogador, self._apenas_pisos, True)

            #Zerar input de movimentação para que o jogador pare quando os botões sejam soltos
            self._movimento_vertical = 0
            self._movimento_horizontal = 0


    def desenhar(self, tela: pygame.Surface) -> None:

        #Se o menu não estiver aberto, permitir que o sprite vire de lado de acordo com as teclas pressionadas
        if not self._menu_aberto:

            if teclado_direita(self._keys) and self._flip:
                self._jogador_sprite = pygame.transform.flip(self._jogador_sprite, True, False)
                self._flip = False

            if teclado_esquerda(self._keys) and not self._flip:
                self._jogador_sprite = pygame.transform.flip(self._jogador_sprite, True, False)
                self._flip = True

        #Lista com todos os elementos que devem ir na tela
        elementos:list[tuple[pygame.Surface, pygame.rect.Rect]] = list() 

        #Deslocamento para ajustar a câmera. Leva em consideração as posições inicial e atual do jogador
        deslocamento:pygame.math.Vector2 = pygame.math.Vector2((self._jogador.get_pos()[0] - 200, self._jogador.get_pos()[1] - 504))

        #Colocar o plano de fundo na lista
        elementos.append((self._fundo_sprite, self._fundo_sprite.get_rect(topleft = (0,0))))

        #Para os pisos além dos nativos ao plano de fundo, colocar na lista a imagem de uma plataforma
        for piso in self._pisos:

            if isinstance(piso, str):

                self._colocar_sprite = not self._colocar_sprite

                continue

            if self._colocar_sprite:

                elementos.append((scale_bloco(self._piso_sprite, piso), piso.retangulo()))

        #Por o jogador na lista
        elementos.append((self._jogador_sprite, self._jogador.retangulo()))

        pygame.draw.rect(tela, "#DFDFDF", pygame.rect.Rect((0,0), (10000, 10000)))

        #Para cada elemento da lista, colocá-lo na tela, com o deslocamento
        for elemento in elementos:

            tela.blit(elemento[0], elemento[1].topleft - deslocamento)