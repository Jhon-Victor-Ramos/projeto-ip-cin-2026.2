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

        #Sprite do jogador, do plano de fundo e mais
        self._jogador_sprite:pygame.Surface = carregar_imagem("sprites/personagens/player_v1.png", self._jogador.retangulo().size)
        self._fundo_sprite = carregar_imagem("mapas/mapa_ip.png", None, True)
        self._fundo_sprite = pygame.transform.scale_by(self._fundo_sprite, 2.5)
        self._piso_sprite = carregar_imagem("mapas/platform1.png")
        self._navin = carregar_imagem('sprites/personagens/Navin.png')
        self._marcio = carregar_imagem('sprites/personagens/marcio.png')
        self._marcio = pygame.transform.scale_by(self._marcio, 0.8)

        #Atributo para que o sprite do jogador mude de direção
        self._flip:bool = True

        #Atributos ligados aos portais e ao menu
        self._portais:list[Portal] = criar_lista_portais()
        self._interagir_solto:bool = True
        self._menu_aberto:bool = False
        self._portal_aberto_nome:str | None = None
        self._caixa_1_hover:bool = False
        self._caixa_2_hover:bool = False
        self._proximo_portal:list[ObjetoDeJogo] = [ObjetoDeJogo((180, 5500), 435, 370, 'midbottom'), ObjetoDeJogo((5468, 5500), 435, 370, 'midbottom'), ObjetoDeJogo((6715, 510), 435, 370, 'midbottom')]

        #Atributo para caso o jogador escolha o walljump
        self._pulo_parede:bool = False

        self._counter:int = 0

        self._vitoria:bool = False

        self._derrota:bool = False

        self._camera_retorno:bool = False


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

                self._interagir_solto = True

            #Se o menu estiver aberto, checar pelo mouse para selecionar upgrades
            if self._menu_aberto:

                #Hitboxes das opções
                caixa_1 = pygame.rect.Rect((132, 138), (360, 340))
                caixa_2 = pygame.rect.Rect((532, 138), (360, 340))

                if caixa_1.collidepoint(pygame.mouse.get_pos()):
                    self._caixa_1_hover = True
                else:
                    self._caixa_1_hover = False


                if caixa_2.collidepoint(pygame.mouse.get_pos()):
                    self._caixa_2_hover = True
                else:
                    self._caixa_2_hover = False

                #Se houver um click do mouse
                if event.type == pygame.MOUSEBUTTONDOWN:

                    if caixa_1.collidepoint(pygame.mouse.get_pos()):
                        if self._portal_aberto_nome == '0' and self._portais[0]._utilizado == False:
                            self._jogador._velocidade_andar *= 1.5
                            self._portais[0]._utilizado = True

                        if self._portal_aberto_nome == '1' and self._portais[1]._utilizado == False:
                            self._qnt_pulo_max = 2
                            self._portais[1]._utilizado = True

                        if self._portal_aberto_nome == '2' and self._portais[2]._utilizado == False:

                            self._vitoria = True
                            self._portais[2]._utilizado = True
                            self._counter = 0
                            

                        self._menu_aberto = False

                    elif caixa_2.collidepoint(pygame.mouse.get_pos()):
                        if self._portal_aberto_nome == '0' and self._portais[0]._utilizado == False:
                            self._jogador._velocidade_pulo *= 1.25
                            self._portais[0]._utilizado = True    

                        if self._portal_aberto_nome == '1' and self._portais[1]._utilizado == False:
                            self._pulo_parede = True
                            self._portais[1]._utilizado = True

                        if self._portal_aberto_nome == '2' and self._portais[2]._utilizado == False:

                            self._derrota = True
                            self._portais[2]._utilizado = True
                            self._counter = 0

                        self._menu_aberto = False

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

            if portal.checar_colisao(self._jogador.retangulo()) and portal._utilizado == False:

                if self._keys[pygame.K_e] and self._interagir_solto:

                    self._interagir_solto = False

                    self._menu_aberto = not self._menu_aberto

                    if self._menu_aberto:
                        self._portal_aberto_nome = portal._nome
                    else:
                        self._portal_aberto_nome = None

        self._counter += 1

        if (self._vitoria or self._derrota) and self._counter > 180:

            if self._vitoria:

                self.proxima_cena = 'vitoria'

            else:

                self.proxima_cena = 'derrota'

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

            #Se o jogador tiver o walljump, checar se ele está encostado em uma parede para restaurar os pulos
            if self._pulo_parede:

                result:bool = False

                copia_esquerda:pygame.Rect = self._jogador.retangulo().copy() #É feita uma cópia do retângulo do objeto, e ele é movido duas unidades à esquerda

                copia_esquerda.centerx -= 2

                for piso in self._apenas_pisos[2:]: #Para cada piso, é checada a colisão entre o retângulo rebaixado e o piso. Se houver alguma colisão, o resultado é True

                    if piso.checar_colisao(copia_esquerda):

                        result = True

                copia_direita:pygame.Rect = self._jogador.retangulo().copy()

                copia_direita.centerx += 2

                for piso in self._apenas_pisos[2:]:

                    if piso.checar_colisao(copia_direita):

                        result = True

                    result

                if result and self._movimento_horizontal != 0:
                    #Se o jogador estiver encostado numa parede, limitar a velocidade vertical de queda e restaurar pulos
                        if self._jogador._velocidade_vertical > 5:
                            self._jogador._velocidade_vertical = 5

                        self._qnt_pulo = self._qnt_pulo_max

            #Lidar com a velocidade horizontal. A própria flag determina o sentido do movimento
            self._jogador._velocidade_horizontal = self._movimento_horizontal * self._jogador._velocidade_andar

            #Se um estado final não foi atingido, andar
            if not (self._derrota or self._vitoria):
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

        #Se o menu não estiver aberto ou o final não foi alcançado, permitir que o sprite vire de lado de acordo com as teclas pressionadas
        if not (self._menu_aberto or self._vitoria or self._derrota):

            if teclado_direita(self._keys) and self._flip:
                self._jogador_sprite = pygame.transform.flip(self._jogador_sprite, True, False)
                self._flip = False

            if teclado_esquerda(self._keys) and not self._flip:
                self._jogador_sprite = pygame.transform.flip(self._jogador_sprite, True, False)
                self._flip = True

        if Bloco((5960, 0), 2, 100000, 'midtop' ).checar_colisao(self._jogador.retangulo()):

            self._camera_retorno = True

        #Lista com todos os elementos que devem ir na tela
        elementos:list[tuple[pygame.Surface, pygame.rect.Rect]] = list()

        desloc_x = 200
        desloc_y = 510

        if self._portais[1]._utilizado:

            desloc_x = 440

        if self._camera_retorno:

            desloc_x = 200

        #Deslocamento para ajustar a câmera. Leva em consideração as posições inicial e atual do jogador
        deslocamento:pygame.math.Vector2 = pygame.math.Vector2((self._jogador.get_pos()[0] - desloc_x, self._jogador.get_pos()[1] - desloc_y))

        #Colocar o plano de fundo na lista
        elementos.append((self._fundo_sprite, self._fundo_sprite.get_rect(topleft = (0,0))))

        if self._derrota:

            self._jogador_sprite = pygame.transform.scale_by(self._jogador_sprite, 0.97)
            self._marcio = pygame.transform.scale_by(self._marcio, 0.97)

        if self._vitoria:

            self._navin = pygame.transform.scale_by(self._navin, 0.97)

        elementos.append((self._navin, self._navin.get_rect(midbottom = (7000, 300))))

        elementos.append((self._marcio, self._marcio.get_rect(midbottom = (7240, 220))))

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

        if not self._menu_aberto:

            for area in self._proximo_portal:

                if not self._portais[self._proximo_portal.index(area)]._utilizado:

                    if area.checar_colisao(self._jogador.retangulo()):

                        fonte = carregar_fonte(40)

                        elementos.append((fonte.render("Aperte \"E\" na frente do laptop para abrir um menu!", True, "#6C37FF"), area.retangulo()))

        #Para cada elemento da lista, colocá-lo na tela, com o deslocamento
        for elemento in elementos:

            tela.blit(elemento[0], elemento[1].topleft - deslocamento)

        if self._menu_aberto:

            self._counter -= 1

        timer_fonte = carregar_fonte(30)

        if not (self._vitoria or self._derrota):
            timer = timer_fonte.render(f"{(240 * 60 - self._counter)/60:.2f}", True, "#FF0000")
            mensagem = timer_fonte.render(' segundos até Navin te derrotar!', True, '#FF0000')

            if self._counter > 240 * 60 and not self._vitoria:
                self._counter = 0
                self._derrota = True

            tela.blit(timer, timer.get_rect(topleft = (5, 5)))
            tela.blit(mensagem, mensagem.get_rect(topleft = (68, 5)))

        #Se o menu estiver aberto, desenhar a UI dele
        if self._menu_aberto:

            pygame.draw.rect(tela, COR_DESTAQUE, pygame.rect.Rect((112, 58), (800, 460)))

            #For loop e if para achar o portal aberto
            for portal in self._portais:
                if portal._nome == self._portal_aberto_nome:

                    #Fechar o menu após a escolha ser feita
                    if portal._utilizado == False:

                        #Carregar as fontes, renderizar o texto, e criar caixas individuais para cada upgrade
                        fonte = carregar_fonte(40)
                        fonte_grande = carregar_fonte(60)
                        explicacao:pygame.Surface = fonte_grande.render('Selecione um dos upgrades!', True, COR_TEXTO)
                        opcao_1:pygame.Surface = fonte.render(portal._opcoes[0], True, COR_TEXTO)
                        opcao_2:pygame.Surface = fonte.render(portal._opcoes[1], True, COR_TEXTO)
                        caixa_1 = pygame.rect.Rect((132, 138), (360, 340))
                        caixa_2 = pygame.rect.Rect((532, 138), (360, 340))

                        caixa_1_selecionada = pygame.rect.Rect((127, 133), (370, 350))
                        caixa_2_selecionada = pygame.rect.Rect((527, 133), (370, 350))

                        if self._caixa_1_hover:
                            pygame.draw.rect(tela, "#48E8DB", caixa_1_selecionada)

                        if self._caixa_2_hover:
                            pygame.draw.rect(tela, "#48E8DB", caixa_2_selecionada)


                        pygame.draw.rect(tela, "#48E88B", caixa_1)
                        pygame.draw.rect(tela, "#48E88B", caixa_2)

                        icone_1 = portal.icone_1(None)
                        icone_2 = portal.icone_2(None)

                        icone_1 = pygame.transform.scale_by(icone_1, 5)
                        icone_2 = pygame.transform.scale_by(icone_2, 5)

                        tela.blit(icone_1, icone_1.get_rect(center = caixa_1.center))
                        tela.blit(icone_2, icone_2.get_rect(center = caixa_2.center))
                        tela.blit(explicacao, explicacao.get_rect(center = (512, 100)))
                        tela.blit(opcao_1, opcao_1.get_rect(center = (caixa_1.centerx, 450)))
                        tela.blit(opcao_2, opcao_2.get_rect(center = (caixa_2.centerx, 450)))