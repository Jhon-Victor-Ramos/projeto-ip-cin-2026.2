'''
(06/12/2026)
No momento que escrevo (juan) Esse código é totalmente baseado no cena_base.py 
como samuel vai provavelmente trabalhar aqui e tanto eu quanto ele não temos tanto
conhecimento com pygame e classes, deixei esse código extremamente comentado de 
propósito para facilitar o desenvolvimento futuro, no futuro os comentarios podem 
ser reduzidos ou retirados. Além disso o código também é pensado em um MVP e pode 
sofrer muitas alterações principalmente de design, já que nesse momento os sprites 
dos operadores não estão no repositório.
Peço perdão se os comentários deixarem tudo muito poluido
'''

'''
(10/12/2026)
Samuel: agora a fase é uma sala grande que dá pra andar e a camera segue o macaco.
Coloquei o self.modo pra separar o andar (EXPLORANDO) da tela de equações do Juan (EQUACOES),
as hitboxes de parede, movel e livro e o Nivan preso na gaiola.
A parte das equações continua sendo a do Juan.
'''

import pygame

#CenaBase e EstadoDoJogo que é o que define o modelo a ser seguido

from src.cenas.cena_base import CenaBase, EstadoDoJogo
from src.config import COR_DESTAQUE, COR_FUNDO, COR_SECUNDARIA, COR_TEXTO

#bloco pras paredes e moveis, objeto de jogo pras hitboxes dos livros
from src.entidades.bloco import Bloco
from src.entidades.objeto_jogo import ObjetoDeJogo

#importa mecânicas de movimentação
#colisao: empurra o jogador pra fora dos blocos
from src.sistemas.colisao import checar_empurrar_horizontal, checar_empurrar_vertical
#controles: ve se setas/wasd estao apertadas, igual na fase de sd
from src.sistemas.controles import teclado_baixo, teclado_cima, teclado_direita, teclado_esquerda

#funcoes da logica das 5 equacoes
from src.sistemas.equacoes_md import (
    OPERADORES_INICIAIS,
    criar_equacoes_md,
    devolver_operador,
    tentar_encaixar_operador,
    todas_resolvidas,
)

#carrega fonte com cache em memoria pra não ter que ficar relendo o disco todo frame
#importa carregar_imagem
from src.sistemas.recursos import carregar_fonte, carregar_imagem

#importa a classe jogador
from src.entidades.jogador import Jogador


#modos da sala (constante pra nao errar o texto)
MODO_EXPLORANDO = 'EXPLORANDO'
MODO_EQUACOES = 'EQUACOES'

#hitboxes na posição do mapa inteiro (2528x4000): (x, y, largura, altura)
#medi em cima da imagem da fase, o piso vai de x=24 a 2503 e de y=1088 a 3263
PAREDES_MD = [
    (0, 0, 2528, 1088), #parede de cima
    (0, 1088, 24, 2176), #parede da esquerda
    (2504, 1088, 24, 2176), #parede da direita
    (0, 3264, 1032, 736), #vazio do lado esquerdo do corredor
    (1504, 3264, 1024, 736), #vazio do lado direito do corredor
    (1032, 4000, 472, 64), #fecha o fim do corredor
]

#moveis tambem sao blocos solidos
MOVEIS_MD = [
    (80, 1088, 809, 104), #comoda grande
    (1664, 1088, 320, 160), #guarda-roupa
    (2008, 1088, 488, 128), #balcao com o vaso
    (1160, 1240, 136, 80), #costas da cadeira (o assento fica livre)
    (1041, 1432, 366, 150), #mesa
    (1064, 2624, 424, 296), #caixa
    (72, 2992, 728, 272), #armario de baixo, esquerda
    (1568, 3000, 264, 264), #armario pequeno
    (1864, 3000, 632, 264), #armario grande
]

#a camera nao pode mostrar o vazio que fica embaixo da sala (a partir do y=3288)
FIM_SALA_MD = 3288
#passou dessa linha o jogador ja ta no corredor
ENTRADA_CORREDOR_MD = 3264

#segundos mostrando o nivan solto antes de ir pra proxima fase
TEMPO_FINAL_MD = 2.5

#hitbox dos livros, o jogador interage com E (nome: (x, y, largura, altura))
LIVROS_MD = {
    "azul": (584, 1832, 88, 128),
    "roxo": (1680, 1840, 88, 128),
    "verde": (528, 2336, 88, 128),
    "rosa": (1880, 2360, 88, 128),
    "vermelho": (1184, 1448, 88, 112),
}

EQUACAO_POR_LIVRO: dict[str, int] = {
    'azul': 0,
    'roxo': 1,
    'verde': 2,
    'rosa': 3,
    'vermelho': 4,
}

LARGURA_SLOT = 64
ALTURA_SLOT = 42
LARGURA_BTN_OP = 72
ALTURA_BTN_OP = 42


def _criar_rect_slot_ativo() -> pygame.Rect:
    return pygame.Rect(480, 240, LARGURA_SLOT, ALTURA_SLOT)


def _criar_rects_operadores(operadores: list[str]) -> list[pygame.Rect]:
    retangulos: list[pygame.Rect] = []
    x_inicial = 140
    y_barra = 445
    espaco_x = 88

    for i in range(len(operadores)):
        x_btn = x_inicial + i * espaco_x
        retangulos.append(pygame.Rect(x_btn, y_barra, LARGURA_BTN_OP, ALTURA_BTN_OP))

    return retangulos


#CenaMD herda de CenaBase para o main.py conseguir gerenciar o ciclo da fase
#processar_eventos, atualizar, desenhar e trocar de cena pelo self.proxima_cena
class CenaMD(CenaBase):
    def __init__(self, estado: EstadoDoJogo) -> None:
        #inicia atributos base da cena predefinidos
        super().__init__(estado)

        #define que está no modo explorando no inicio da fase
        self.modo = MODO_EXPLORANDO #talvez colocar uma conversa inicial com Nivan

        #hitboxes: blocos solidos (paredes, moveis, livros) e os livros pra interagir
        self.blocos = self._criar_blocos()
        self.livros = self._criar_livros()

        self.livro_ativo: str | None = None

        #nivan preso no meio do tapete, 108x151 pra ficar maior que o macaco
        self.nivan = ObjetoDeJogo((1248, 2176), 108, 151, "center", "sprites/personagens/nivan_preso.png")

        #a caixa nao vem mais pintada no mapa, agora é um sprite separado (mesmo tamanho da hitbox)
        self.caixa = ObjetoDeJogo((1064, 2624), 424, 296, "topleft", "objetos/outros/caixa.png")

        #a gaiola é solida, entra na lista de blocos
        self.bloco_nivan = Bloco((1248, 2176), 108, 151, "center")
        self.blocos.append(self.bloco_nivan)

        #vira True quando liberta o nivan, ai a fase acaba
        self.nivan_livre = False
        #contagem pra fase acabar depois que ele é libertado
        self.tempo_para_fim = TEMPO_FINAL_MD

        #F1 mostra/esconde as hitboxes pra conferir
        self.mostrar_hitboxes = False

        #canto de cima à esquerda da janela no mapa (ajusta logo abaixo)
        self.camerax = 0.0
        self.cameray = 0.0

        #adicionando jogador ao mapa
        vel_caminhar = self.estado.atributos_jogador["velocidade_andar"]
        vel_pulo = self.estado.atributos_jogador["velocidade_pulo"]
        #nasce no meio do corredor da entrada
        self.jogador = Jogador((1267, 3800), 29, 46, "center", vel_caminhar, vel_pulo)
        self.jogador.definir_sprite("sprites/personagens/player_v1.png", (58, 92), recortar_borda=True)

        #cria a imagem da sala para colar na tela mais tarde dando espaço para o hud
        self.janelinha = pygame.Surface((1024, 528))

        #carrega o mapa da fase de md
        self.mapa = carregar_imagem("mapas/fase MD.png")

        #ja posiciona a camera no começo
        self._atualizar_camera()

        #cria uma lista nova com as 5 equacoes no estado inicial que é não resolvidas
        self.equacoes = criar_equacoes_md()

        #usa list pra fazer uma copia dos operadores para não usar o global
        self.operadores_disponiveis = list(OPERADORES_INICIAIS)

        #indices que controlam qual operador e qual equacao estao selecionados agora
        self.idx_op = 0
        self.idx_eq = 0

        #mensagem exibida pra orientar o jogador
        self.feedback = [
            'Clique/arraste operador para o slot ou ENTER: encaixar',
            'Botao direito/BACKSPACE: devolver | E: voltar para a sala',
        ]

        #carrega a fonte uma vez no __init__ pra nao chamar no desenhar()
        self.fonte = carregar_fonte(24)
        self.fonte_slot = carregar_fonte(20)

        self.rect_slot = _criar_rect_slot_ativo()
        self.rects_ops = _criar_rects_operadores(self.operadores_disponiveis)

        self.arrastando_op: str | None = None
        self.arrasto_ativo = False
        self.pos_inicial_mouse = (0, 0)
        self.pos_mouse = (0, 0)

    def _atualizar_rects_ops(self) -> None:
        self.rects_ops = _criar_rects_operadores(self.operadores_disponiveis)

    def _limpar_arrasto(self) -> None:
        self.arrastando_op = None
        self.arrasto_ativo = False

    def _abrir_livro(self, nome_livro: str) -> None:
        self.livro_ativo = nome_livro
        self.idx_eq = EQUACAO_POR_LIVRO.get(nome_livro, 0)
        self._limpar_arrasto()
        self._atualizar_rects_ops()
        eq = self.equacoes[self.idx_eq]
        if eq['resolvida']:
            self.feedback = [
                f'Livro {nome_livro} (Eq {eq["id"]}) ja resolvido!',
                'Aperte E para voltar para a sala.',
            ]
        else:
            self.feedback = [
                f'Livro {nome_livro} — Resolva a Eq {eq["id"]}.',
                'Arraste para o slot ou ENTER: encaixar | Dir./BACKSPACE: devolver | E: sair',
            ]
        self.modo = MODO_EQUACOES

    def _ajustar_indice_operador(self) -> None:
        #no futuro quando a lista mudar de tamnho evita pegar algum indice
        quantidade = len(self.operadores_disponiveis)
        if quantidade == 0:
            self.idx_op = 0
            return

        #se der indice negativo vai para o ultimo da lista
        if self.idx_op < 0:
            self.idx_op = quantidade - 1
        #feito para fazer um ciclo, quando chegar no ultimo item da lista, ele retorna para o primeiro mesmo com a tecla de avançar
        elif self.idx_op >= quantidade:
            self.idx_op = 0

    def _ajustar_indice_equacao(self) -> None:
        #mesma coisa de cima só que para as equações
        quantidade = len(self.equacoes)
        if quantidade == 0:
            self.idx_eq = 0
            return

        if self.idx_eq < 0:
            self.idx_eq = quantidade - 1
        elif self.idx_eq >= quantidade:
            self.idx_eq = 0

    def _aplicar_encaixe(self, eq: dict, op: str) -> None:
        ok, msg = tentar_encaixar_operador(eq, op, self.operadores_disponiveis)
        self._atualizar_rects_ops()
        self._ajustar_indice_operador()

        if todas_resolvidas(self.equacoes):
            self.feedback = [
                msg,
                'Todas as 5 equacoes resolvidas! Aperte E para voltar e libertar Nivan.',
            ]
        elif ok:
            self.feedback = [
                msg,
                'Equacao concluida! Aperte E para procurar outro livro ou libertar Nivan.',
            ]
        else:
            self.feedback = [msg]

    def _criar_blocos(self) -> list[Bloco]:
        #cada tupla de PAREDES_MD e MOVEIS_MD vira um bloco
        blocos = []
        for x, y, largura, altura in PAREDES_MD + MOVEIS_MD:
            blocos.append(Bloco((x, y), largura, altura, "topleft"))

        #agora transforma também todo livro em um bloco sólido
        for nome, (x, y, largura, altura) in LIVROS_MD.items():
            blocos.append(Bloco((x, y), largura, altura, "topleft"))
        return blocos

    def _criar_livros(self) -> dict[str, ObjetoDeJogo]:
        #dicionario nome -> hitbox, assim da pra saber qual livro é
        livros = {}
        for nome, (x, y, largura, altura) in LIVROS_MD.items():
            livros[nome] = ObjetoDeJogo((x, y), largura, altura, "topleft")
        return livros

    def _livro_perto(self) -> str | None:
        #devolve o nome do livro que ta perto do jogador (ou None)
        #inflate aumenta o retangulo do jogador em 40px pra cada lado, assim nao precisa encostar
        area = self.jogador.retangulo().inflate(80, 80)
        for nome, livro in self.livros.items():
            if livro.checar_colisao(area):
                return nome
        return None

    def _nivan_perto(self) -> bool:
        #mesma ideia do livro, mas com a gaiola
        area = self.jogador.retangulo().inflate(80, 80)
        return self.nivan.checar_colisao(area)

    def _libertar_nivan(self) -> None:
        #so chama quando as 5 equações tao resolvidas
        self.nivan_livre = True

        #troca a gaiola pelo nivan solto
        self.nivan.definir_sprite("sprites/personagens/Nivan.png", (58, 100))

        #sem a gaiola o bloco grande sai e entra um do tamanho dele
        self.blocos.remove(self.bloco_nivan)
        self.bloco_nivan = Bloco(self.nivan.get_pos(), 58, 100, "center")
        self.blocos.append(self.bloco_nivan)

    def _dica(self) -> str | None:
        #texto que aparece no canto da tela (ou None)
        if self.nivan_livre:
            return "Nivan foi libertado!"

        livro = self._livro_perto()
        if livro is not None:
            idx = EQUACAO_POR_LIVRO.get(livro, 0)
            status = 'resolvido' if self.equacoes[idx]['resolvida'] else 'pendente'
            return f'Aperte E para abrir o livro {livro} ({status})'

        if self._nivan_perto():
            if todas_resolvidas(self.equacoes): #a gaiola so abre com as 5 certas
                return "Aperte E para libertar Nivan"
            return "A gaiola está trancada: resolva todas as equações"

        return None

    def _atualizar_camera(self) -> None:
        #a camera tenta deixar o jogador no meio da janela
        largura = self.janelinha.get_width()
        altura = self.janelinha.get_height()
        centro = self.jogador.retangulo().center

        alvo_x = centro[0] - largura / 2
        alvo_y = centro[1] - altura / 2

        #a janela nao pode passar das bordas do mapa
        limite_x = self.mapa.get_width() - largura
        limite_y = self.mapa.get_height() - altura

        #na sala a janela nao pode mostrar o vazio de baixo
        #no corredor pode (ele é mais estreito que a janela), mas o limite solta aos poucos pra camera nao dar um pulo
        limite_sala = FIM_SALA_MD - altura
        if centro[1] < ENTRADA_CORREDOR_MD:
            limite_y = limite_sala
        else:
            limite_y = min(limite_y, limite_sala + (centro[1] - ENTRADA_CORREDOR_MD) * 2)

        self.camerax = max(0, min(alvo_x, limite_x))
        self.cameray = max(0, min(alvo_y, limite_y))

    def processar_eventos(self, eventos: list[pygame.event.Event]) -> None:
        #faz os eventos no frame pelo main.py

        if self.modo == MODO_EXPLORANDO:
            for evento in eventos:
                #aqui é só o que aperta uma vez, andar fica no atualizar
                if evento.type != pygame.KEYDOWN:
                    continue

                if evento.key == pygame.K_F1: #liga/desliga as hitboxes
                    self.mostrar_hitboxes = not self.mostrar_hitboxes

                elif evento.key == pygame.K_e and not self.nivan_livre: #interage com o que estiver perto
                    livro = self._livro_perto()
                    if livro is not None:
                        self._abrir_livro(livro)
                    elif self._nivan_perto() and todas_resolvidas(self.equacoes):
                        self._libertar_nivan() #equações prontas e perto da gaiola

        elif self.modo == MODO_EQUACOES: #elif pro mesmo E que abriu nao fechar logo em seguida
            eq_ativa = self.equacoes[self.idx_eq]

            for evento in eventos:
                if evento.type == pygame.MOUSEBUTTONDOWN:
                    self.pos_mouse = evento.pos

                    if evento.button == 1:
                        for i, rect in enumerate(self.rects_ops):
                            if rect.collidepoint(evento.pos):
                                self.idx_op = i
                                self.arrastando_op = self.operadores_disponiveis[i]
                                self.pos_inicial_mouse = evento.pos
                                self.arrasto_ativo = False

                    elif evento.button == 3:
                        if self.rect_slot.collidepoint(evento.pos):
                            if devolver_operador(eq_ativa, self.operadores_disponiveis):
                                self.feedback = [f'Operador devolvido da Eq {eq_ativa["id"]}.']
                                self._atualizar_rects_ops()
                                self._ajustar_indice_operador()

                elif evento.type == pygame.MOUSEMOTION:
                    self.pos_mouse = evento.pos
                    if self.arrastando_op is not None and not self.arrasto_ativo:
                        dx = abs(evento.pos[0] - self.pos_inicial_mouse[0])
                        dy = abs(evento.pos[1] - self.pos_inicial_mouse[1])
                        if dx >= 6 or dy >= 6:
                            self.arrasto_ativo = True

                elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
                    if self.arrastando_op is not None:
                        op = self.arrastando_op
                        foi_arrasto = self.arrasto_ativo
                        self._limpar_arrasto()

                        if foi_arrasto and self.rect_slot.collidepoint(evento.pos):
                            self._aplicar_encaixe(eq_ativa, op)

                #se o jogador fizer algo que não for pressionar uma tecla ele só ignora e continua
                elif evento.type != pygame.KEYDOWN:
                    continue

                #E fecha as equações (esc nao serve, o main fecha o jogo)
                if evento.key == pygame.K_e:
                    self._limpar_arrasto()
                    self.livro_ativo = None
                    self.modo = MODO_EXPLORANDO
                    continue

                #a navegação nos operadores
                if len(self.operadores_disponiveis) > 0: #se os operadores disponiveis forem maior que 0
                    if evento.key == pygame.K_LEFT: #se teclar a tecla esquerda
                        self.idx_op = self.idx_op - 1
                        self._ajustar_indice_operador() #ele ja ajusta o operador
                    elif evento.key == pygame.K_RIGHT: #se teclar a tecla direita
                        self.idx_op = self.idx_op + 1
                        self._ajustar_indice_operador()

                #processa o enter, se tudo ja foi resolvido avanca a fase. se não tenta encaixar o operador
                if evento.key == pygame.K_RETURN: #se teclar o ententer
                    if len(self.operadores_disponiveis) > 0: #se tiver operadores disponiveis
                        op = self.operadores_disponiveis[self.idx_op] #pega o operador selecionado
                        self._aplicar_encaixe(eq_ativa, op)

                #devolve o operador da equacao selecionada para o inventário
                elif evento.key == pygame.K_BACKSPACE:
                    devolveu = devolver_operador(eq_ativa, self.operadores_disponiveis)
                    if devolveu:
                        self.feedback = [f'Operador devolvido da Eq {eq_ativa["id"]}.']
                        self._atualizar_rects_ops()
                        self._ajustar_indice_operador()

    def atualizar(self, dt: float) -> None:
        #depois de libertar o nivan espera um pouco e conclui a fase
        if self.nivan_livre:
            self.tempo_para_fim = self.tempo_para_fim - dt
            if self.tempo_para_fim <= 0:
                self._concluir_fase()

        #andar fica aqui, com as teclas que estao apertadas
        if self.modo == MODO_EXPLORANDO:
            #quais teclas estao apertadas agora
            teclas = pygame.key.get_pressed()
            #começa parado
            vel_x = 0.0
            vel_y = 0.0

            #esquerda e cima sao negativos
            if teclado_esquerda(teclas):
                vel_x = -self.jogador._velocidade_andar - 2
            elif teclado_direita(teclas):
                vel_x = self.jogador._velocidade_andar + 2

            if teclado_cima(teclas):
                vel_y = -self.jogador._velocidade_andar - 2
            elif teclado_baixo(teclas):
                vel_y = self.jogador._velocidade_andar + 2

            #na diagonal ficava mais rapido, entao diminui (0.7071)
            if vel_x != 0 and vel_y != 0:
                vel_x *= 0.7071
                vel_y *= 0.7071

            #o mover_horizontal/vertical usa essas velocidades
            self.jogador._velocidade_horizontal = vel_x
            self.jogador._velocidade_vertical = vel_y

            #paredes, moveis e livros
            blocos = self.blocos

            #anda no x e confere a colisao, depois faz o mesmo no y (assim ele desliza na parede)
            self.jogador.mover_horizontal()
            checar_empurrar_horizontal(self.jogador, blocos)

            #sem gravidade, a sala é vista de cima
            self.jogador.mover_vertical()
            checar_empurrar_vertical(self.jogador, blocos, tem_gravidade=False)

            #camera por ultimo, depois que o jogador ja andou
            self._atualizar_camera()

    def desenhar(self, tela: pygame.Surface) -> None:
        #limpa o frame anterior
        tela.fill(COR_FUNDO)

        if self.modo == MODO_EXPLORANDO: #Caso o modo seja o EXPLORANDO, so mostra o player e o mapa
            #faz o desenho do mapa + jogador + livros para colar na tela
            self.janelinha.fill('Black')

            #a camera pode ficar decimal, pra desenhar tem que ser inteiro
            camerax = int(self.camerax)
            cameray = int(self.cameray)
            tela_pos = (0 - camerax, 0 - cameray)

            self.janelinha.blit(self.mapa, tela_pos)

            #caixa logo depois do mapa, antes dos personagens
            self.janelinha.blit(self.caixa.get_surface(), self.caixa.retangulo().move(-camerax, -cameray))

            player_pos = self.jogador.retangulo().move(-camerax, -cameray)
            nivan_pos = self.nivan.retangulo().move(-camerax, -cameray)

            #quem ta mais embaixo na tela é desenhado por ultimo (fica na frente)
            if self.jogador.retangulo().bottom < self.nivan.retangulo().bottom:
                self.janelinha.blit(self.jogador.get_surface(), player_pos) #jogador atrás da gaiola
                self.janelinha.blit(self.nivan.get_surface(), nivan_pos)
            else:
                self.janelinha.blit(self.nivan.get_surface(), nivan_pos) #jogador na frente da gaiola
                self.janelinha.blit(self.jogador.get_surface(), player_pos)

            if self.mostrar_hitboxes: #F1
                for bloco in self.blocos:
                    pygame.draw.rect(self.janelinha, (255, 60, 60), bloco.retangulo().move(-camerax, -cameray), 2)
                for livro in self.livros.values():
                    pygame.draw.rect(self.janelinha, (255, 220, 60), livro.retangulo().move(-camerax, -cameray), 2)
                pygame.draw.rect(self.janelinha, (60, 255, 120), player_pos, 2)

            texto_dica = self._dica() #aviso no canto da tela
            if texto_dica is not None:
                dica = self.fonte.render(texto_dica, True, (240, 240, 245))
                self.janelinha.blit(dica, (10, 10))

            tela.blit(self.janelinha, (0, 48))

        elif self.modo == MODO_EQUACOES: #Caso o mood seja o EQUACOES, so mostra a parte de equacoes que vai ser construida por Juan
            eq = self.equacoes[self.idx_eq]
            nome_livro = self.livro_ativo or 'livro'
            resolvidas_qtd = sum(1 for item in self.equacoes if item['resolvida'])

            linhas = [
                f'FASE 3 - MD | Livro {nome_livro} | Resolvidas: {resolvidas_qtd}/{len(self.equacoes)}',
            ]
            linhas.extend(self.feedback)

            #desenha cada linha uma abaixo da outra com a cordenada y
            y = 28
            for linha in linhas:
                surf = self.fonte.render(linha, True, COR_TEXTO)
                tela.blit(surf, (36, y))
                y = y + 30

            hover_slot = self.arrasto_ativo and self.rect_slot.collidepoint(self.pos_mouse)
            estado_eq = 'OK' if eq['resolvida'] else 'FALSA'
            texto_esq = f'Eq {eq["id"]}: {eq["antes"]}'
            texto_dir = f'{eq["depois"]}  [{estado_eq}]'

            surf_esq = self.fonte.render(texto_esq, True, COR_TEXTO)
            tela.blit(surf_esq, (320, self.rect_slot.centery - surf_esq.get_height() // 2))

            cor_slot = (65, 130, 85) if eq['resolvida'] else (45, 50, 68)
            cor_borda_slot = (90, 220, 130) if hover_slot else COR_DESTAQUE
            espessura_slot = 3 if hover_slot else 2

            pygame.draw.rect(tela, cor_slot, self.rect_slot, border_radius=6)
            pygame.draw.rect(tela, cor_borda_slot, self.rect_slot, espessura_slot, border_radius=6)

            slot = eq['atual'] if eq['atual'] is not None else '?'
            surf_simbolo = self.fonte_slot.render(slot, True, COR_TEXTO)
            tela.blit(surf_simbolo, surf_simbolo.get_rect(center=self.rect_slot.center))

            surf_dir = self.fonte.render(texto_dir, True, COR_TEXTO)
            tela.blit(
                surf_dir,
                (self.rect_slot.right + 14, self.rect_slot.centery - surf_dir.get_height() // 2),
            )

            for i, (op, rect_op) in enumerate(zip(self.operadores_disponiveis, self.rects_ops)):
                selecionado = i == self.idx_op
                cor_fundo_op = (62, 68, 92) if selecionado else (38, 42, 58)
                cor_borda_op = COR_DESTAQUE if selecionado else COR_TEXTO

                pygame.draw.rect(tela, cor_fundo_op, rect_op, border_radius=6)
                pygame.draw.rect(tela, cor_borda_op, rect_op, 2, border_radius=6)

                surf_op = self.fonte_slot.render(op, True, COR_TEXTO)
                tela.blit(surf_op, surf_op.get_rect(center=rect_op.center))

            if self.arrasto_ativo and self.arrastando_op is not None:
                rect_drag = pygame.Rect(0, 0, LARGURA_SLOT, ALTURA_SLOT)
                rect_drag.center = self.pos_mouse
                pygame.draw.rect(tela, (70, 78, 108), rect_drag, border_radius=6)
                pygame.draw.rect(tela, COR_DESTAQUE, rect_drag, 2, border_radius=6)
                surf_drag = self.fonte_slot.render(self.arrastando_op, True, COR_TEXTO)
                tela.blit(surf_drag, surf_drag.get_rect(center=rect_drag.center))

    def _concluir_fase(self) -> None:
        if "MD" not in self.estado.fases_concluidas: #se for chamado mais de uma vez ele nao duplica as entradas
            self.estado.fases_concluidas.append("MD")

        if "Nivan" not in self.estado.professores_resgatados: #mesma coisa que em cima
            self.estado.professores_resgatados.append("Nivan")

        #salva os operadores que sobraram para ser usado na fase 4 de IP
        self.estado.operadores_restantes = list(self.operadores_disponiveis)

        #avisa pra main.py que pode ir para a proxima cena
        self.proxima_cena = "ip"