from __future__ import annotations

import pygame

from src.cenas.cena_base import CenaBase, EstadoDoJogo
from src.config import (
    ALTURA_TELA,
    COR_DESTAQUE,
    COR_FUNDO,
    COR_SECUNDARIA,
    COR_TEXTO,
    LARGURA_TELA,
)
from src.entidades.bloco import Bloco
from src.entidades.jogador import Jogador
from src.entidades.objeto_jogo import ObjetoDeJogo
from src.sistemas.colisao import checar_empurrar_horizontal, checar_empurrar_vertical
from src.sistemas.controles import (
    teclado_baixo,
    teclado_cima,
    teclado_direita,
    teclado_esquerda,
)
from src.sistemas.recursos import carregar_fonte

CORES_PORTAS: dict[str, tuple[int, int, int]] = {
    "AND": (80, 170, 255),
    "OR": (90, 210, 130),
    "XOR": (235, 185, 70),
    "NOT": (230, 100, 110),
}

COR_PAREDE = (52, 56, 74)
COR_BANCADA = (74, 78, 98)
COR_BARREIRA = (220, 75, 85)
COR_PAINEL_OFF = (195, 85, 85)
COR_PAINEL_ON = (75, 200, 120)
COR_PAINEL_BLOQUEADO = (95, 100, 115)


class ItemPorta(ObjetoDeJogo):
    """Porta lógica coletável espalhada no chão do laboratório."""

    def __init__(self, pos_inicial: tuple[float, float], tipo: str) -> None:
        super().__init__(pos_inicial, 48, 30, "center")
        self.tipo: str = tipo
        self.coletado: bool = False

        # Tenta carregar a pixel art da equipe; se ainda não existir, desenha um bloco legível
        caminho_arte = f"sprites/itens/porta_{tipo.lower()}.png"
        try:
            self.definir_sprite(caminho_arte, (48, 30))
        except FileNotFoundError:
            self._desenhar_placeholder()

    def _desenhar_placeholder(self) -> None:
        cor = CORES_PORTAS.get(self.tipo, COR_DESTAQUE)
        self._surface.fill(cor)
        pygame.draw.rect(self._surface, COR_TEXTO, self._surface.get_rect(), 2)
        fonte = carregar_fonte(20)
        texto = fonte.render(self.tipo, True, (20, 20, 28))
        self._surface.blit(texto, texto.get_rect(center=self._surface.get_rect().center))


class PainelCircuito(Bloco):
    """Painel eletrônico sólido com área de interação ao redor."""

    def __init__(self, pos_inicial: tuple[float, float], numero: int, titulo: str) -> None:
        super().__init__(pos_inicial, 64, 42, "topleft")
        self.numero: int = numero
        self.titulo: str = titulo
        self.resolvido: bool = False

    def jogador_proximo(self, jogador: Jogador) -> bool:
        # Expande a hitbox em 36px para permitir interagir encostado sem entrar no bloco
        return self.retangulo().inflate(36, 36).colliderect(jogador.retangulo())


class CenaSD(CenaBase):
    """Fase 2 — SD (Uns e Zeros): coletar portas lógicas e resolver 3 circuitos até Stefan."""

    def __init__(self, estado: EstadoDoJogo) -> None:
        super().__init__(estado)
        self._fonte_hud = carregar_fonte(24)
        self._fonte_titulo = carregar_fonte(40)
        self._fonte_aviso = carregar_fonte(26)

        self.modo: str = "EXPLORANDO"  # "EXPLORANDO" | "PAINEL"
        self.painel_ativo: PainelCircuito | None = None
        self.mensagem_feedback: str = "Colete as portas lógicas e conserte os 3 painéis com [E]."

        # Inventário de portas coletadas pelo jogador
        self.inventario: dict[str, int] = {"AND": 0, "OR": 0, "XOR": 0, "NOT": 0}

        # Jogador reaproveitando a velocidade compartilhada no EstadoDoJogo
        vel_andar = self.estado.atributos_jogador["velocidade_andar"]
        vel_pulo = self.estado.atributos_jogador["velocidade_pulo"]
        self.jogador = Jogador((90, 310), 40, 48, "center", vel_andar, vel_pulo)
        self.jogador.definir_sprite("sprites/personagens/player_v1.png", (40, 48))

        # Stefan preso na sala à direita
        self.stefan = ObjetoDeJogo(
            (925, 290),
            44,
            56,
            "center",
            caminho_sprite="sprites/personagens/Stefan.png",
        )

        self.paredes: list[Bloco] = self._criar_paredes()
        self.bancadas: list[Bloco] = self._criar_bancadas()
        self.barreira_stefan = Bloco((840, 220), 16, 140, "topleft")
        self.barreira_stefan.fill_surface(COR_BARREIRA)

        self.paineis: list[PainelCircuito] = [
            PainelCircuito((180, 68), 1, "Circuito 1: Aquecimento"),
            PainelCircuito((520, 68), 2, "Circuito 2: Inversão"),
            PainelCircuito((650, 514), 3, "Circuito 3: Circuito Completo"),
        ]

        # 7 portas distribuídas pela sala (garante solução dos 3 circuitos sem risco de travar)
        self.itens: list[ItemPorta] = [
            ItemPorta((150, 155), "OR"),
            ItemPorta((350, 125), "AND"),
            ItemPorta((350, 295), "XOR"),
            ItemPorta((150, 480), "NOT"),
            ItemPorta((475, 490), "XOR"),
            ItemPorta((690, 150), "NOT"),
            ItemPorta((720, 390), "OR"),
        ]

    def _criar_paredes(self) -> list[Bloco]:
        # Faixa superior (y=0..48) reservada para o HUD
        specs = [
            ((0, 48), LARGURA_TELA, 20),       # parede topo
            ((0, ALTURA_TELA - 20), LARGURA_TELA, 20),  # parede base
            ((0, 48), 20, ALTURA_TELA - 48),   # parede esquerda
            ((LARGURA_TELA - 20, 48), 20, ALTURA_TELA - 48),  # parede direita
            ((840, 200), 164, 20),             # teto da cela do Stefan
            ((840, 360), 164, 20),             # piso da cela do Stefan
        ]
        paredes: list[Bloco] = []
        for pos, largura, altura in specs:
            bloco = Bloco(pos, largura, altura, "topleft")
            bloco.fill_surface(COR_PAREDE)
            paredes.append(bloco)
        return paredes

    def _criar_bancadas(self) -> list[Bloco]:
        specs = [
            ((260, 170), 180, 28),
            ((260, 410), 180, 28),
            ((580, 240), 28, 160),
        ]
        bancadas: list[Bloco] = []
        for pos, largura, altura in specs:
            bloco = Bloco(pos, largura, altura, "topleft")
            bloco.fill_surface(COR_BANCADA)
            bancadas.append(bloco)
        return bancadas

    def _paineis_resolvidos(self) -> int:
        return sum(1 for painel in self.paineis if painel.resolvido)

    def _painel_liberado(self, painel: PainelCircuito) -> bool:
        # Libera na ordem 1 -> 2 -> 3 para manter progressão e evitar falta de peças
        return painel.numero <= self._paineis_resolvidos() + 1

    def _blocos_colisiveis(self) -> list[Bloco]:
        blocos: list[Bloco] = [*self.paredes, *self.bancadas, *self.paineis]
        if self._paineis_resolvidos() < len(self.paineis):
            blocos.append(self.barreira_stefan)
        return blocos

    def _painel_proximo(self) -> PainelCircuito | None:
        for painel in self.paineis:
            if painel.jogador_proximo(self.jogador):
                return painel
        return None

    def _perto_do_stefan(self) -> bool:
        return self.stefan.retangulo().inflate(50, 50).colliderect(self.jogador.retangulo())

    def _concluir_fase(self) -> None:
        if "SD" not in self.estado.fases_concluidas:
            self.estado.fases_concluidas.append("SD")
        if "Stefan" not in self.estado.professores_resgatados:
            self.estado.professores_resgatados.append("Stefan")
        self.proxima_cena = "md"

    def processar_eventos(self, eventos: list[pygame.event.Event]) -> None:
        for evento in eventos:
            if evento.type != pygame.KEYDOWN:
                continue

            if self.modo == "PAINEL":
                if evento.key == pygame.K_TAB:
                    self.modo = "EXPLORANDO"
                    self.painel_ativo = None
                elif evento.key == pygame.K_RETURN and self.painel_ativo is not None:
                    # Atalho provisório de hoje para validar o fluxo até o circuito entrar amanhã
                    self.painel_ativo.resolvido = True
                    self.mensagem_feedback = f"{self.painel_ativo.titulo} energizado!"
                    if self._paineis_resolvidos() == len(self.paineis):
                        self.mensagem_feedback = "Todos os circuitos prontos! Fale com Stefan [E]."
                    self.modo = "EXPLORANDO"
                    self.painel_ativo = None
                continue

            if evento.key == pygame.K_e:
                painel = self._painel_proximo()
                if painel is not None:
                    if painel.resolvido:
                        self.mensagem_feedback = f"Painel {painel.numero} já está funcionando."
                    elif not self._painel_liberado(painel):
                        self.mensagem_feedback = f"Resolva o Painel {painel.numero - 1} primeiro."
                    else:
                        self.painel_ativo = painel
                        self.modo = "PAINEL"
                elif self._paineis_resolvidos() == len(self.paineis) and self._perto_do_stefan():
                    self._concluir_fase()

    def atualizar(self, dt: float) -> None:
        if self.modo != "EXPLORANDO":
            return

        teclas = pygame.key.get_pressed()
        vel_x = 0.0
        vel_y = 0.0

        if teclado_esquerda(teclas):
            vel_x = -self.jogador._velocidade_andar
        elif teclado_direita(teclas):
            vel_x = self.jogador._velocidade_andar

        if teclado_cima(teclas):
            vel_y = -self.jogador._velocidade_andar
        elif teclado_baixo(teclas):
            vel_y = self.jogador._velocidade_andar

        # Normaliza diagonal para o jogador não correr mais rápido andando inclinado
        if vel_x != 0 and vel_y != 0:
            vel_x *= 0.7071
            vel_y *= 0.7071

        self.jogador._velocidade_horizontal = vel_x
        self.jogador._velocidade_vertical = vel_y

        blocos = self._blocos_colisiveis()

        # Colisão separada por eixo, exatamente como colisao.py espera
        self.jogador.mover_horizontal()
        checar_empurrar_horizontal(self.jogador, blocos)

        self.jogador.mover_vertical()
        checar_empurrar_vertical(self.jogador, blocos, tem_gravidade=False)

        # Coleta automática ao encostar na porta lógica
        for item in self.itens:
            if not item.coletado and item.checar_colisao(self.jogador.retangulo()):
                item.coletado = True
                self.inventario[item.tipo] += 1
                self.mensagem_feedback = f"Coletou porta {item.tipo}!"

    def desenhar(self, tela: pygame.Surface) -> None:
        tela.fill(COR_FUNDO)

        # Paredes, bancadas e barreira da cela
        for bloco in (*self.paredes, *self.bancadas):
            tela.blit(bloco.get_surface(), bloco.retangulo())

        if self._paineis_resolvidos() < len(self.paineis):
            tela.blit(self.barreira_stefan.get_surface(), self.barreira_stefan.retangulo())

        # Painéis eletrônicos
        for painel in self.paineis:
            if painel.resolvido:
                cor = COR_PAINEL_ON
            elif self._painel_liberado(painel):
                cor = COR_PAINEL_OFF
            else:
                cor = COR_PAINEL_BLOQUEADO

            rect = painel.retangulo()
            pygame.draw.rect(tela, cor, rect, border_radius=4)
            pygame.draw.rect(tela, COR_TEXTO, rect, 2, border_radius=4)
            rotulo = self._fonte_hud.render(f"P{painel.numero}", True, (18, 18, 24))
            tela.blit(rotulo, rotulo.get_rect(center=rect.center))

        # Portas lógicas ainda no chão
        for item in self.itens:
            if not item.coletado:
                tela.blit(item.get_surface(), item.retangulo())

        # Stefan e jogador
        tela.blit(self.stefan.get_surface(), self.stefan.retangulo())
        tela.blit(self.jogador.get_surface(), self.jogador.retangulo())

        self._desenhar_hud(tela)
        self._desenhar_dica_interacao(tela)

        if self.modo == "PAINEL" and self.painel_ativo is not None:
            self._desenhar_modal_painel(tela)

    def _desenhar_hud(self, tela: pygame.Surface) -> None:
        pygame.draw.rect(tela, (16, 17, 24), (0, 0, LARGURA_TELA, 48))

        texto_progresso = self._fonte_hud.render(
            f"SD — Circuitos: {self._paineis_resolvidos()}/3",
            True,
            COR_DESTAQUE,
        )
        tela.blit(texto_progresso, (20, 14))

        inv_str = "   ".join(f"{porta}: {qtd}" for porta, qtd in self.inventario.items())
        texto_inv = self._fonte_hud.render(f"Portas:  {inv_str}", True, COR_TEXTO)
        tela.blit(texto_inv, texto_inv.get_rect(right=LARGURA_TELA - 20, centery=24))

        # Faixa discreta de feedback no rodapé
        texto_msg = self._fonte_hud.render(self.mensagem_feedback, True, COR_SECUNDARIA)
        tela.blit(texto_msg, texto_msg.get_rect(centerx=LARGURA_TELA // 2, bottom=ALTURA_TELA - 24))

    def _desenhar_dica_interacao(self, tela: pygame.Surface) -> None:
        if self.modo != "EXPLORANDO":
            return

        dica: str | None = None
        painel = self._painel_proximo()
        if painel is not None and not painel.resolvido:
            dica = f"[E] Abrir {painel.titulo}"
        elif self._paineis_resolvidos() == len(self.paineis) and self._perto_do_stefan():
            dica = "[E] Libertar Stefan!"

        if dica is not None:
            surf = self._fonte_aviso.render(dica, True, COR_DESTAQUE)
            rect = surf.get_rect(centerx=LARGURA_TELA // 2, top=78)
            fundo = rect.inflate(20, 10)
            pygame.draw.rect(tela, (16, 17, 24), fundo, border_radius=6)
            pygame.draw.rect(tela, COR_DESTAQUE, fundo, 1, border_radius=6)
            tela.blit(surf, rect)

    def _desenhar_modal_painel(self, tela: pygame.Surface) -> None:
        overlay = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
        overlay.fill((10, 10, 16, 195))
        tela.blit(overlay, (0, 0))

        caixa = pygame.Rect(0, 0, 740, 400)
        caixa.center = (LARGURA_TELA // 2, ALTURA_TELA // 2)
        pygame.draw.rect(tela, (28, 30, 42), caixa, border_radius=10)
        pygame.draw.rect(tela, COR_DESTAQUE, caixa, 2, border_radius=10)

        assert self.painel_ativo is not None
        titulo = self._fonte_titulo.render(self.painel_ativo.titulo, True, COR_DESTAQUE)
        tela.blit(titulo, titulo.get_rect(centerx=caixa.centerx, top=caixa.top + 32))

        aviso = self._fonte_aviso.render(
            "Interface do circuito entra aqui no próximo commit.",
            True,
            COR_TEXTO,
        )
        tela.blit(aviso, aviso.get_rect(center=caixa.center))

        controles = self._fonte_hud.render(
            "[ENTER] Testar painel resolvido   |   [TAB] Voltar para a sala",
            True,
            COR_SECUNDARIA,
        )
        tela.blit(controles, controles.get_rect(centerx=caixa.centerx, bottom=caixa.bottom - 28))