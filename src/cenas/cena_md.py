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
Samuel: a sala virou um mapa grande que o jogador explora andando (a camera segue o macaco).
O que foi adicionado em cima do código do Juan:
- self.modo: "EXPLORANDO" (andar pela sala) e "EQUACOES" (a tela de equações do Juan)
- jogador, camera, paredes e moveis solidos (Bloco), livros interativos com E
- nivan preso na gaiola: com as 5 equações certas o E abre a gaiola e a fase termina
A parte das equações (equacoes_md.py e o menu de texto) continua do Juan, só fica escondida
atras do modo EQUACOES. Quem for mexer na interface das equações (mouse/slots) mexe so nela.
'''

import pygame

#CenaBase e EstadoDoJogo que é o que define o modelo a ser seguido

from src.cenas.cena_base import CenaBase, EstadoDoJogo

#importa o bloco (parede/movel solido) e o objeto de jogo (usado como hitbox dos livros)
from src.entidades.bloco import Bloco
from src.entidades.objeto_jogo import ObjetoDeJogo

#importa mecânicas de movimentação
#colisao: empurram o jogador para fora dos blocos (paredes e moveis) quando ele encosta
from src.sistemas.colisao import checar_empurrar_horizontal, checar_empurrar_vertical
#controles: dizem se uma direção está sendo apertada agora (setas ou WASD, o mesmo código da fase de sd)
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


#nomes dos modos da sala: usar a constante evita erro de digitação
MODO_EXPLORANDO = 'EXPLORANDO'
MODO_EQUACOES = 'EQUACOES'

#hitboxes em coordenadas do MAPA (2528x4000), cada uma no formato (x, y, largura, altura)
#medidas direto na imagem "fase MD.png": o piso vai de x=24 ate x=2503 e de y=1088 ate y=3263
#o corredor da entrada fica entre x=1032 e x=1503 e desce ate o fim do mapa
PAREDES_MD = [
    (0, 0, 2528, 1088),       #parede de cima (a parte cinza inteira)
    (0, 1088, 24, 2176),      #parede da esquerda
    (2504, 1088, 24, 2176),   #parede da direita
    (0, 3264, 1032, 736),     #vazio branco embaixo, ao lado esquerdo do corredor
    (1504, 3264, 1024, 736),  #vazio branco embaixo, ao lado direito do corredor
    (1032, 4000, 472, 64),    #fim do mapa: fecha a ponta do corredor
]

#moveis tambem sao blocos solidos, mesmo formato das paredes
MOVEIS_MD = [
    (80, 1088, 809, 104),     #comoda comprida do canto esquerdo
    (1664, 1088, 320, 160),   #guarda-roupa
    (2008, 1088, 488, 128),   #balcao com o vaso
    (1160, 1240, 136, 80),    #costas da cadeira (o assento fica livre para o macaco subir nele)
    (1041, 1432, 366, 150),   #mesa (so o tampo, as pernas ficam livres)
    (1064, 2624, 424, 296),   #caixa aberta perto da entrada (mesmo retangulo do sprite da caixa, desenhado no desenhar)
    (72, 2992, 728, 272),     #armario de baixo, esquerda
    (1568, 3000, 264, 264),   #armario pequeno de baixo, direita
    (1864, 3000, 632, 264),   #armario grande de baixo, direita
]

#limites da camera (coordenadas do MAPA)
#a sala acaba na parede de baixo: a partir de y=3288 o mapa é só vazio transparente, que não queremos mostrar
FIM_SALA_MD = 3288
#quando o centro do jogador passa dessa linha ele já está no corredor da entrada
ENTRADA_CORREDOR_MD = 3264

#quanto tempo (em segundos) a fase espera, mostrando nivan solto, antes de ir para a proxima
TEMPO_FINAL_MD = 2.5

#os livros NAO sao solidos, so servem para o jogador interagir com E (nome: (x, y, largura, altura))
LIVROS_MD = {
    "azul": (584, 1832, 88, 128),
    "roxo": (1680, 1840, 88, 128),
    "verde": (528, 2336, 88, 128),
    "rosa": (1880, 2360, 88, 128),
    "vermelho": (1184, 1448, 88, 112),  #livro em cima da mesa (a mesa é sólida, então a interação é de longe)
}

#CenaMD herda de CenaBase para o main.py conseguir gerenciar o ciclo da fase
#processar_eventos, atualizar, desenhar e trocar de cena pelo self.proxima_cena
class CenaMD(CenaBase):
    def __init__(self, estado: EstadoDoJogo) -> None:
        #inicia atributos base da cena predefinidos
        super().__init__(estado)

        #define que está no modo explorando no inicio da fase
        self.modo = MODO_EXPLORANDO

        #cria as hitboxes: paredes + moveis (solidos) e livros (so interativos)
        self.blocos = self._criar_blocos()
        self.livros = self._criar_livros()

        #nivan preso na gaiola, bem no centro do tapete (centro do tapete = x 1248, y 2176)
        #108x151 mantém a proporção do sprite original (196x273) e fica maior que o macaco (58x92)
        self.nivan = ObjetoDeJogo((1248, 2176), 108, 151, "center", "sprites/personagens/nivan_preso.png")

        #a caixa aberta não está mais pintada no mapa novo (main), ela agora é um sprite separado
        #371x259 esticado em 1.14x vira 424x296, o mesmo tamanho da hitbox dela em MOVEIS_MD
        self.caixa = ObjetoDeJogo((1064, 2624), 424, 296, "topleft", "objetos/outros/caixa.png")

        #a gaiola é sólida: o jogador não atravessa. Vai para a mesma lista dos outros blocos
        self.bloco_nivan = Bloco((1248, 2176), 108, 151, "center")
        self.blocos.append(self.bloco_nivan)

        #so vira True quando o jogador liberta nivan, e é isso que encerra a fase
        self.nivan_livre = False
        #contagem regressiva que só começa a andar depois que nivan é libertado
        self.tempo_para_fim = TEMPO_FINAL_MD

        #F1 liga/desliga o desenho das hitboxes para conferir se estao no lugar certo
        self.mostrar_hitboxes = False

        #camerax e cameray são o canto de cima à esquerda da janela, em coordenadas do mapa
        #começam em 0 e são ajustadas logo abaixo, depois que o jogador existir
        self.camerax = 0.0
        self.cameray = 0.0

        #adicionando jogador ao mapa (a velocidade vem do EstadoDoJogo, igual na fase de sd)
        vel_caminhar = self.estado.atributos_jogador["velocidade_andar"]
        vel_pulo = self.estado.atributos_jogador["velocidade_pulo"]
        #o jogador nasce no meio do corredor da entrada (x=1267, y=3800)
        self.jogador = Jogador((1267, 3800), 29, 46, "center", vel_caminhar, vel_pulo)
        self.jogador.definir_sprite("sprites/personagens/player_v1.png", (58, 92), recortar_borda=True)

        #cria a imagem da sala (janelinha) para colar na tela mais tarde dando espaço para o hud
        #1024x528 = tela inteira (1024x576) menos os 48px do hud em cima
        self.janelinha = pygame.Surface((1024, 528))

        #carrega o mapa da fase de md
        self.mapa = carregar_imagem("mapas/fase MD.png")

        #já começa com a camera no lugar certo para o jogador nascer no meio da janela
        self._atualizar_camera()

        #cria uma lista nova com as 5 equacoes no estado inicial que é não resolvidas
        self.equacoes = criar_equacoes_md()

        #usa list pra fazer uma copia dos operadores para não usar o global
        self.operadores_disponiveis = list(OPERADORES_INICIAIS)

        #indices que controlam qual operador e qual equacao estao selecionados agora
        self.idx_op = 0
        self.idx_eq = 0

        #mensagem exibida pra orientar o jogador (só aparece na tela das equações)
        self.feedback = (
            "Setas ESQ/DIR: operador | W/S: equacao | "
            "ENTER: encaixar | BACKSPACE: devolver"
        )

        #carrega a fonte uma vez no __init__ pra nao chamar no desenhar()
        self.fonte = carregar_fonte(26)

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

    def _criar_blocos(self) -> list[Bloco]:
        #transforma cada tupla (x, y, largura, altura) de PAREDES_MD e MOVEIS_MD em um Bloco solido
        blocos = []
        for x, y, largura, altura in PAREDES_MD + MOVEIS_MD:
            #"topleft" quer dizer que (x, y) é o canto de cima à esquerda do bloco
            blocos.append(Bloco((x, y), largura, altura, "topleft"))

        #agora transforma também todo livro em um bloco sólido
        for nome, (x, y, largura, altura) in LIVROS_MD.items():
            blocos.append(Bloco((x, y), largura, altura, "topleft"))
        return blocos

    def _criar_livros(self) -> dict[str, ObjetoDeJogo]:
        #cria um dicionario nome -> hitbox do livro, assim da pra saber qual livro foi tocado
        livros = {}
        for nome, (x, y, largura, altura) in LIVROS_MD.items():
            livros[nome] = ObjetoDeJogo((x, y), largura, altura, "topleft")
        return livros

    def _livro_perto(self) -> str | None:
        #devolve o nome do livro que está perto do jogador, ou None se não tiver nenhum
        #inflate aumenta o retangulo do jogador 80px em cada eixo (40px de cada lado), assim ele não precisa pisar em cima do livro
        area = self.jogador.retangulo().inflate(80, 80)
        for nome, livro in self.livros.items():
            if livro.checar_colisao(area):
                return nome
        return None

    def _nivan_perto(self) -> bool:
        #mesma ideia do _livro_perto: aumenta o retangulo do jogador e vê se encosta na gaiola
        area = self.jogador.retangulo().inflate(80, 80)
        return self.nivan.checar_colisao(area)

    def _libertar_nivan(self) -> None:
        #só é chamado quando as 5 equações estão resolvidas e o jogador apertou E perto da gaiola
        self.nivan_livre = True

        #troca a imagem da gaiola pelo nivan solto, mesma proporção do macaco (105x182 -> 58x100)
        self.nivan.definir_sprite("sprites/personagens/Nivan.png", (58, 100))

        #a gaiola sumiu, então o bloco grande sai e entra um do tamanho do nivan solto
        self.blocos.remove(self.bloco_nivan)
        self.bloco_nivan = Bloco(self.nivan.get_pos(), 58, 100, "center")
        self.blocos.append(self.bloco_nivan)

    def _dica(self) -> str | None:
        #devolve o texto que aparece no canto da tela, ou None se não tem nada para avisar
        if self.nivan_livre:
            return "Nivan foi libertado!"

        if self._livro_perto() is not None:
            return "Aperte E para ler o livro"

        if self._nivan_perto():
            if todas_resolvidas(self.equacoes): #so da pra abrir a gaiola com as 5 equações certas
                return "Aperte E para libertar Nivan"
            return "A gaiola está trancada: resolva todas as equações"

        return None

    def _atualizar_camera(self) -> None:
        #centraliza a camera no jogador sem mostrar o que fica fora do mapa
        largura_janela = self.janelinha.get_width()
        altura_janela = self.janelinha.get_height()
        centro = self.jogador.retangulo().center

        #1) alvo: o canto da janela que deixa o jogador no meio (alvo = centro do jogador - metade da janela)
        alvo_x = centro[0] - largura_janela / 2
        alvo_y = centro[1] - altura_janela / 2

        #2) limites: a janela não pode passar das bordas do mapa
        limite_x = self.mapa.get_width() - largura_janela
        limite_y = self.mapa.get_height() - altura_janela

        #na sala a camera não pode mostrar o vazio de baixo, então o limite de baixo é a parede da sala
        limite_sala = FIM_SALA_MD - altura_janela

        #no corredor da entrada o vazio dos lados é inevitável (o corredor é mais estreito que a janela)
        #então o limite vai sendo liberado aos poucos: a camera desce 2px para cada 1px que o jogador desce no corredor
        #até alcançar o jogador de novo. Se liberasse tudo de uma vez a camera daria um pulo ao cruzar a porta
        if centro[1] < ENTRADA_CORREDOR_MD:
            limite_y = limite_sala
        else:
            limite_y = min(limite_y, limite_sala + (centro[1] - ENTRADA_CORREDOR_MD) * 2)

        #3) trava o alvo entre 0 e o limite (max/min) e guarda na camera
        self.camerax = max(0, min(alvo_x, limite_x))
        self.cameray = max(0, min(alvo_y, limite_y))

    def processar_eventos(self, eventos: list[pygame.event.Event]) -> None:
        #faz os eventos no frame pelo main.py

        if self.modo == MODO_EXPLORANDO:
            for evento in eventos:
                #aqui só importam ações de um toque só (KEYDOWN), andar fica no atualizar
                if evento.type != pygame.KEYDOWN:
                    continue

                if evento.key == pygame.K_F1: #liga/desliga as hitboxes
                    self.mostrar_hitboxes = not self.mostrar_hitboxes

                elif evento.key == pygame.K_e and not self.nivan_livre: #interage com o que estiver perto
                    if self._livro_perto() is not None:
                        self.modo = MODO_EQUACOES #abre a parte das equações (ainda a do Juan)
                    elif self._nivan_perto() and todas_resolvidas(self.equacoes):
                        self._libertar_nivan() #equações prontas + perto da gaiola = liberta nivan

        elif self.modo == MODO_EQUACOES: #elif: se o E acabou de abrir as equações, esse mesmo E não pode fechar de novo no mesmo quadro
            for evento in eventos:
                #se o jogador fizer algo que não for pressionar uma tecla ele só ignora e continua
                if evento.type != pygame.KEYDOWN:
                    continue

                #E fecha as equações e volta a explorar (ESC não serve porque o main.py fecha o jogo)
                if evento.key == pygame.K_e:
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

                #navegacao entre as 5 equacoes W/S ou as setas cima e baixo
                if len(self.equacoes) > 0:
                    if evento.key == pygame.K_UP or evento.key == pygame.K_w:
                        self.idx_eq = self.idx_eq - 1
                        self._ajustar_indice_equacao()
                    elif evento.key == pygame.K_DOWN or evento.key == pygame.K_s:
                        self.idx_eq = self.idx_eq + 1
                        self._ajustar_indice_equacao()

                #processa o enter, se tudo ja foi resolvido avanca a fase. se não tenta encaixar o operador
                if evento.key == pygame.K_RETURN: #se teclar o ententer
                    if todas_resolvidas(self.equacoes): #se ja tiver todas resolvidas
                        #a fase NÃO acaba aqui: volta a explorar para o jogador libertar nivan
                        self.modo = MODO_EXPLORANDO
                    elif len(self.operadores_disponiveis) > 0: #se tiver operadores disponiveis
                        eq = self.equacoes[self.idx_eq] #pega a equação selecionada
                        op = self.operadores_disponiveis[self.idx_op] #pega o operador selecionado

                        #quando tentar encaixar o operador, retorna (True/false, mensagem correspondente)
                        ok, msg = tentar_encaixar_operador( #(06/12/2026) a variavel "ok" não está sendo usada ainda mas pode ser algum dia
                            eq, op, self.operadores_disponiveis
                        )
                        self.feedback = msg

                        #caso algum operador seja removido da lista ele reajusta para não ter problema
                        self._ajustar_indice_operador()

                        if todas_resolvidas(self.equacoes):
                            self.feedback = "Todas resolvidas! Aperte ENTER, volte para a sala e liberte Nivan."

                #devolve o operador da equacao selecionada para o inventário
                elif evento.key == pygame.K_BACKSPACE:
                    eq = self.equacoes[self.idx_eq]
                    devolveu = devolver_operador(eq, self.operadores_disponiveis)
                    if devolveu:
                        self.feedback = f"Operador devolvido da equacao {eq['id']}."
                        self._ajustar_indice_operador()

    def atualizar(self, dt: float) -> None:
        #depois de libertar nivan, espera um pouco (para dar tempo de ver ele solto) e conclui a fase
        if self.nivan_livre:
            self.tempo_para_fim = self.tempo_para_fim - dt
            if self.tempo_para_fim <= 0:
                self._concluir_fase()

        #logica continua: andar é mexer, por isso fica aqui (tecla segurada = get_pressed)
        if self.modo == MODO_EXPLORANDO:
            #foto do teclado neste quadro: quais teclas estão apertadas agora
            teclas = pygame.key.get_pressed()
            #começa parado (0) e só muda se alguma direção estiver apertada
            vel_x = 0.0
            vel_y = 0.0

            #esquerda/cima são negativos porque no pygame o y cresce para baixo e o x cresce para a direita
            if teclado_esquerda(teclas):
                vel_x = -self.jogador._velocidade_andar - 2
            elif teclado_direita(teclas):
                vel_x = self.jogador._velocidade_andar + 2

            if teclado_cima(teclas):
                vel_y = -self.jogador._velocidade_andar - 2
            elif teclado_baixo(teclas):
                vel_y = self.jogador._velocidade_andar + 2

            #na diagonal o jogador andaria mais rápido (Pitágoras), então multiplica por 0.7071 (= 1/raiz de 2)
            if vel_x != 0 and vel_y != 0:
                vel_x *= 0.7071
                vel_y *= 0.7071

            #guarda a velocidade no jogador, o mover_horizontal/vertical usa esses valores
            self.jogador._velocidade_horizontal = vel_x
            self.jogador._velocidade_vertical = vel_y

            #as paredes e os moveis são os blocos que empurram o jogador
            blocos = self.blocos

            #anda no eixo x e já corrige se bateu em algum bloco, depois faz o mesmo no eixo y
            #separar os dois eixos deixa o jogador deslizar na parede em vez de ficar travado
            self.jogador.mover_horizontal()
            checar_empurrar_horizontal(self.jogador, blocos)

            #tem_gravidade=False porque a sala é vista de cima (não existe queda nem pulo)
            self.jogador.mover_vertical()
            checar_empurrar_vertical(self.jogador, blocos, tem_gravidade=False)

            #a camera vem por último: primeiro o jogador anda, depois colide, e só então a camera o segue
            self._atualizar_camera()

    def desenhar(self, tela: pygame.Surface) -> None:
        #limpa o frame anterior
        tela.fill((22, 24, 34))

        if self.modo == MODO_EXPLORANDO: #Caso o modo seja o EXPLORANDO, so mostra o player e o mapa
            #faz o desenho do mapa + jogador + livros para colar na tela
            self.janelinha.fill('Black')

            #a camera pode ser decimal (alvo = centro - metade da janela), mas o desenho precisa de pixels inteiros
            camerax = int(self.camerax)
            cameray = int(self.cameray)
            tela_pos = (0 - camerax, 0 - cameray)

            self.janelinha.blit(self.mapa, tela_pos)

            #a caixa vem logo depois do mapa, antes dos personagens, porque é objeto do chão
            self.janelinha.blit(self.caixa.get_surface(), self.caixa.retangulo().move(-camerax, -cameray))

            player_pos = self.jogador.retangulo().move(-camerax, -cameray)
            nivan_pos = self.nivan.retangulo().move(-camerax, -cameray)

            #quem está mais para baixo na tela (pé mais baixo) é desenhado por último, ficando na frente
            if self.jogador.retangulo().bottom < self.nivan.retangulo().bottom:
                self.janelinha.blit(self.jogador.get_surface(), player_pos) #jogador atrás da gaiola
                self.janelinha.blit(self.nivan.get_surface(), nivan_pos)
            else:
                self.janelinha.blit(self.nivan.get_surface(), nivan_pos) #jogador na frente da gaiola
                self.janelinha.blit(self.jogador.get_surface(), player_pos)

            if self.mostrar_hitboxes: #desenha as hitboxes com o mesmo deslocamento da camera
                for bloco in self.blocos:
                    pygame.draw.rect(self.janelinha, (255, 60, 60), bloco.retangulo().move(-camerax, -cameray), 2)
                for livro in self.livros.values():
                    pygame.draw.rect(self.janelinha, (255, 220, 60), livro.retangulo().move(-camerax, -cameray), 2)
                pygame.draw.rect(self.janelinha, (60, 255, 120), player_pos, 2)

            texto_dica = self._dica() #aviso no canto da tela (livro, gaiola trancada, etc)
            if texto_dica is not None:
                dica = self.fonte.render(texto_dica, True, (240, 240, 245))
                self.janelinha.blit(dica, (10, 10))

            tela.blit(self.janelinha, (0, 48))

        elif self.modo == MODO_EQUACOES: #Caso o mood seja o EQUACOES, so mostra a parte de equacoes que vai ser construida por Juan
            #monta as linhas separadas porque o pygame n quebra a linha com o '\n'
            linhas = [
                "FASE 3 - MD (A Sala de Nivan)", #titulo
                self.feedback,
                f"Operadores no inventário: {self.operadores_disponiveis}",
            ]

            if len(self.operadores_disponiveis) > 0: #se a quantidade de operadores disponiveis for maior que 0
                op_atual = self.operadores_disponiveis[self.idx_op] #operador atual é igual ao indice selecioando dos disponiveis
                linhas.append(f"Operador selecionado: [{op_atual}]") 
            else:
                linhas.append("Operador selecionado: [nenhum]") #se não tiver operadores

            linhas.append("")

            #o enumerate da o indice i e o dicionario da equação
            for i, eq in enumerate(self.equacoes):
                if i == self.idx_eq: #se o indice for igual ao com a equação selecionada coloca o marcador
                    marcador = "->"
                else:
                    marcador = "  " #se não coloca o espaço para alinhar o texto nas demais

                if eq["atual"] is not None: #se ja tiver algum operador 
                    slot = eq["atual"] #mostra ele
                else: 
                    slot = "?" #se não mostra "?"

                if eq["resolvida"]: #se a equação estiver resolvida
                    estado_eq = "OK" #coloca o OK
                else:
                    estado_eq = "FALSA" #se não coloca a mensagem "FALSA"

                linhas.append(
                    f"{marcador} Eq {eq['id']}: {eq['antes']} [ {slot} ] {eq['depois']}  [{estado_eq}]"
                ) #junta tudo em uma string só e joga na lista para printar na tela depois

            #desenha cada linha uma abaixo da outra com a cordenada y
            y = 32 
            for linha in linhas:
                surf = self.fonte.render(linha, True, (240, 240, 245)) 
                ''' 
                quanto ao surf: 
                o self.fonte é a fonte predefinida de 26 no __init__
                o .render é do pygame com o texto desenhado
                a linha é a string que vai virar imagem 
                o True é pra deixar a letra bonita e suavizada
                (240, 240, 245) é a cor (quase um branco total)
                '''
                tela.blit(surf, (36, y)) #coloca o surf na tela
                y = y + 32

    def _concluir_fase(self) -> None:
        if "MD" not in self.estado.fases_concluidas: #se for chamado mais de uma vez ele nao duplica as entradas
            self.estado.fases_concluidas.append("MD")

        if "Nivan" not in self.estado.professores_resgatados: #mesma coisa que em cima
            self.estado.professores_resgatados.append("Nivan")

        #salva os operadores que sobraram para ser usado na fase 4 de IP
        self.estado.operadores_restantes = list(self.operadores_disponiveis)

        #avisa pra main.py que pode ir para a proxima cena
        self.proxima_cena = "ip"