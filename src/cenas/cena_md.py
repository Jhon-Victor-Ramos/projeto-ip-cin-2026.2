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

import pygame

#CenaBase e EstadoDoJogo que é o que define o modelo a ser seguido
from src.cenas.cena_base import CenaBase, EstadoDoJogo

'''
importa a padronização de config semelhante ao cena_sd 
quanto ao tamanho da tela fiz de forma fixa que é como estava 
fazendo antes, mandei mensagem perguntando se é necessário mudar
'''
from src.config import COR_DESTAQUE, COR_FUNDO, COR_SECUNDARIA, COR_TEXTO

#funcoes da logica das 5 equacoes
from src.sistemas.equacoes_md import (
    OPERADORES_INICIAIS,
    criar_equacoes_md,
    devolver_operador,
    tentar_encaixar_operador,
    todas_resolvidas,
)

#carrega fonte com cache em memoria pra não ter que ficar relendo o disco todo frame
from src.sistemas.recursos import carregar_fonte

#dimensões dos retângulos (BOTAO_OP = botão do operador)
LARGURA_SLOT = 56
ALTURA_SLOT = 36
LARGURA_BOTAO_OP = 64
ALTURA_BOTAO_OP = 38

#cria o slot onde vai ficar cada equação com o pygame.rect no mesmo estilo de cena_sd
def _criar_retangulo_slots(qtd_equacoes: int) -> list[pygame.Rect]: 
    rects: list[pygame.Rect] = []
    x_slot = 260 #eixo X em que vão ficar alinhados
    y_inicial = 210 #onde começa
    espaco_y = 52 #espaço definido entre eles

    for i in range(qtd_equacoes):
        y_slot = y_inicial + i * espaco_y
        rects.append(pygame.Rect(x_slot, y_slot, LARGURA_SLOT, ALTURA_SLOT))

    return rects

#cria os botoes de operador no canto com o pygame.rect seguindo o estilo de cena_sd
def _criar_retangulo_operadores(operadores: list[str]) -> list[pygame.Rect]:
    rects: list[pygame.Rect] = []
    #os 3 abaixo seguem a mesma logica da função de cima
    x_inicial = 80
    y_barra = 490
    espaco_x = 76

    for i in range(len(operadores)):
        x_btn = x_inicial + i * espaco_x
        rects.append(pygame.Rect(x_btn, y_barra, LARGURA_BOTAO_OP, ALTURA_BOTAO_OP))

    return rects

#CenaMD herda de CenaBase para o main.py conseguir gerenciar o ciclo da fase
#processar_eventos, atualizar, desenhar e trocar de cena pelo self.proxima_cena
class CenaMD(CenaBase):
    def __init__(self, estado: EstadoDoJogo) -> None:
        #inicia atributos base da cena predefinidos
        super().__init__(estado)

        #cria uma lista nova com as 5 equacoes no estado inicial que é não resolvidas
        self.equacoes = criar_equacoes_md()

        #usa list pra fazer uma copia dos operadores para não usar o global
        self.operadores_disponiveis = list(OPERADORES_INICIAIS)

        #indices que controlam qual operador e qual equacao estao selecionados agora
        self.idx_op = 0
        self.idx_eq = 0

        #mensagem exibida pra orientar o jogador 
        self.feedback = [
            "Setas ESQ/DIR ou CLIQUE: Operador | W/S ou clique no slot: Equação",
            "Arraste para o slot ou apertar ENTER: Encaixar | Botao direito/BACKSPACE: Devolver",
        ]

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

    def processar_eventos(self, eventos: list[pygame.event.Event]) -> None:
        #faz os eventos no frame pelo main.py
        for evento in eventos:
            #se o jogador fizer algo que não for pressionar uma tecla ele só ignora e continua
            if evento.type != pygame.KEYDOWN:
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
                    self._concluir_fase() #conclui a fase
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
                        self.feedback = "Todas resolvidas! Aperte ENTER para ir a IP."

            #devolve o operador da equacao selecionada para o inventário
            elif evento.key == pygame.K_BACKSPACE:
                eq = self.equacoes[self.idx_eq]
                devolveu = devolver_operador(eq, self.operadores_disponiveis)
                if devolveu:
                    self.feedback = f"Operador devolvido da equacao {eq['id']}."
                    self._ajustar_indice_operador()

    def atualizar(self, dt: float) -> None:
        #aqui é para timer ou uma logica continua, por hora (06/12/2026) descenessário, por isso o pass
        pass

    def desenhar(self, tela: pygame.Surface) -> None:
        #limpa o frame anterior
        tela.fill((22, 24, 34))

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