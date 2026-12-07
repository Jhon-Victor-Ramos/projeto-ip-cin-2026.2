from __future__ import annotations
from dataclasses import dataclass

import pygame

from src.config import ALTURA_TELA, COR_DESTAQUE, COR_SECUNDARIA, COR_TEXTO, LARGURA_TELA
from src.sistemas.recursos import carregar_fonte

# Ordem fixa exibida nos botões na parte de baixo do modal (mapeei nas teclas de 1 até 4)
ORDEM_PORTAS: tuple[str, ...] = ("AND", "OR", "XOR", "NOT")

CORES_PORTAS_MODAL: dict[str, tuple[int, int, int]] = {
    "AND": (80, 170, 255),
    "OR": (90, 210, 130),
    "XOR": (235, 185, 70),
    "NOT": (230, 100, 110),
}

COR_SINAL_ALTO = (80, 225, 130) # Sinal lógico 1 (energizado)
COR_SINAL_BAIXO = (210, 85, 95) # Sinal lógico 0 (desligado)
COR_SINAL_VAZIO = (95, 102, 120) # Fio ainda sem porta conectada

def avaliar_porta(tipo: str, entradas: list[int]) -> int:
    """Calcula a saída booleana de uma porta lógica a partir das entradas. É 0 ou 1."""
    if tipo == "NOT":
        return 1 - entradas[0]
    if tipo == "AND":
        return entradas[0] & entradas[1]
    if tipo == "OR":
        return entradas[0] | entradas[1]
    if tipo == "XOR":
        return entradas[0] ^ entradas[1]
    raise ValueError(f"Porta lógica desconhecida: {tipo}")

def _cor_do_sinal(valor: int | None) -> tuple[int, int, int]:
    """Retorna a cor visual do pino conforme o nível lógico que está atualmente."""
    if valor == 1:
        return COR_SINAL_ALTO
    if valor == 0:
        return COR_SINAL_BAIXO
    return COR_SINAL_VAZIO

@dataclass
class SlotCircuito:
    """É para represetanr um local vazio no circuito onde o jogador vai colocar a porta lógica"""
    indice: int # Posição na ordem (0, 1, 2...)
    aridade: int # Quantidade de entradas aceitas (1 para uma NOT, 2 para binárias)
    fontes: tuple[str, ...] # Nomes dos sinais de entrada (ex.: ("A", "B") ou ("S0",))
    pos_relativa: tuple[int, int] # É o centro do slot. É relativo ao canto superior esquerdo do modal
    porta: str | None = None # Porta que está encaixada atualmente pelo jogador

class CircuitoBooleano:
    """Faz o controle da lógica, dos eventos e da renderização do modal de um painel de SD"""

    LARGURA_MODAL = 760
    ALTURA_MODAL = 430
    TAMANHO_SLOT = (104, 48)

    def __init__( self, numero: int, titulo: str, entradas: dict[str, int], pos_entradas: dict[str, tuple[int, int]], slots: list[SlotCircuito], pos_saida: tuple[int, int], saida_esperada: int = 1 ) -> None:
        self.numero = numero
        self.titulo = titulo
        self.entradas = entradas
        self.pos_entradas = pos_entradas
        self.slots = slots
        self.pos_saida = pos_saida
        self.saida_esperada = saida_esperada

        self.slot_selecionado: int = 0
        self.feedback: str = "Selecione um slot e encaixe para obter saída 1"
        self.feedback_erro: bool = False

        # Para carregar as fontes usadas somente dentro da interface do modal
        self._fonte_titulo = carregar_fonte(34)
        self._fonte_sub = carregar_fonte(22)
        self._fonte_pino = carregar_fonte(22)
        self._fonte_botao = carregar_fonte(20)
        self._fonte_dica = carregar_fonte(18)

        # Caixa principal ficar centralizada na tela
        # Todos os elementos internos dela usam coordenadas relativas a ela
        self._caixa = pygame.Rect(0, 0, self.LARGURA_MODAL, self.ALTURA_MODAL)
        self._caixa.center = (LARGURA_TELA // 2, ALTURA_TELA // 2)

        # Pré-calcula os retângulos clicáveis (que vão servir para oos slots, botões de inventário e botão de teste, por exemplo)
        self._rects_slots: list[pygame.Rect] = self._calcular_rects_slots()
        self._rects_botoes_portas: dict[str, pygame.Rect] = {}
        self._rect_botao_testar: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self._calcular_rects_barra_inferior()

    def _calcular_rects_slots(self) -> list[pygame.Rect]:
        """Converte a posição relativa de cada slot em pygame.Rect na tela"""
        rects: list[pygame.Rect] = []
        for slot in self.slots:
            rect = pygame.Rect(0, 0, *self.TAMANHO_SLOT)
            rect.center = (
                self._caixa.left + slot.pos_relativa[0],
                self._caixa.top + slot.pos_relativa[1],
            )
            rects.append(rect)
        return rects

    def _calcular_rects_barra_inferior(self) -> None:
        """Para posicionar os 4 botões de portas e o botão 'TESTAR' alinhados na base do modal"""
        largura_btn = 120
        altura_btn = 44
        espaco = 14
        largura_testar = 150
        y_barra = self._caixa.top + 324

        # Centraliza tudo horizontalmente dentro da caixa do modal
        largura_total = len(ORDEM_PORTAS) * largura_btn + (len(ORDEM_PORTAS) - 1) * espaco + 24 + largura_testar
        x_atual = self._caixa.centerx - largura_total // 2

        for tipo in ORDEM_PORTAS:
            self._rects_botoes_portas[tipo] = pygame.Rect(x_atual, y_barra, largura_btn, altura_btn)
            x_atual += largura_btn + espaco

        self._rect_botao_testar = pygame.Rect(x_atual + 10, y_barra, largura_testar, altura_btn)

    def calcular_sinais(self) -> dict[str, int | None]:
        """Para propagar os bits das entradas pelos slots em ordem e retornando o valor de cada fio"""
        sinais: dict[str, int | None] = dict(self.entradas)

        # Como os slots são feitos da esquerda para a direita, cada saída S{i} já vai estar pronta
        for slot in self.slots:
            chave_saida = f"S{slot.indice}"
            valores_entrada = [sinais.get(origem) for origem in slot.fontes]

            # Se o slot está vazio ou alguma entrada ainda não recebeu sinal, a saída fica vai ficar indefinida
            if slot.porta is None or any(v is None for v in valores_entrada):
                sinais[chave_saida] = None
            else:
                sinais[chave_saida] = avaliar_porta(slot.porta, [int(v) for v in valores_entrada])

        return sinais

    def devolver_portas(self, inventario: dict[str, int]) -> None:
        """Devolve todas as peças encaixadas ao inventário para conseguir evitar de perder as peças quando cancelar"""
        for slot in self.slots:
            if slot.porta is not None:
                inventario[slot.porta] = inventario.get(slot.porta, 0) + 1
                slot.porta = None

    def _colocar_porta(self, tipo: str, inventario: dict[str, int]) -> None:
        """Tenta encaixar uma porta que está no inventário no slot que o jogador selecionou, validando os argumentos e o estoque"""
        slot = self.slots[self.slot_selecionado]

        # Valida a compatibilidade entre a quantidade de entradas da porta e também do slot
        aridade_porta = 1 if tipo == "NOT" else 2
        if aridade_porta != slot.aridade:
            if slot.aridade == 1:
                self.feedback = "Este slot tem 1 entrada: só aceita porta NOT."
            else:
                self.feedback = "Porta NOT tem 1 entrada: use AND, OR ou XOR neste slot."
            self.feedback_erro = True
            return

        if slot.porta == tipo:
            return

        if inventario.get(tipo, 0) <= 0:
            self.feedback = f"Sem porta {tipo} no inventário. Explore a sala para coletar."
            self.feedback_erro = True
            return

        # Se já tinha outra porta no slot, devolve antes de descontar a nova
        if slot.porta is not None:
            inventario[slot.porta] += 1

        inventario[tipo] -= 1
        slot.porta = tipo
        self.feedback = f"Porta {tipo} encaixada no Slot {slot.indice + 1}."
        self.feedback_erro = False

    def _remover_porta(self, indice_slot: int, inventario: dict[str, int]) -> None:
        """Remove a porta de um slot específico e devolve a peça ao inventário"""
        slot = self.slots[indice_slot]
        if slot.porta is None:
            return

        porta_removida = slot.porta
        inventario[porta_removida] += 1
        slot.porta = None
        self.feedback = f"Porta {porta_removida} devolvida ao inventário."
        self.feedback_erro = False

    def _testar_circuito(self) -> bool:
        """Vai validar se todos os slots estão preenchidos e também se a saída final bate com a esperada"""
        sinais = self.calcular_sinais()
        saida_final = sinais.get(f"S{len(self.slots) - 1}")

        if saida_final is None:
            self.feedback = "Preencha todos os slots antes de energizar o circuito."
            self.feedback_erro = True
            return False

        if saida_final != self.saida_esperada:
            self.feedback = f"Curto! A saída deu {saida_final} (e precisa ser {self.saida_esperada}). Troque as portas!"
            self.feedback_erro = True
            return False

        self.feedback_erro = False
        return True

    def processar_evento(self, evento: pygame.event.Event, inventario: dict[str, int]) -> str | None:
        """Processa o mouse e o teclado no modal e retorna três coisas: 'RESOLVIDO', 'FECHAR' ou None."""
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_TAB:
                return "FECHAR"

            if evento.key in (pygame.K_LEFT, pygame.K_a, pygame.K_UP, pygame.K_w):
                self.slot_selecionado = (self.slot_selecionado - 1) % len(self.slots)
            elif evento.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_DOWN, pygame.K_s):
                self.slot_selecionado = (self.slot_selecionado + 1) % len(self.slots)
            elif evento.key in (pygame.K_BACKSPACE, pygame.K_DELETE):
                self._remover_porta(self.slot_selecionado, inventario)
            elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self._testar_circuito():
                    return "RESOLVIDO"
            elif evento.key == pygame.K_1:
                self._colocar_porta("AND", inventario)
            elif evento.key == pygame.K_2:
                self._colocar_porta("OR", inventario)
            elif evento.key == pygame.K_3:
                self._colocar_porta("XOR", inventario)
            elif evento.key == pygame.K_4:
                self._colocar_porta("NOT", inventario)
            return None

        if evento.type == pygame.MOUSEBUTTONDOWN:
            pos = evento.pos

            # Dos cliques em um slot: botão esquerdo seleciona e o botão direito remove a porta
            for indice, rect in enumerate(self._rects_slots):
                if rect.collidepoint(pos):
                    self.slot_selecionado = indice
                    if evento.button == 3:
                        self._remover_porta(indice, inventario)
                    return None

            if evento.button != 1:
                return None

            # Clique nos botões de portas do inventário
            for tipo, rect in self._rects_botoes_portas.items():
                if rect.collidepoint(pos):
                    self._colocar_porta(tipo, inventario)
                    return None

            # Clique no botão TESTAR
            if self._rect_botao_testar.collidepoint(pos):
                if self._testar_circuito():
                    return "RESOLVIDO"

        return None

    def _ponto_origem_sinal(self, origem: str) -> tuple[int, int]:
        """Calcula a coordenada exata de onde sai o fio de uma entrada ou de um slot anterior"""
        if origem in self.pos_entradas:
            ex, ey = self.pos_entradas[origem]
            return (self._caixa.left + ex + 18, self._caixa.top + ey)

        # Saída intermediária (os S_i, tipo S_0 etc) parte da borda direita do slot
        indice = int(origem[1:])
        rect_slot = self._rects_slots[indice]
        return (rect_slot.right, rect_slot.centery)

    def _desenhar_fio( self, tela: pygame.Surface, inicio: tuple[int, int], fim: tuple[int, int], valor: int | None) -> None:
        """Desenha a conexão num estilo de circuito impresso (linha reta, curva em L ou em Z)"""
        cor = _cor_do_sinal(valor)
        x_meio = (inicio[0] + fim[0]) // 2
        pontos = [inicio, (x_meio, inicio[1]), (x_meio, fim[1]), fim]
        pygame.draw.lines(tela, cor, False, pontos, 3)

    def desenhar(self, tela: pygame.Surface, inventario: dict[str, int]) -> None:
        """Renderiza a parte visual: o overlay escuro, o esquema elétrico vivo e os controles do painel"""
        # essa daqui eu usei um esqueleto que a IA gerou pois não consegui fazer e com pesquisa em fórum também! Já revisei e aparenta estar certo.
        overlay = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
        overlay.fill((10, 10, 16, 200))
        tela.blit(overlay, (0, 0))

        # Moldura principal do modal
        pygame.draw.rect(tela, (26, 28, 40), self._caixa, border_radius=12)
        pygame.draw.rect(tela, COR_DESTAQUE, self._caixa, 2, border_radius=12)

        # O cabeçalho
        surf_titulo = self._fonte_titulo.render(self.titulo, True, COR_DESTAQUE)
        tela.blit(surf_titulo, surf_titulo.get_rect(centerx=self._caixa.centerx, top=self._caixa.top + 18))

        surf_obj = self._fonte_sub.render(
            f"Objetivo: monte as portas para a saída final virar {self.saida_esperada}",
            True,
            COR_SECUNDARIA,
        )
        tela.blit(surf_obj, surf_obj.get_rect(centerx=self._caixa.centerx, top=self._caixa.top + 58))

        # Calcula os valores atuais de cada fio antes de desenhar o diagrama
        sinais = self.calcular_sinais()

        # 1. Desenha fios ligando origens aos slots
        for slot, rect_slot in zip(self.slots, self._rects_slots):
            for idx_ent, origem in enumerate(slot.fontes):
                p_inicio = self._ponto_origem_sinal(origem)
                if slot.aridade == 1:
                    p_fim = (rect_slot.left, rect_slot.centery)
                else:
                    deslocamento = -11 if idx_ent == 0 else 11
                    p_fim = (rect_slot.left, rect_slot.centery + deslocamento)
                self._desenhar_fio(tela, p_inicio, p_fim, sinais.get(origem))

        # 2. Desenha fio do último slot até o LED de saída
        chave_final = f"S{len(self.slots) - 1}"
        saida_final = sinais.get(chave_final)
        pos_led = (self._caixa.left + self.pos_saida[0], self._caixa.top + self.pos_saida[1])
        self._desenhar_fio(
            tela,
            self._ponto_origem_sinal(chave_final),
            (pos_led[0] - 24, pos_led[1]),
            saida_final,
        )

        # 3. Desenha os pinos de entrada (A, B, C...)
        for nome, (ex, ey) in self.pos_entradas.items():
            valor = self.entradas[nome]
            centro = (self._caixa.left + ex, self._caixa.top + ey)
            pygame.draw.circle(tela, _cor_do_sinal(valor), centro, 18)
            pygame.draw.circle(tela, COR_TEXTO, centro, 18, 2)
            txt = self._fonte_pino.render(str(valor), True, (16, 18, 24))
            tela.blit(txt, txt.get_rect(center=centro))

            rotulo = self._fonte_dica.render(nome, True, COR_SECUNDARIA)
            tela.blit(rotulo, rotulo.get_rect(right=centro[0] - 24, centery=centro[1]))

        # 4. Desenha os slots encaixáveis e os valores intermediários nas saídas
        for indice, (slot, rect_slot) in enumerate(zip(self.slots, self._rects_slots)):
            cor_fundo = CORES_PORTAS_MODAL[slot.porta] if slot.porta else (42, 46, 64)
            cor_borda = COR_DESTAQUE if indice == self.slot_selecionado else COR_TEXTO
            espessura = 3 if indice == self.slot_selecionado else 2

            pygame.draw.rect(tela, cor_fundo, rect_slot, border_radius=6)
            pygame.draw.rect(tela, cor_borda, rect_slot, espessura, border_radius=6)

            texto_slot = slot.porta if slot.porta else "?"
            cor_texto = (16, 18, 24) if slot.porta else COR_TEXTO
            surf_slot = self._fonte_pino.render(texto_slot, True, cor_texto)
            tela.blit(surf_slot, surf_slot.get_rect(center=rect_slot.center))

            # Legenda discreta abaixo do slot indicando se espera 1 ou 2 entradas
            legenda = "1 entrada" if slot.aridade == 1 else "2 entradas"
            surf_leg = self._fonte_dica.render(legenda, True, COR_SECUNDARIA)
            tela.blit(surf_leg, surf_leg.get_rect(centerx=rect_slot.centerx, top=rect_slot.bottom + 6))

            # Se não for o último slot e já tiver resultado, mostra o bit intermediário perto da saída
            if indice < len(self.slots) - 1:
                val_inter = sinais.get(f"S{indice}")
                if val_inter is not None:
                    surf_bit = self._fonte_dica.render(str(val_inter), True, _cor_do_sinal(val_inter))
                    tela.blit(surf_bit, (rect_slot.right + 6, rect_slot.centery - 22))

        # 5. Desenha o LED de saída final
        pygame.draw.circle(tela, _cor_do_sinal(saida_final), pos_led, 24)
        pygame.draw.circle(tela, COR_TEXTO, pos_led, 24, 2)
        txt_led = "?" if saida_final is None else str(saida_final)
        surf_led = self._fonte_titulo.render(txt_led, True, (16, 18, 24))
        tela.blit(surf_led, surf_led.get_rect(center=pos_led))

        surf_lbl_saida = self._fonte_dica.render("SAÍDA", True, COR_SECUNDARIA)
        tela.blit(surf_lbl_saida, surf_lbl_saida.get_rect(centerx=pos_led[0], top=pos_led[1] + 30))

        # 6. Mensagem de feedback dentro do modal
        cor_fb = COR_SINAL_BAIXO if self.feedback_erro else COR_TEXTO
        surf_fb = self._fonte_sub.render(self.feedback, True, cor_fb)
        tela.blit(surf_fb, surf_fb.get_rect(centerx=self._caixa.centerx, top=self._caixa.top + 286))

        # 7. Barra inferior: botões do inventário + botão TESTAR
        for idx, tipo in enumerate(ORDEM_PORTAS, start=1):
            rect = self._rects_botoes_portas[tipo]
            qtd = inventario.get(tipo, 0)
            cor_btn = CORES_PORTAS_MODAL[tipo] if qtd > 0 else (50, 54, 68)
            cor_txt = (16, 18, 24) if qtd > 0 else (130, 136, 150)

            pygame.draw.rect(tela, cor_btn, rect, border_radius=6)
            pygame.draw.rect(tela, COR_TEXTO if qtd > 0 else (80, 86, 102), rect, 2, border_radius=6)
            surf_btn = self._fonte_botao.render(f"[{idx}] {tipo} ({qtd})", True, cor_txt)
            tela.blit(surf_btn, surf_btn.get_rect(center=rect.center))

        pygame.draw.rect(tela, COR_SINAL_ALTO, self._rect_botao_testar, border_radius=6)
        pygame.draw.rect(tela, COR_TEXTO, self._rect_botao_testar, 2, border_radius=6)
        surf_testar = self._fonte_botao.render("[ENTER] TESTAR", True, (16, 18, 24))
        tela.blit(surf_testar, surf_testar.get_rect(center=self._rect_botao_testar.center))

        # 8. Rodapé com atalhos
        controles = "[1-4] ou Clique: encaixar  |  [BACKSPACE/Dir.]: remover  |  [TAB] Voltar"
        surf_ctrl = self._fonte_dica.render(controles, True, COR_SECUNDARIA)
        tela.blit(surf_ctrl, surf_ctrl.get_rect(centerx=self._caixa.centerx, bottom=self._caixa.bottom - 18))

def criar_circuito_sd(numero: int) -> CircuitoBooleano:
    """Aqui criam-se os 3 circuitos da Fase 2 (a de SD), calibrados às peças de cada zona."""
    if numero == 1:
        # No primeiro circuito (que é a primeira zona, tem essas peças disponíveis: OR e AND):
            # A=1, B=0 -> [Slot 0] -> Saída 1
            # Solução é usar a porta OR
            # (AND vai gerar 0 e dá um curto)
        return CircuitoBooleano(
            numero=1,
            titulo="Circuito 1: Portão 1 (Aquecimento)",
            entradas={"A": 1, "B": 0},
            pos_entradas={"A": (130, 142), "B": (130, 214)},
            slots=[
                SlotCircuito(indice=0, aridade=2, fontes=("A", "B"), pos_relativa=(365, 178)),
            ],
            pos_saida=(610, 178),
            saida_esperada=1,
        )

    if numero == 2:
        # No segundo circuito, tem as seguintes peças: XOR, NOT e talvez um AND da Zona 1:
        # A=1, B=1 -> [Slot 0 (2 ent.)] -> [Slot 1 (1 ent.)] -> Saída 1
        # Solução é usar a porta XOR (que fica 1^1=0) seguida de NOT (que aí gera: ~0=1)
        return CircuitoBooleano(
            numero=2,
            titulo="Circuito 2: Portão 2 (Inversão)",
            entradas={"A": 1, "B": 1},
            pos_entradas={"A": (105, 142), "B": (105, 214)},
            slots=[
                SlotCircuito(indice=0, aridade=2, fontes=("A", "B"), pos_relativa=(275, 178)),
                SlotCircuito(indice=1, aridade=1, fontes=("S0",), pos_relativa=(465, 178)),
            ],
            pos_saida=(645, 178),
            saida_esperada=1,
        )

    # A terceira zona tem essas peças: NOT, XOR, OR e talvez um AND:
        # Ramo de cima: A=1, B=0 -> [Slot 0 (2 ent.)] -> S0
        # Ramo de baixo: C=1 -> [Slot 1 (1 ent.)] -> S1 (com uma porta NOT vira 0)
        # Final: S0 e S1 -> [Slot 2 (2 ent.)] -> Saída 1.
        # Solução: Slot 1 = NOT, e {OR, XOR} nos Slots 0 e 2 (AND em qualquer slot gera 0).
    return CircuitoBooleano(
        numero=3,
        titulo="Circuito 3: Portão 3 (Circuito Completo)",
        entradas={"A": 1, "B": 0, "C": 1},
        pos_entradas={"A": (95, 118), "B": (95, 166), "C": (95, 232)},
        slots=[
            SlotCircuito(indice=0, aridade=2, fontes=("A", "B"), pos_relativa=(255, 142)),
            SlotCircuito(indice=1, aridade=1, fontes=("C",), pos_relativa=(255, 232)),
            SlotCircuito(indice=2, aridade=2, fontes=("S0", "S1"), pos_relativa=(465, 186)),
        ],
        pos_saida=(645, 186),
        saida_esperada=1,
    )