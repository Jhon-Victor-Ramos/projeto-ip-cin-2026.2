from __future__ import annotations

import pygame

from src.cenas.cena_base import CenaBase, EstadoDoJogo

# Configurações da UI
from src.config import ALTURA_TELA, COR_DESTAQUE, COR_FUNDO, COR_SECUNDARIA, COR_TEXTO, LARGURA_TELA

# Importação das entidades para a construção do mapa (por enquanto, mapa está sendo feito de maneira improvisada. quando tiver a arte, adiciono certinho)
from src.entidades.bloco import Bloco
from src.entidades.jogador import Jogador
from src.entidades.objeto_jogo import ObjetoDeJogo

# Importação das mecânicas base
from src.sistemas.circuito_sd import CircuitoBooleano, criar_circuito_sd
from src.sistemas.colisao import checar_empurrar_horizontal, checar_empurrar_vertical
from src.sistemas.controles import teclado_baixo, teclado_cima, teclado_direita, teclado_esquerda

# Recursos para fonte/imagem da UI
from src.sistemas.recursos import carregar_fonte, carregar_imagem

# Definição das cores para o mapa
CORES_PORTAS: dict[str, tuple[int, int, int]] = {
    "AND": (80, 170, 255),
    "OR": (90, 210, 130),
    "XOR": (235, 185, 70),
    "NOT": (230, 100, 110),
}

COR_PAREDE = (46, 50, 66)
COR_BANCADA = (72, 78, 98)
COR_MOVEL = (60, 66, 86)
COR_TV = (34, 42, 58)
COR_PORTA_ENTRADA = (110, 165, 220)

COR_PAINEL_OFF = (195, 85, 85)
COR_PAINEL_ON = (75, 200, 120)

COR_METAL_ESCURO = (62, 68, 78)
COR_METAL_CLARO = (128, 136, 150)
COR_FENDA_CHAO = (18, 20, 26)
COR_LUZ_PORTAO_TRANCADO = (225, 65, 75)
COR_LUZ_PORTAO_LIBERADO = (75, 210, 125)

HUD_ALTURA = 48
ESPESSURA_PAREDE = 20


# Criando as classes do jogo
## Portas lógicas
class ItemPorta(ObjetoDeJogo):
    """É a porta lógica que serão espalhadas pelo chão do laboratório"""

    def __init__(self, pos_inicial: tuple[float, float], tipo: str) -> None:
        super().__init__(pos_inicial, 48, 30, "center")  # construtor

        self.tipo: str = tipo
        self.coletado: bool = False

        # pegar a imagem das portas lógicas de forma automática
        caminho_arte = f"sprites/itens/porta_{tipo.lower()}.png"

        # tenta pegar a imagem e exibir, mas se n tiver cria uma imagem sólida
        try:
            self.definir_sprite(caminho_arte, (48, 30))
        except FileNotFoundError:
            self._desenhar_placeholder()

    def _desenhar_placeholder(self) -> None:
        cor = CORES_PORTAS.get(self.tipo, COR_DESTAQUE)
        self._surface.fill(cor)
        pygame.draw.rect(self._surface, COR_TEXTO, self._surface.get_rect(), 2)
        fonte = carregar_fonte(18)
        texto = fonte.render(self.tipo, True, (10, 10, 14))
        self._surface.blit(texto, texto.get_rect(center=self._surface.get_rect().center))


## Os móveis (bancadas, armários, a TV etc) do laboratório de hardware
class MovelLab(Bloco):
    """Bloco sólido (pode colocar um rótulo ou não) para prototipar o mapa da fase"""

    def __init__(
        self,
        pos_inicial: tuple[float, float],
        comprimento: float,
        altura: float,
        cor: tuple[int, int, int],
        label: str = "",
    ) -> None:
        super().__init__(pos_inicial, comprimento, altura, "topleft")

        self.cor = cor
        self.label = label
        self.fill_surface(cor)


## Criando os portões que estão prendendo Stefan
class Portao(Bloco):
    """Barreira que retrai quando seu circuito é consertado."""

    TEMPO_ABERTURA_PORTAO = 0.45  # menos de meio segundo

    def __init__(self, pos_inicial: tuple[float, float], largura: float, altura: float, numero: int) -> None:
        super().__init__(pos_inicial, largura, altura, "topleft")
        self.numero: int = numero
        self.estado: str = "FECHADO"  # máquina de estados: "FECHADO", "ABRINDO", "ABERTO"
        self.abertura: float = 0.0  # 0 é fechado e 1 é totalmente aberto

    @property
    def bloqueando(self) -> bool:
        return self.estado != "ABERTO"

    def iniciar_abertura(self) -> None:
        if self.estado == "FECHADO":
            self.estado = "ABRINDO"

    def atualizar(self, dt: float) -> None:
        if self.estado != "ABRINDO":
            return

        self.abertura = min(1.0, self.abertura + dt / self.TEMPO_ABERTURA_PORTAO)
        if self.abertura >= 1.0:
            self.estado = "ABERTO"

    def desenhar(self, tela: pygame.Surface) -> None:
        rect = self.retangulo()

        # fenda no chão que aparece mesmo depois do retângulo abrir
        fenda = pygame.Rect(rect.centerx - 8, rect.top, 16, rect.height)
        pygame.draw.rect(tela, COR_FENDA_CHAO, fenda)
        pygame.draw.rect(tela, COR_METAL_ESCURO, fenda, 2)

        if self.estado == "ABERTO":
            return

        # portão encolhendo para dentro do piso
        altura_visivel = max(4, int(rect.height * (1.0 - self.abertura)))
        barra = pygame.Rect(rect.left + 4, rect.bottom - altura_visivel, rect.width - 8, altura_visivel)

        pygame.draw.rect(tela, COR_METAL_ESCURO, barra, border_radius=2)
        pygame.draw.rect(tela, COR_METAL_CLARO, barra, 2, border_radius=2)

        # Tracejado que fica em cima do portão que bloqueia Stefan
        espaco_entre_tracejados = 24
        for y in range(barra.top + 4, barra.bottom - 6, espaco_entre_tracejados):
            y_fim = min(y + espaco_entre_tracejados - 4, barra.bottom - 4)
            pygame.draw.line(tela, COR_METAL_CLARO, (barra.left + 4, y), (barra.right - 4, y_fim), 2)
            pygame.draw.line(tela, COR_METAL_CLARO, (barra.right - 4, y), (barra.left + 4, y_fim), 2)

        # Cor tipo um LED para indicar que o portão está travado
        cor_led = COR_LUZ_PORTAO_TRANCADO if self.estado == "FECHADO" else COR_LUZ_PORTAO_LIBERADO
        pygame.draw.circle(tela, cor_led, (barra.centerx, barra.top + 6), 4)


## Classe do painel onde fica o circuito
class PainelCircuito(Bloco):
    """É o painel que fica montado na bancada, ele fica ao lado do seu respectivo portão"""

    def __init__(self, pos_inicial: tuple[float, float], numero: int, titulo: str) -> None:
        super().__init__(pos_inicial, 28, 44, "topleft")

        self.numero: int = numero
        self.titulo: str = titulo
        self.resolvido: bool = False

    def jogador_perto(self, jogador: Jogador) -> bool:
        return self.retangulo().inflate(36, 36).colliderect(jogador.retangulo())


# Criando a cena
class CenaSD(CenaBase):
    """Fase 2 (Zeros e Uns): é o laboratório de Hardware com 3 portões e 3 paineis a serem consertados, para a soltura de Stefan"""

    def __init__(self, estado: EstadoDoJogo) -> None:
        super().__init__(estado)
        self._fonte_hud = carregar_fonte(24)
        self._fonte_label = carregar_fonte(16)
        self._fonte_aviso = carregar_fonte(26)

        # A fase funciona com base em uma máquina de estados.
        # Enquanto o boneco está andando, ele está no modo "EXPLORANDO",
        # Quando ele entra em um terminal ou algo do tipo, ele vai para o "PAINEL"
        self.modo: str = "EXPLORANDO"
        self.painel_ativo: PainelCircuito | None = None
        # Guarda a instância do puzzle booleano atualmente aberto no modal
        self.circuito_ativo: CircuitoBooleano | None = None
        self.mostrar_hitboxes: bool = False
        self.mensagem_feedback: str = "Colete as portas lógicas e conserte os 3 painéis com [E] para liberar Stefan."

        # Mantém apenas as 4 portas usadas nos circuitos para não poluir o HUD
        self.inventario: dict[str, int] = {"AND": 0, "OR": 0, "XOR": 0, "NOT": 0}

        self._fundo_mapa: pygame.Surface | None = None

        # Tenta carregar a imagem do mapa. Caso não tenha, carrega o mapa pré-montado
        try:
            self._fundo_mapa = carregar_imagem("mapas/lab_sd.png", (LARGURA_TELA, ALTURA_TELA - HUD_ALTURA))
        except FileNotFoundError:
            self._fundo_mapa = None

        # Área útil do laboratório (é o que fica abaixo do HUD)
        self._topo_sala = HUD_ALTURA + ESPESSURA_PAREDE
        self._base_sala = ALTURA_TELA - ESPESSURA_PAREDE
        altura_util = self._base_sala - self._topo_sala

        altura_passagem = 120
        altura_bancada = (altura_util - altura_passagem) // 2
        self._y_portao = self._topo_sala + altura_bancada
        self._y_bancada_baixo = self._y_portao + altura_passagem
        self._altura_bancada_baixo = self._base_sala - self._y_bancada_baixo

        # Posição das 3 fileiras de bancadas E dos portões (vou dividir o laboratório em 4 áreas)
        self._colunas_x = [295, 520, 745]
        self._largura_bancada = 68

        # Jogador viria andando pelo mapa e entraria na porta no canto inferior esquerdo
        vel_caminhar = self.estado.atributos_jogador["velocidade_andar"]
        vel_pulo = self.estado.atributos_jogador["velocidade_pulo"]
        self.jogador = Jogador((170, self._base_sala - 44), 40, 48, "center", vel_caminhar, vel_pulo)
        self.jogador.definir_sprite("sprites/personagens/player_v1.png", (40, 48))

        # Stefan no fundo do laboratório (é a última "área" dessa cena)
        self.stefan = ObjetoDeJogo(
            (LARGURA_TELA - 105, self._y_portao + altura_passagem // 2 - 20),
            44,
            56,
            "center",
            caminho_sprite="sprites/personagens/Stefan.png",
        )

        # Indicador da porta na parte inferior esquerda
        self.marcador_porta = pygame.Rect(125, self._base_sala, 90, ESPESSURA_PAREDE)

        self.paredes: list[Bloco] = self.criar_paredes()
        self.moveis: list[MovelLab] = self._cria_moveis(altura_bancada)
        self.portoes: list[Portao] = self._cria_portao(altura_passagem)
        self.paineis: list[PainelCircuito] = self._criar_painel()
        self.itens: list[ItemPorta] = self._criar_itens()

    def criar_paredes(self) -> list[Bloco]:
        lista = [
            ((0, HUD_ALTURA), LARGURA_TELA, ESPESSURA_PAREDE),
            ((0, self._base_sala), LARGURA_TELA, ESPESSURA_PAREDE),
            ((0, HUD_ALTURA), ESPESSURA_PAREDE, ALTURA_TELA - HUD_ALTURA),
            ((LARGURA_TELA - ESPESSURA_PAREDE, HUD_ALTURA), ESPESSURA_PAREDE, ALTURA_TELA - HUD_ALTURA),
        ]
        paredes: list[Bloco] = []
        for pos, largura, altura in lista:
            bloco = Bloco(pos, largura, altura, "topleft")
            bloco.fill_surface(COR_PAREDE)
            paredes.append(bloco)
        return paredes

    def _cria_moveis(self, altura_bancada: int) -> list[MovelLab]:
        moveis: list[MovelLab] = [
            # A TV do lab
            MovelLab((ESPESSURA_PAREDE, self._y_portao - 10), 16, 140, COR_TV, "TV"),
            # A mesa do professor no topo esquerdo da sala
            MovelLab((145, self._topo_sala + 14), 48, 138, COR_MOVEL, "Mesa"),
            # O armário lá de trás da sala
            MovelLab((LARGURA_TELA - ESPESSURA_PAREDE - 46, self._base_sala - 148), 46, 148, COR_MOVEL, "Armário"),
        ]

        # 3 fileiras com 2 bancadas (superior e inferior)
        for coluna_x in self._colunas_x:
            moveis.append(MovelLab((coluna_x, self._topo_sala), self._largura_bancada, altura_bancada, COR_BANCADA, "Bancada"))
            moveis.append(MovelLab((coluna_x, self._y_bancada_baixo), self._largura_bancada, self._altura_bancada_baixo, COR_BANCADA, "Bancada"))
        return moveis

    def _cria_portao(self, altura_passagem: int) -> list[Portao]:
        largura_portao = 32
        portoes: list[Portao] = []
        for index, coluna_x in enumerate(self._colunas_x, start=1):
            portao_x = coluna_x + (self._largura_bancada - largura_portao) // 2
            portoes.append(Portao((portao_x, self._y_portao), largura_portao, altura_passagem, index))
        return portoes

    def _criar_painel(self) -> list[PainelCircuito]:
        titulo_circuitos = [
            "1º Circuito",
            "2º Circuito",
            "3º Circuito",
        ]
        paineis: list[PainelCircuito] = []
        for index, (coluna_x, titulo) in enumerate(zip(self._colunas_x, titulo_circuitos), start=1):
            # Painel fica colado na lateral esquerda da bancada de cima
            paineis.append(PainelCircuito((coluna_x - 28, self._y_portao - 52), index, titulo))
        return paineis

    def _criar_itens(self) -> list[ItemPorta]:
        # Peças "adaptadas" por zona para garantir uma solução mais progressiva dos 3 circuitos sem travar
        return [
            # Primeira área (OR resolve o Circuito 1 e tem uma porta AND, que mais serve de peça extra/teste mesmo)
            ItemPorta((82, self._topo_sala + 64), "OR"),
            ItemPorta((235, self._base_sala - 115), "AND"),
            # Segunda área (XOR + NOT resolvem o Circuito 2)
            ItemPorta((440, self._topo_sala + 72), "XOR"),
            ItemPorta((440, self._base_sala - 72), "NOT"),
            # Terceira área (NOT + XOR + OR resolvem o Circuito 3)
            ItemPorta((665, self._topo_sala + 72), "NOT"),
            ItemPorta((665, self._y_portao + 60), "XOR"),
            ItemPorta((665, self._base_sala - 72), "OR"),
        ]

    def _paineis_resolvidos(self) -> int:
        return sum(1 for painel in self.paineis if painel.resolvido)

    def _blocos_colisoes(self) -> list[Bloco]:
        portoes_ativos = [portao for portao in self.portoes if portao.bloqueando]
        return [*self.paredes, *self.moveis, *self.paineis, *portoes_ativos]

    def _perto_de_painel(self) -> PainelCircuito | None:
        for painel in self.paineis:
            if painel.jogador_perto(self.jogador):
                return painel
        return None

    def _perto_de_stefan(self) -> bool:
        return self.stefan.retangulo().inflate(50, 50).colliderect(self.jogador.retangulo())

    def _abrir_painel(self, painel: PainelCircuito) -> None:
        """Entra no estado PAINEL, já instanciando o circuito booleano correspondente."""
        self.painel_ativo = painel
        self.circuito_ativo = criar_circuito_sd(painel.numero)
        self.modo = "PAINEL"

    def _fechar_painel_cancelado(self) -> None:
        """Fecha o modal sem resolver, devolvendo ao inventário qualquer porta encaixada."""
        if self.circuito_ativo is not None:
            self.circuito_ativo.devolver_portas(self.inventario)
        self.modo = "EXPLORANDO"
        self.painel_ativo = None
        self.circuito_ativo = None

    def _resolver_painel_ativo(self) -> None:
        """Consome as portas usadas no circuito, marca o painel como resolvido e recolhe o portão."""
        if self.painel_ativo is None:
            return

        self.painel_ativo.resolvido = True
        portao = self.portoes[self.painel_ativo.numero - 1]
        portao.iniciar_abertura()

        if self._paineis_resolvidos() == len(self.paineis):
            self.mensagem_feedback = "Portão 3 aberto! Vá até Stefan e aperte [E]"
        else:
            self.mensagem_feedback = f"Portão {portao.numero} recolhido! Vá para o próximo corredor"

        self.modo = "EXPLORANDO"
        self.painel_ativo = None
        self.circuito_ativo = None

    def _concluir_fase(self) -> None:
        if "SD" not in self.estado.fases_concluidas:
            self.estado.fases_concluidas.append("SD")
        if "Stefan" not in self.estado.professores_resgatados:
            self.estado.professores_resgatados.append("Stefan")
        self.proxima_cena = "md"

    def processar_eventos(self, eventos: list[pygame.event.Event]) -> None:
        for evento in eventos:
            # Se o modal do circuito estiver aberto, ele não deixa o jogo reagir aos comandos do jogador, fica só no modal mesmo
            if self.modo == "PAINEL" and self.circuito_ativo is not None:
                resultado = self.circuito_ativo.processar_evento(evento, self.inventario)
                if resultado == "RESOLVIDO":
                    self._resolver_painel_ativo()
                elif resultado == "FECHAR":
                    self._fechar_painel_cancelado()
                continue

            if evento.type == pygame.MOUSEBUTTONDOWN and self.mostrar_hitboxes:
                print(f"[DEBUG SD] clique em: {evento.pos}")

            if evento.type != pygame.KEYDOWN:
                continue

            if evento.key == pygame.K_F1:
                self.mostrar_hitboxes = not self.mostrar_hitboxes
                continue

            if evento.key == pygame.K_e:
                painel = self._perto_de_painel()
                if painel is not None:
                    if painel.resolvido:
                        self.mensagem_feedback = f"Portão {painel.numero} já foi destravado."
                    else:
                        self._abrir_painel(painel)
                elif self._paineis_resolvidos() == len(self.paineis) and self._perto_de_stefan():
                    self._concluir_fase()

    def atualizar(self, dt: float) -> None:
        # Animação dos portões sendo recolhidos
        for portao in self.portoes:
            portao.atualizar(dt)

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

        if vel_x != 0 and vel_y != 0:
            vel_x *= 0.7071
            vel_y *= 0.7071

        self.jogador._velocidade_horizontal = vel_x
        self.jogador._velocidade_vertical = vel_y

        blocos = self._blocos_colisoes()

        self.jogador.mover_horizontal()
        checar_empurrar_horizontal(self.jogador, blocos)

        self.jogador.mover_vertical()
        checar_empurrar_vertical(self.jogador, blocos, tem_gravidade=False)

        for item in self.itens:
            if not item.coletado and item.checar_colisao(self.jogador.retangulo()):
                item.coletado = True
                self.inventario[item.tipo] += 1
                self.mensagem_feedback = f"Coletou porta {item.tipo}!"

    def desenhar(self, tela: pygame.Surface) -> None:
        tela.fill(COR_FUNDO)

        if self._fundo_mapa is not None:
            tela.blit(self._fundo_mapa, (0, HUD_ALTURA))
        else:
            for parede in self.paredes:
                tela.blit(parede.get_surface(), parede.retangulo())

            # Marca visual da porta de entrada no rodapé esquerdo
            pygame.draw.rect(tela, COR_PORTA_ENTRADA, self.marcador_porta)
            rotulo_porta = self._fonte_label.render("PORTA", True, (18, 20, 26))
            tela.blit(rotulo_porta, rotulo_porta.get_rect(center=self.marcador_porta.center))

            for movel in self.moveis:
                rect = movel.retangulo()
                tela.blit(movel.get_surface(), rect)
                pygame.draw.rect(tela, (110, 118, 140), rect, 2)
                if movel.label:
                    surf_rotulo = self._fonte_label.render(movel.label, True, COR_SECUNDARIA)
                    tela.blit(surf_rotulo, surf_rotulo.get_rect(center=rect.center))

        # Portões metálicos retráteis (sempre desenhados acima do piso)
        for portao in self.portoes:
            portao.desenhar(tela)

        # Painéis eletrônicos nas bancadas
        for painel in self.paineis:
            cor = COR_PAINEL_ON if painel.resolvido else COR_PAINEL_OFF
            rect = painel.retangulo()
            pygame.draw.rect(tela, cor, rect, border_radius=4)
            pygame.draw.rect(tela, COR_TEXTO, rect, 2, border_radius=4)
            rotulo = self._fonte_label.render(f"P{painel.numero}", True, (18, 18, 24))
            tela.blit(rotulo, rotulo.get_rect(center=rect.center))

        # As portas lógicas coletáveis
        for item in self.itens:
            if not item.coletado:
                tela.blit(item.get_surface(), item.retangulo())

        # Stefan e o jogador
        tela.blit(self.stefan.get_surface(), self.stefan.retangulo())
        tela.blit(self.jogador.get_surface(), self.jogador.retangulo())

        if self.mostrar_hitboxes:
            for bloco in self._blocos_colisoes():
                pygame.draw.rect(tela, (255, 60, 60), bloco.retangulo(), 1)
            pygame.draw.rect(tela, (60, 255, 120), self.jogador.retangulo(), 1)

        self._desenhar_hud(tela)
        self._desenhar_dica_interacao(tela)

        # Quando um painel está aberto, delega toda a interface do circuito para o CircuitoBooleano
        if self.modo == "PAINEL" and self.circuito_ativo is not None:
            self.circuito_ativo.desenhar(tela, self.inventario)

    def _desenhar_hud(self, tela: pygame.Surface) -> None:
        pygame.draw.rect(tela, (16, 17, 24), (0, 0, LARGURA_TELA, HUD_ALTURA))
        # Para mostrar ao usuário quantos portões faltam e quantos ele já fez
        texto_progresso = self._fonte_hud.render(
            f"SD — Portões: {self._paineis_resolvidos()}/3",
            True,
            COR_DESTAQUE,
        )
        tela.blit(texto_progresso, (20, 14))

        inv_str = "   ".join(f"{porta}: {qtd}" for porta, qtd in self.inventario.items())
        texto_inv = self._fonte_hud.render(f"Portas:  {inv_str}", True, COR_TEXTO)
        tela.blit(texto_inv, texto_inv.get_rect(right=LARGURA_TELA - 20, centery=24))

        texto_msg = self._fonte_hud.render(self.mensagem_feedback, True, COR_SECUNDARIA)
        tela.blit(texto_msg, texto_msg.get_rect(centerx=LARGURA_TELA // 2, bottom=ALTURA_TELA - 24))

    def _desenhar_dica_interacao(self, tela: pygame.Surface) -> None:
        if self.modo != "EXPLORANDO":
            return

        dica: str | None = None
        painel = self._perto_de_painel()
        if painel is not None and not painel.resolvido:
            dica = f"[E] Abrir {painel.titulo}"
        elif self._paineis_resolvidos() == len(self.paineis) and self._perto_de_stefan():
            dica = "[E] Libertar Stefan!"

        if dica is not None:
            surf = self._fonte_aviso.render(dica, True, COR_DESTAQUE)
            rect = surf.get_rect(centerx=LARGURA_TELA // 2, top=HUD_ALTURA + 28)
            fundo = rect.inflate(20, 10)
            pygame.draw.rect(tela, (16, 17, 24), fundo, border_radius=6)
            pygame.draw.rect(tela, COR_DESTAQUE, fundo, 1, border_radius=6)
            tela.blit(surf, rect)