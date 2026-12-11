from __future__ import annotations
from dataclasses import dataclass

import pygame

from src.config import ALTURA_TELA, COR_DESTAQUE, COR_SECUNDARIA, COR_TEXTO, LARGURA_TELA
from src.sistemas.recursos import carregar_fonte, carregar_imagem

# Ordem fixa exibida nos botões na parte de baixo do modal (mapeei nas teclas de 1 até 4)
ORDEM_PORTAS: tuple[str, ...] = ("AND", "OR", "XOR", "NOT")

CORES_PORTAS_MODAL: dict[str, tuple[int, int, int]] = {
    "AND": (80, 170, 255),
    "OR": (90, 210, 130),
    "XOR": (235, 185, 70),
    "NOT": (230, 100, 110),
}

COR_SINAL_ALTO = (80, 225, 130)  # Sinal lógico 1 (energizado)
COR_SINAL_BAIXO = (210, 85, 95)  # Sinal lógico 0 (desligado)
COR_SINAL_VAZIO = (95, 102, 120)  # Fio ainda sem porta conectada

# Distância mínima em pixels para diferenciar um clique rápido de um arrasto
DISTANCIA_MINIMA_ARRASTO = 6

# Tempos do efeito de curto-circuito (painel apaga rápido e a fala fica um pouco mais)
DURACAO_CURTO = 1.25
DURACAO_FALA_CURTO = 2.8


def _escalar_proporcional(imagem: pygame.Surface, max_largura: int, max_altura: int) -> pygame.Surface:
    """Redimensiona mantendo a proporção da pixel art dentro do retângulo limite."""
    largura, altura = imagem.get_size()
    fator = min(max_largura / largura, max_altura / altura)
    novo_tamanho = (max(1, round(largura * fator)), max(1, round(altura * fator)))
    return pygame.transform.scale(imagem, novo_tamanho)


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
    """É para representar um local vazio no circuito onde o jogador vai colocar a porta lógica"""

    indice: int  # Posição na ordem (0, 1, 2...)
    qtd_entradas: int  # Quantidade de entradas aceitas (1 para uma NOT, 2 para binárias)
    fontes: tuple[str, ...]  # Nomes dos sinais de entrada (ex.: ("A", "B") ou ("S0",))
    pos_relativa: tuple[int, int]  # É o centro do slot. É relativo ao canto superior esquerdo do modal
    porta: str | None = None  # Porta que está encaixada atualmente pelo jogador


class CircuitoBooleano:
    """Faz o controle da lógica, dos eventos e da renderização do modal de um painel de SD"""

    LARGURA_MODAL = 760
    ALTURA_MODAL = 430
    TAMANHO_SLOT = (112, 56)

    def __init__(
        self,
        numero: int,
        titulo: str,
        entradas: dict[str, int],
        pos_entradas: dict[str, tuple[int, int]],
        slots: list[SlotCircuito],
        pos_saida: tuple[int, int],
        saida_esperada: int = 1,
    ) -> None:
        self.numero = numero
        self.titulo = titulo
        self.entradas = entradas
        self.pos_entradas = pos_entradas
        self.slots = slots
        self.pos_saida = pos_saida
        self.saida_esperada = saida_esperada

        self.slot_selecionado: int = 0
        self.feedback: str = "Monte as portas nos slots e teste para obter saída 1"
        self.feedback_erro: bool = False

        # Controle do efeito de curto-circuito (apagão temporário + fala do jogador)
        self._tempo_curto: float = 0.0
        self._tempo_fala: float = 0.0
        self._fala_atual: str = ""

        # Controle do arrasto das peças (tipo inventário do Minecraft)
        self._arrastando_porta: str | None = None
        self._arrasto_origem: tuple[str, int | None] | None = None  # ("inventario", None) ou ("slot", indice)
        self._arrasto_pos_inicial: tuple[int, int] = (0, 0)
        self._arrasto_ativo: bool = False
        self._pos_mouse: tuple[int, int] = (0, 0)

        # Para carregar as fontes usadas somente dentro da interface do modal
        self._fonte_titulo = carregar_fonte(34)
        self._fonte_sub = carregar_fonte(22)
        self._fonte_pino = carregar_fonte(22)
        self._fonte_botao = carregar_fonte(20)
        self._fonte_botao_menor = carregar_fonte(17)
        self._fonte_dica = carregar_fonte(18)

        # Carrega os ícones das portas em assets/operadores/ e o retrato do jogador para a fala
        self._icones_slot: dict[str, pygame.Surface] = {}
        self._icones_botao: dict[str, pygame.Surface] = {}
        self._icones_botao_apagado: dict[str, pygame.Surface] = {}
        self._carregar_icones_portas()
        self._retrato_jogador: pygame.Surface | None = self._carregar_retrato_jogador()

        # Caixa principal ficar centralizada na tela
        # Todos os elementos internos dela usam coordenadas relativas a ela
        self._caixa = pygame.Rect(0, 0, self.LARGURA_MODAL, self.ALTURA_MODAL)
        self._caixa.center = (LARGURA_TELA // 2, ALTURA_TELA // 2)

        # Botão X no canto superior direito para fechar o modal
        self._rect_botao_fechar = pygame.Rect(self._caixa.right - 44, self._caixa.top + 12, 32, 32)

        # Pré-calcula os retângulos clicáveis (slots, botões de inventário e botão de teste)
        self._rects_slots: list[pygame.Rect] = self._calcular_rects_slots()
        self._rects_botoes_portas: dict[str, pygame.Rect] = {}
        self._rect_botao_testar: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self._calcular_rects_barra_inferior()

    def _carregar_retrato_jogador(self) -> pygame.Surface | None:
        """Carrega o sprite do jogador para exibir ao lado da fala quando der curto."""
        try:
            img_crua = carregar_imagem("sprites/personagens/player_v1.png", None, recortar_borda=True)
            return _escalar_proporcional(img_crua, 32, 44)
        except FileNotFoundError:
            return None

    def _carregar_icones_portas(self) -> None:
        """Carrega os sprites das 4 portas lógicas para exibir nos slots e botões."""
        for tipo in ORDEM_PORTAS:
            caminho = f"operadores/{tipo.lower()}.png"
            try:
                img_crua = carregar_imagem(caminho, None, recortar_borda=True)
            except FileNotFoundError:
                continue

            self._icones_slot[tipo] = _escalar_proporcional(img_crua, 92, 48)
            icone_btn = _escalar_proporcional(img_crua, 42, 30)
            self._icones_botao[tipo] = icone_btn

            # Versão mais transparente pra quando o estoque daquela porta estiver zerado
            icone_apagado = icone_btn.copy()
            icone_apagado.set_alpha(95)
            self._icones_botao_apagado[tipo] = icone_apagado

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
        largura_btn = 128
        altura_btn = 44
        espaco = 10
        largura_testar = 152
        y_barra = self._caixa.top + 324

        # Centraliza tudo horizontalmente dentro da caixa do modal
        largura_total = len(ORDEM_PORTAS) * largura_btn + (len(ORDEM_PORTAS) - 1) * espaco + 16 + largura_testar
        x_atual = self._caixa.centerx - largura_total // 2

        for tipo in ORDEM_PORTAS:
            self._rects_botoes_portas[tipo] = pygame.Rect(x_atual, y_barra, largura_btn, altura_btn)
            x_atual += largura_btn + espaco

        self._rect_botao_testar = pygame.Rect(x_atual + 6, y_barra, largura_testar, altura_btn)

    def atualizar(self, dt: float) -> None:
        """Atualiza os contadores do apagão do painel e da caixa de fala do jogador."""
        if self._tempo_curto > 0.0:
            self._tempo_curto = max(0.0, self._tempo_curto - dt)
        if self._tempo_fala > 0.0:
            self._tempo_fala = max(0.0, self._tempo_fala - dt)

    def _disparar_curto(self, motivo: str, fala: str) -> None:
        """Ativa o apagão rápido do painel e mostra a reação do personagem."""
        self._tempo_curto = DURACAO_CURTO
        self._tempo_fala = DURACAO_FALA_CURTO
        self._fala_atual = fala
        self.feedback = motivo
        self.feedback_erro = True

    def calcular_sinais(self) -> dict[str, int | None]:
        """Propaga os bits pelos slots em ordem; se a porta não bater com as entradas, a saída fica sem sinal."""
        sinais: dict[str, int | None] = dict(self.entradas)

        # Como os slots são feitos da esquerda para a direita, cada saída S{i} já vai estar pronta
        for slot in self.slots:
            chave_saida = f"S{slot.indice}"
            valores_entrada = [sinais.get(origem) for origem in slot.fontes]

            # Slot vazio, entrada indefinida ou porta com quantidade errada de entradas deixa o fio sem sinal válido
            if (
                slot.porta is None
                or any(v is None for v in valores_entrada)
                or not self._porta_compativel_com_slot(slot.porta, slot)
            ):
                sinais[chave_saida] = None
            else:
                sinais[chave_saida] = avaliar_porta(slot.porta, [int(v) for v in valores_entrada])

        return sinais

    def devolver_portas(self, inventario: dict[str, int]) -> None:
        """Devolve todas as peças encaixadas (e qualquer peça no cursor) ao inventário para não perder peças ao fechar"""
        if self._arrastando_porta is not None and self._arrasto_ativo:
            inventario[self._arrastando_porta] = inventario.get(self._arrastando_porta, 0) + 1
        self._limpar_arrasto()

        for slot in self.slots:
            if slot.porta is not None:
                inventario[slot.porta] = inventario.get(slot.porta, 0) + 1
                slot.porta = None

    def _limpar_arrasto(self) -> None:
        """Zera as variáveis de controle do arrasto"""
        self._arrastando_porta = None
        self._arrasto_origem = None
        self._arrasto_ativo = False

    def _cancelar_arrasto(self, inventario: dict[str, int]) -> None:
        """Se o jogador estava segurando uma peça, devolve para o lugar de onde ela saiu"""
        if self._arrastando_porta is None:
            return

        if self._arrasto_ativo:
            if self._arrasto_origem is not None and self._arrasto_origem[0] == "slot":
                indice_origem = self._arrasto_origem[1]
                assert indice_origem is not None
                if self.slots[indice_origem].porta is None:
                    self.slots[indice_origem].porta = self._arrastando_porta
                else:
                    inventario[self._arrastando_porta] = inventario.get(self._arrastando_porta, 0) + 1
            else:
                inventario[self._arrastando_porta] = inventario.get(self._arrastando_porta, 0) + 1

        self._limpar_arrasto()

    def _porta_compativel_com_slot(self, tipo: str, slot: SlotCircuito) -> bool:
        """Checa se a quantidade de entradas da porta bate com o slot (1 para NOT, 2 para o resto)"""
        qtd_entradas_porta = 1 if tipo == "NOT" else 2
        return qtd_entradas_porta == slot.qtd_entradas

    def _colocar_porta(self, tipo: str, inventario: dict[str, int]) -> None:
        """Encaixa qualquer porta do inventário no slot selecionado, deixando o teste validar se vai dar curto."""
        slot = self.slots[self.slot_selecionado]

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

    def _soltar_porta_arrastada(self, pos: tuple[int, int], inventario: dict[str, int]) -> None:
        """Decide o que acontece quando o jogador solta o botão do mouse depois de arrastar uma peça"""
        assert self._arrastando_porta is not None
        assert self._arrasto_origem is not None

        tipo = self._arrastando_porta
        origem_tipo, _ = self._arrasto_origem
        self._limpar_arrasto()

        # Vê se soltou em cima de algum slot
        slot_destino_idx: int | None = None
        for indice, rect in enumerate(self._rects_slots):
            if rect.collidepoint(pos):
                slot_destino_idx = indice
                break

        # Se soltou fora de qualquer slot, devolve a peça para o inventário (serve pra tirar do slot arrastando)
        if slot_destino_idx is None:
            inventario[tipo] = inventario.get(tipo, 0) + 1
            if origem_tipo == "slot":
                self.feedback = f"Porta {tipo} devolvida ao inventário."
                self.feedback_erro = False
            return

        slot_destino = self.slots[slot_destino_idx]
        self.slot_selecionado = slot_destino_idx

        # Se já tinha outra peça no slot de destino, devolve ela pro inventário antes de encaixar a nova
        if slot_destino.porta is not None:
            inventario[slot_destino.porta] = inventario.get(slot_destino.porta, 0) + 1

        slot_destino.porta = tipo
        self.feedback = f"Porta {tipo} encaixada no Slot {slot_destino.indice + 1}."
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
        """Valida o circuito ao energizar; se houver ligação errada ou saída 0, dispara o curto."""
        if any(slot.porta is None for slot in self.slots):
            self.feedback = "Preencha todos os slots antes de energizar o circuito."
            self.feedback_erro = True
            return False

        # Checa se o jogador colocou alguma porta com número de entradas diferente do slot
        for slot in self.slots:
            assert slot.porta is not None
            if not self._porta_compativel_com_slot(slot.porta, slot):
                self._disparar_curto(
                    f"Curto no Slot {slot.indice + 1}! Confira quantas entradas a porta {slot.porta} usa.",
                    "Eita, parece que deu curto... preciso tomar cuidado!",
                )
                return False

        sinais = self.calcular_sinais()
        saida_final = sinais.get(f"S{len(self.slots) - 1}")

        if saida_final != self.saida_esperada:
            self._disparar_curto(
                f"Curto! A saída deu {saida_final}.",
                "Eita, parece que deu curto... preciso tomar cuidado!",
            )
            return False

        self.feedback_erro = False
        return True

    def processar_evento(self, evento: pygame.event.Event, inventario: dict[str, int]) -> str | None:
        """Processa o mouse e o teclado no modal e retorna três coisas: 'RESOLVIDO', 'FECHAR' ou None."""
        # Durante o apagão do curto, só deixa fechar o modal pelo X ou TAB pra não travar o jogador
        if self._tempo_curto > 0.0:
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_TAB:
                return "FECHAR"
            if (
                evento.type == pygame.MOUSEBUTTONDOWN
                and evento.button == 1
                and self._rect_botao_fechar.collidepoint(evento.pos)
            ):
                return "FECHAR"
            return None

        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_TAB:
                return "FECHAR"

            # Se apertou alguma tecla no meio de um arrasto, devolve a peça antes pra não bugar o inventário
            self._cancelar_arrasto(inventario)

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

        if evento.type == pygame.MOUSEMOTION:
            self._pos_mouse = evento.pos
            # Só ativa o modo arrasto quando o mouse mexer um pouquinho (se não mexer, conta como clique rápido)
            if self._arrastando_porta is not None and not self._arrasto_ativo:
                dx = evento.pos[0] - self._arrasto_pos_inicial[0]
                dy = evento.pos[1] - self._arrasto_pos_inicial[1]
                if abs(dx) >= DISTANCIA_MINIMA_ARRASTO or abs(dy) >= DISTANCIA_MINIMA_ARRASTO:
                    self._arrasto_ativo = True
                    # Tira a peça do lugar original assim que começa a arrastar
                    if self._arrasto_origem is not None and self._arrasto_origem[0] == "slot":
                        idx_origem = self._arrasto_origem[1]
                        assert idx_origem is not None
                        self.slots[idx_origem].porta = None
                    else:
                        inventario[self._arrastando_porta] -= 1
            return None

        if evento.type == pygame.MOUSEBUTTONDOWN:
            pos = evento.pos
            self._pos_mouse = pos

            # Clique no botão X no canto superior direito fecha o modal
            if evento.button == 1 and self._rect_botao_fechar.collidepoint(pos):
                return "FECHAR"

            # Dos cliques em um slot: botão esquerdo seleciona (e prepara pra arrastar se tiver peça) e botão direito remove
            for indice, rect in enumerate(self._rects_slots):
                if rect.collidepoint(pos):
                    self.slot_selecionado = indice
                    if evento.button == 3:
                        self._remover_porta(indice, inventario)
                    elif evento.button == 1 and self.slots[indice].porta is not None:
                        self._arrastando_porta = self.slots[indice].porta
                        self._arrasto_origem = ("slot", indice)
                        self._arrasto_pos_inicial = pos
                        self._arrasto_ativo = False
                    return None

            if evento.button != 1:
                return None

            # Clique nos botões de portas do inventário (pode ser um clique rápido ou então arrastando)
            for tipo, rect in self._rects_botoes_portas.items():
                if rect.collidepoint(pos):
                    if inventario.get(tipo, 0) <= 0:
                        self.feedback = f"Sem porta {tipo} no inventário. Explore a sala para coletar."
                        self.feedback_erro = True
                        return None
                    self._arrastando_porta = tipo
                    self._arrasto_origem = ("inventario", None)
                    self._arrasto_pos_inicial = pos
                    self._arrasto_ativo = False
                    return None

            # Clique no botão TESTAR
            if self._rect_botao_testar.collidepoint(pos):
                if self._testar_circuito():
                    return "RESOLVIDO"
            return None

        if evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            if self._arrastando_porta is None:
                return None

            # Se estava arrastando mesmo, solta a peça onde o mouse estiver
            if self._arrasto_ativo:
                self._soltar_porta_arrastada(evento.pos, inventario)
                return None

            # Se foi só um clique rápido sem arrastar, a peça encaixa direto no slot selecionado (se veio do inventário)
            tipo = self._arrastando_porta
            origem = self._arrasto_origem
            self._limpar_arrasto()
            if origem is not None and origem[0] == "inventario":
                self._colocar_porta(tipo, inventario)
            return None

        return None

    def _meia_largura_visual_slot(self, indice: int) -> int:
        """Retorna a distância do centro até a borda real do sprite (ou do retângulo se estiver vazio)."""
        slot = self.slots[indice]
        if slot.porta is not None and slot.porta in self._icones_slot:
            return self._icones_slot[slot.porta].get_width() // 2
        return self._rects_slots[indice].width // 2

    def _ponto_origem_sinal(self, origem: str) -> tuple[int, int]:
        """Calcula a coordenada exata de onde sai o fio de uma entrada ou de um slot anterior"""
        if origem in self.pos_entradas:
            ex, ey = self.pos_entradas[origem]
            return (self._caixa.left + ex + 18, self._caixa.top + ey)

        # Saída intermediária (os S_i, tipo S_0 etc) parte da borda direita real do slot/sprite
        indice = int(origem[1:])
        rect_slot = self._rects_slots[indice]
        return (rect_slot.centerx + self._meia_largura_visual_slot(indice), rect_slot.centery)

    def _desenhar_fio(self, tela: pygame.Surface, inicio: tuple[int, int], fim: tuple[int, int], valor: int | None) -> None:
        """Desenha a conexão num estilo de circuito impresso (linha reta, curva em L ou em Z)"""
        cor = _cor_do_sinal(valor)
        x_meio = (inicio[0] + fim[0]) // 2
        pontos = [inicio, (x_meio, inicio[1]), (x_meio, fim[1]), fim]
        pygame.draw.lines(tela, cor, False, pontos, 3)

    def _desenhar_efeito_curto(self, tela: pygame.Surface) -> None:
        """Escurece o painel como se tivesse caído a energia e volta aos poucos até liberar de novo."""
        decorrido = DURACAO_CURTO - self._tempo_curto
        camada = pygame.Surface(self._caixa.size, pygame.SRCALPHA)

        if decorrido < 0.14:
            # Clarão rápido de faísca no instante do curto
            camada.fill((235, 95, 85, 115))
        elif self._tempo_curto > 0.35:
            # Painel apagado durante o reinício
            camada.fill((8, 10, 16, 205))
        else:
            # Volta suavemente à claridade normal
            alpha = int(205 * (self._tempo_curto / 0.35))
            camada.fill((8, 10, 16, alpha))

        tela.blit(camada, self._caixa.topleft)

        # Mensagem no centro enquanto o painel está apagado
        if decorrido >= 0.12 and self._tempo_curto > 0.18:
            surf_alerta = self._fonte_titulo.render("CURTO-CIRCUITO!", True, COR_SINAL_BAIXO)
            surf_sub = self._fonte_sub.render("Reiniciando painel...", True, COR_SECUNDARIA)
            tela.blit(surf_alerta, surf_alerta.get_rect(centerx=self._caixa.centerx, centery=self._caixa.centery - 14))
            tela.blit(surf_sub, surf_sub.get_rect(centerx=self._caixa.centerx, centery=self._caixa.centery + 18))

    def _desenhar_fala_jogador(self, tela: pygame.Surface) -> None:
        """Exibe a fala do personagem logo abaixo do modal sem cobrir os botões."""
        caixa_fala = pygame.Rect(0, 0, self.LARGURA_MODAL, 58)
        caixa_fala.centerx = LARGURA_TELA // 2
        caixa_fala.bottom = ALTURA_TELA - 8

        pygame.draw.rect(tela, (18, 20, 30), caixa_fala, border_radius=8)
        pygame.draw.rect(tela, COR_DESTAQUE, caixa_fala, 2, border_radius=8)

        x_texto = caixa_fala.left + 18
        if self._retrato_jogador is not None:
            moldura = pygame.Rect(caixa_fala.left + 12, caixa_fala.top + 6, 44, 46)
            pygame.draw.rect(tela, (32, 36, 52), moldura, border_radius=6)
            pygame.draw.rect(tela, COR_SECUNDARIA, moldura, 1, border_radius=6)
            tela.blit(self._retrato_jogador, self._retrato_jogador.get_rect(center=moldura.center))
            x_texto = moldura.right + 14

        surf_nome = self._fonte_dica.render("Estudante:", True, COR_DESTAQUE)
        surf_fala = self._fonte_sub.render(f'"{self._fala_atual}"', True, COR_TEXTO)
        tela.blit(surf_nome, (x_texto, caixa_fala.top + 8))
        tela.blit(surf_fala, (x_texto, caixa_fala.top + 28))

    def desenhar(self, tela: pygame.Surface, inventario: dict[str, int]) -> None:
        """Renderiza a parte visual: o overlay escuro, o esquema elétrico vivo e os controles do painel"""
        # essa daqui eu usei um esqueleto que a IA gerou pois não consegui fazer e com pesquisa em fórum também! Já revisei e aparenta estar certo.
        overlay = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
        overlay.fill((10, 10, 16, 200))
        tela.blit(overlay, (0, 0))

        # Moldura principal do modal
        pygame.draw.rect(tela, (26, 28, 40), self._caixa, border_radius=12)
        pygame.draw.rect(tela, COR_DESTAQUE, self._caixa, 2, border_radius=12)

        # Botão X no canto superior direito (fica mais claro quando o mouse passa em cima)
        mouse_pos = pygame.mouse.get_pos()
        cor_x = (225, 75, 85) if self._rect_botao_fechar.collidepoint(mouse_pos) else (165, 60, 70)
        pygame.draw.rect(tela, cor_x, self._rect_botao_fechar, border_radius=6)
        pygame.draw.rect(tela, COR_TEXTO, self._rect_botao_fechar, 2, border_radius=6)
        surf_x = self._fonte_botao.render("X", True, COR_TEXTO)
        tela.blit(surf_x, surf_x.get_rect(center=self._rect_botao_fechar.center))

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
        for indice, (slot, rect_slot) in enumerate(zip(self.slots, self._rects_slots)):
            x_entrada_slot = rect_slot.centerx - self._meia_largura_visual_slot(indice)
            for idx_ent, origem in enumerate(slot.fontes):
                p_inicio = self._ponto_origem_sinal(origem)
                if slot.qtd_entradas == 1:
                    p_fim = (x_entrada_slot, rect_slot.centery)
                else:
                    deslocamento = -11 if idx_ent == 0 else 11
                    p_fim = (x_entrada_slot, rect_slot.centery + deslocamento)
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
            selecionado = indice == self.slot_selecionado
            arrastando_aqui = (
                self._arrasto_ativo
                and self._arrastando_porta is not None
                and rect_slot.collidepoint(mouse_pos)
            )

            cor_borda = COR_DESTAQUE if (selecionado or arrastando_aqui) else COR_TEXTO
            espessura = 3 if arrastando_aqui else (2 if selecionado else 1)

            icone_slot = self._icones_slot.get(slot.porta) if slot.porta is not None else None

            if slot.porta is not None and icone_slot is not None:
                # Sem caixa de fundo: desenha o sprite direto sobre o circuito e só mostra borda se selecionado/arrastando
                tela.blit(icone_slot, icone_slot.get_rect(center=rect_slot.center))
                if selecionado or arrastando_aqui:
                    pygame.draw.rect(tela, cor_borda, rect_slot, espessura, border_radius=6)
            elif slot.porta is not None:
                # Fallback se o PNG da porta não existir
                pygame.draw.rect(tela, CORES_PORTAS_MODAL[slot.porta], rect_slot, border_radius=6)
                pygame.draw.rect(tela, cor_borda, rect_slot, max(2, espessura), border_radius=6)
                surf_nome = self._fonte_pino.render(slot.porta, True, (16, 18, 24))
                tela.blit(surf_nome, surf_nome.get_rect(center=rect_slot.center))
            else:
                # Slot vazio mantém a caixinha escura com "?" pro jogador saber onde soltar
                pygame.draw.rect(tela, (36, 40, 56), rect_slot, border_radius=6)
                pygame.draw.rect(tela, cor_borda, rect_slot, max(2, espessura), border_radius=6)
                surf_vazio = self._fonte_pino.render("?", True, COR_TEXTO)
                tela.blit(surf_vazio, surf_vazio.get_rect(center=rect_slot.center))

            # Legenda discreta abaixo do slot
            if slot.porta is not None:
                legenda = f"{slot.porta} ({slot.qtd_entradas} ent.)"
            else:
                legenda = "1 entrada" if slot.qtd_entradas == 1 else "2 entradas"
            surf_leg = self._fonte_dica.render(legenda, True, COR_SECUNDARIA)
            tela.blit(surf_leg, surf_leg.get_rect(centerx=rect_slot.centerx, top=rect_slot.bottom + 4))

            # Se não for o último slot e já tiver resultado, mostra o bit intermediário perto da saída
            if indice < len(self.slots) - 1:
                val_inter = sinais.get(f"S{indice}")
                if val_inter is not None:
                    x_bit = rect_slot.centerx + self._meia_largura_visual_slot(indice) + 6
                    surf_bit = self._fonte_dica.render(str(val_inter), True, _cor_do_sinal(val_inter))
                    tela.blit(surf_bit, (x_bit, rect_slot.centery - 22))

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

        # 7. Barra inferior: botões do inventário (fundo neutro escuro) + botão TESTAR
        for idx, tipo in enumerate(ORDEM_PORTAS, start=1):
            rect = self._rects_botoes_portas[tipo]
            qtd = inventario.get(tipo, 0)
            cor_btn = (38, 42, 58) if qtd > 0 else (28, 30, 42)
            cor_borda_btn = COR_TEXTO if qtd > 0 else (68, 72, 88)
            cor_txt = COR_TEXTO if qtd > 0 else (115, 120, 136)

            pygame.draw.rect(tela, cor_btn, rect, border_radius=6)
            pygame.draw.rect(tela, cor_borda_btn, rect, 2, border_radius=6)

            icone_btn = self._icones_botao.get(tipo) if qtd > 0 else self._icones_botao_apagado.get(tipo)
            if icone_btn is not None:
                tela.blit(icone_btn, icone_btn.get_rect(center=(rect.left + 28, rect.centery)))
                surf_topo = self._fonte_botao_menor.render(f"[{idx}] {tipo}", True, cor_txt)
                surf_qtd = self._fonte_botao_menor.render(f"x{qtd}", True, COR_DESTAQUE if qtd > 0 else cor_txt)
                tela.blit(surf_topo, surf_topo.get_rect(center=(rect.left + 90, rect.top + 14)))
                tela.blit(surf_qtd, surf_qtd.get_rect(center=(rect.left + 90, rect.top + 31)))
            else:
                surf_btn = self._fonte_botao.render(f"[{idx}] {tipo} ({qtd})", True, cor_txt)
                tela.blit(surf_btn, surf_btn.get_rect(center=rect.center))

        pygame.draw.rect(tela, COR_SINAL_ALTO, self._rect_botao_testar, border_radius=6)
        pygame.draw.rect(tela, COR_TEXTO, self._rect_botao_testar, 2, border_radius=6)
        surf_testar = self._fonte_botao.render("[ENTER] TESTAR", True, (16, 18, 24))
        tela.blit(surf_testar, surf_testar.get_rect(center=self._rect_botao_testar.center))

        # 8. Rodapé com atalhos
        controles = "[1-4] ou Clique/Arraste: encaixar  |  Arraste p/ fora ou Dir.: tirar  |  [X]/[TAB] Fechar"
        surf_ctrl = self._fonte_dica.render(controles, True, COR_SECUNDARIA)
        tela.blit(surf_ctrl, surf_ctrl.get_rect(centerx=self._caixa.centerx, bottom=self._caixa.bottom - 18))

        # 9. Efeito de apagão sobre o painel durante o curto (mantém o X clicável por cima)
        if self._tempo_curto > 0.0:
            self._desenhar_efeito_curto(tela)
            pygame.draw.rect(tela, cor_x, self._rect_botao_fechar, border_radius=6)
            pygame.draw.rect(tela, COR_TEXTO, self._rect_botao_fechar, 2, border_radius=6)
            tela.blit(surf_x, surf_x.get_rect(center=self._rect_botao_fechar.center))

        # 10. Caixa de fala do personagem abaixo do modal após um curto
        if self._tempo_fala > 0.0 and self._fala_atual:
            self._desenhar_fala_jogador(tela)

        # 11. Se estiver arrastando uma peça, desenha só o sprite seguindo o cursor (sem fundo)
        if self._arrasto_ativo and self._arrastando_porta is not None:
            icone_drag = self._icones_slot.get(self._arrastando_porta)
            if icone_drag is not None:
                tela.blit(icone_drag, icone_drag.get_rect(center=self._pos_mouse))
            else:
                rect_flutuante = pygame.Rect(0, 0, *self.TAMANHO_SLOT)
                rect_flutuante.center = self._pos_mouse
                pygame.draw.rect(tela, CORES_PORTAS_MODAL[self._arrastando_porta], rect_flutuante, border_radius=6)
                pygame.draw.rect(tela, COR_TEXTO, rect_flutuante, 2, border_radius=6)
                surf_drag = self._fonte_pino.render(self._arrastando_porta, True, (16, 18, 24))
                tela.blit(surf_drag, surf_drag.get_rect(center=rect_flutuante.center))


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
                SlotCircuito(indice=0, qtd_entradas=2, fontes=("A", "B"), pos_relativa=(365, 178)),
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
                SlotCircuito(indice=0, qtd_entradas=2, fontes=("A", "B"), pos_relativa=(275, 178)),
                SlotCircuito(indice=1, qtd_entradas=1, fontes=("S0",), pos_relativa=(465, 178)),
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
            SlotCircuito(indice=0, qtd_entradas=2, fontes=("A", "B"), pos_relativa=(255, 142)),
            SlotCircuito(indice=1, qtd_entradas=1, fontes=("C",), pos_relativa=(255, 232)),
            SlotCircuito(indice=2, qtd_entradas=2, fontes=("S0", "S1"), pos_relativa=(465, 186)),
        ],
        pos_saida=(645, 186),
        saida_esperada=1,
    )