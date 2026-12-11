from __future__ import annotations

import pygame

from src.cenas.cena_base import CenaBase, EstadoDoJogo

# Configurações da UI
from src.config import ALTURA_TELA, COR_DESTAQUE, COR_FUNDO, COR_SECUNDARIA, COR_TEXTO, LARGURA_TELA

# Importação das entidades para a construção do mapa
from src.entidades.bloco import Bloco
from src.entidades.jogador import Jogador
from src.entidades.objeto_jogo import ObjetoDeJogo

# Importação das mecânicas base
from src.sistemas.circuito_sd import CircuitoBooleano, criar_circuito_sd
from src.sistemas.colisao import checar_empurrar_horizontal, checar_empurrar_vertical
from src.sistemas.controles import teclado_baixo, teclado_cima, teclado_direita, teclado_esquerda

# Recursos para fonte/imagem da UI
from src.sistemas.recursos import carregar_fonte, carregar_imagem

# Definição das cores para o mapa (usadas nos itens, painéis e fallback se a imagem faltar)
CORES_PORTAS: dict[str, tuple[int, int, int]] = {
    "AND": (80, 170, 255),
    "OR": (90, 210, 130),
    "XOR": (235, 185, 70),
    "NOT": (230, 100, 110),
}

COR_PAREDE = (46, 50, 66)
COR_BANCADA = (72, 78, 98)
COR_MOVEL = (60, 66, 86)

COR_PAINEL_OFF = (195, 85, 85)
COR_PAINEL_ON = (75, 200, 120)

COR_METAL_ESCURO = (62, 68, 78)
COR_METAL_CLARO = (128, 136, 150)
COR_FENDA_CHAO = (18, 20, 26)
COR_LUZ_PORTAO_TRANCADO = (225, 65, 75)
COR_LUZ_PORTAO_LIBERADO = (75, 210, 125)

HUD_ALTURA = 48

# Recortes exatos dentro do arquivo assets/mapas/fase SD.png (4800x4800)
RECT_RECORTE_BARREIRA = pygame.Rect(648, 400, 248, 448)
RECT_RECORTE_SALA = pygame.Rect(624, 1048, 3752, 2416)

# Tamanho final da sala na tela mantendo a proporção do desenho (sem achatar)
LARGURA_MAPA = 820
ALTURA_MAPA = ALTURA_TELA - HUD_ALTURA  # 528
OFFSET_X_MAPA = (LARGURA_TELA - LARGURA_MAPA) // 2  # 102


# Criando as classes do jogo
## Portas lógicas
class ItemPorta(ObjetoDeJogo):
    """É a porta lógica que fica espalhada pelo chão do laboratório"""

    def __init__(self, pos_inicial: tuple[float, float], tipo: str) -> None:
        super().__init__(pos_inicial, 54, 40, "center")

        self.tipo: str = tipo
        self.coletado: bool = False

        # Busca o ícone real da porta em assets/operadores/ sem fundo
        caminho_arte = f"operadores/{tipo.lower()}.png"

        try:
            icone_cru = carregar_imagem(caminho_arte, None, recortar_borda=True)
            largura, altura = icone_cru.get_size()
            fator = min(54 / largura, 40 / altura)
            tamanho_final = (max(1, round(largura * fator)), max(1, round(altura * fator)))
            self.definir_sprite(caminho_arte, tamanho_final, recortar_borda=True)
        except FileNotFoundError:
            self._desenhar_placeholder()

    def _desenhar_placeholder(self) -> None:
        cor = CORES_PORTAS.get(self.tipo, COR_DESTAQUE)
        self._surface.fill(cor)
        pygame.draw.rect(self._surface, COR_TEXTO, self._surface.get_rect(), 2)
        fonte = carregar_fonte(15)
        texto = fonte.render(self.tipo, True, (10, 10, 14))
        self._surface.blit(texto, texto.get_rect(center=self._surface.get_rect().center))


## Os móveis (bancadas, armários, mesa etc) do laboratório de hardware
class MovelLab(Bloco):
    """Bloco sólido usado como hitbox dos móveis do mapa"""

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

    def __init__(
        self,
        pos_inicial: tuple[float, float],
        largura: float,
        altura: float,
        numero: int,
        sprite_barreira: pygame.Surface | None = None,
    ) -> None:
        super().__init__(pos_inicial, largura, altura, "topleft")
        self.numero: int = numero
        self.estado: str = "FECHADO"  # máquina de estados: "FECHADO", "ABRINDO", "ABERTO"
        self.abertura: float = 0.0  # 0 é fechado e 1 é totalmente aberto

        # Se veio o sprite recortado da arte, redimensiona pro tamanho exato do portão
        self._sprite_barreira: pygame.Surface | None = None
        if sprite_barreira is not None:
            self._sprite_barreira = pygame.transform.scale(sprite_barreira, (int(largura), int(altura)))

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

        # fenda no chão que aparece mesmo depois do portão abrir
        fenda = pygame.Rect(rect.centerx - 6, rect.top, 12, rect.height)
        pygame.draw.rect(tela, COR_FENDA_CHAO, fenda)
        pygame.draw.rect(tela, COR_METAL_ESCURO, fenda, 1)

        if self.estado == "ABERTO":
            return

        # altura que ainda está pra fora do chão durante a animação
        altura_visivel = max(2, int(rect.height * (1.0 - self.abertura)))

        # se tiver o sprite verde da arte, desenha só a parte que ainda não desceu
        if self._sprite_barreira is not None:
            area_visivel = pygame.Rect(0, 0, rect.width, altura_visivel)
            tela.blit(self._sprite_barreira, (rect.left, rect.bottom - altura_visivel), area_visivel)
            return

        # fallback desenhado no código caso o png não carregue
        barra = pygame.Rect(rect.left + 4, rect.bottom - altura_visivel, rect.width - 8, altura_visivel)
        pygame.draw.rect(tela, COR_METAL_ESCURO, barra, border_radius=2)
        pygame.draw.rect(tela, COR_METAL_CLARO, barra, 2, border_radius=2)

        cor_led = COR_LUZ_PORTAO_TRANCADO if self.estado == "FECHADO" else COR_LUZ_PORTAO_LIBERADO
        pygame.draw.circle(tela, cor_led, (barra.centerx, barra.top + 6), 4)


## Classe do painel onde fica o circuito
class PainelCircuito(Bloco):
    """É o painel que fica montado na bancada, ao lado do seu respectivo portão"""

    def __init__(self, pos_inicial: tuple[float, float], numero: int, titulo: str) -> None:
        super().__init__(pos_inicial, 24, 30, "topleft")

        self.numero: int = numero
        self.titulo: str = titulo
        self.resolvido: bool = False

    def jogador_perto(self, jogador: Jogador) -> bool:
        return self.retangulo().inflate(21, 21).colliderect(jogador.retangulo())


# Criando a cena
class CenaSD(CenaBase):
    """Fase 2 (Zeros e Uns): é o laboratório de Hardware com 3 portões e 3 paineis a serem consertados, para a soltura de Stefan"""

    def __init__(self, estado: EstadoDoJogo) -> None:
        super().__init__(estado)
        self._fonte_hud = carregar_fonte(24)
        self._fonte_label = carregar_fonte(15)
        self._fonte_aviso = carregar_fonte(26)

        # A fase funciona com base em uma máquina de estados.
        # Enquanto o boneco está andando, ele está no modo "EXPLORANDO",
        # Quando ele entra em um terminal ou algo do tipo, ele vai para o "PAINEL"
        self.modo: str = "EXPLORANDO"
        self.painel_ativo: PainelCircuito | None = None
        # Guarda a instância do puzzle booleano atualmente aberto no modal
        self.circuito_ativo: CircuitoBooleano | None = None
        self.mensagem_feedback: str = "Colete as portas lógicas e conserte os 3 painéis com [E] para liberar Stefan."

        # Mantém apenas as 4 portas usadas nos circuitos para não poluir o HUD
        self.inventario: dict[str, int] = {"AND": 0, "OR": 0, "XOR": 0, "NOT": 0}

        # Carrega o mapa e a barreira recortando do png de 4800x4800
        self._fundo_mapa: pygame.Surface | None = None
        self._sprite_barreira: pygame.Surface | None = None
        self._carregar_arte_mapa()

        # Coordenadas alinhadas com a imagem assets/mapas/fase SD.png escalada em (102, 48)
        self._topo_piso = 180
        self._y_portao = 282
        self._altura_passagem = 70
        self._y_bancada_baixo = self._y_portao + self._altura_passagem  # 352
        self._base_piso = 462

        # X inicial de cada uma das 3 fileiras de bancadas no desenho
        self._colunas_x = [315, 455, 596]

        # Jogador nasce subindo pelo corredor da entrada (embaixo à esquerda)
        vel_caminhar = self.estado.atributos_jogador["velocidade_andar"]
        vel_pulo = self.estado.atributos_jogador["velocidade_pulo"]
        self.jogador = Jogador((202, 515), 29, 46, "center", vel_caminhar, vel_pulo)
        self.jogador.definir_sprite("sprites/personagens/player_v1.png", (29, 46), recortar_borda=True)

        # Stefan começa preso no fundo do laboratório e troca de sprite quando os 3 painéis abrem
        self.stefan = ObjetoDeJogo((815, 295), 48, 72, "center")
        if not self._aplicar_sprite_stefan("sprites/personagens/stefan_preso.png"):
            self._aplicar_sprite_stefan("sprites/personagens/Stefan.png")

        self.paredes: list[Bloco] = self.criar_paredes()
        self.moveis: list[MovelLab] = self._cria_moveis()
        self.portoes: list[Portao] = self._cria_portao()
        self.paineis: list[PainelCircuito] = self._criar_painel()
        self.itens: list[ItemPorta] = self._criar_itens()

    def _aplicar_sprite_stefan(self, caminho: str, altura_alvo: int = 72) -> bool:
        """Carrega o sprite do Stefan sem borda transparente mantendo a proporção do desenho."""
        try:
            img_crua = carregar_imagem(caminho, None, recortar_borda=True)
        except FileNotFoundError:
            return False

        largura, altura = img_crua.get_size()
        largura_final = max(1, round(altura_alvo * (largura / altura)))
        self.stefan._comprimento = largura
        self.stefan._altura = altura_alvo
        self.stefan.definir_sprite(caminho, (largura_final, altura_alvo), recortar_borda=True)
        return True

    def _carregar_arte_mapa(self) -> None:
        """Recorta a sala e o sprite da barreira verde de dentro do fase SD.png."""
        try:
            folha = carregar_imagem("mapas/fase SD.png")
            sala_crua = folha.subsurface(RECT_RECORTE_SALA)
            self._fundo_mapa = pygame.transform.scale(sala_crua, (LARGURA_MAPA, ALTURA_MAPA))
            self._sprite_barreira = folha.subsurface(RECT_RECORTE_BARREIRA).copy()
        except FileNotFoundError:
            self._fundo_mapa = None
            self._sprite_barreira = None

    def criar_paredes(self) -> list[Bloco]:
        # Contorno da sala e dos dois corredores inferiores (entrada à esquerda e saída à direita)
        lista = [
            # Parede de cima (cobre a parede cinza até a linha marrom do chão)
            ((OFFSET_X_MAPA, HUD_ALTURA), LARGURA_MAPA, self._topo_piso - HUD_ALTURA),
            # Parede esquerda e direita da sala
            ((OFFSET_X_MAPA, self._topo_piso), 10, self._base_piso - self._topo_piso),
            ((OFFSET_X_MAPA + LARGURA_MAPA - 10, self._topo_piso), 10, self._base_piso - self._topo_piso),
            # Parede de baixo dividida em 3 partes pra deixar os dois corredores abertos
            ((OFFSET_X_MAPA, self._base_piso), 62, 14),
            ((240, self._base_piso), 538, 14),
            ((856, self._base_piso), 66, 14),
            # Laterais e fundo do corredor da esquerda (entrada)
            ((154, self._base_piso), 10, ALTURA_TELA - self._base_piso),
            ((240, self._base_piso), 10, ALTURA_TELA - self._base_piso),
            ((154, ALTURA_TELA - 10), 96, 10),
            # Laterais e fundo do corredor da direita
            ((770, self._base_piso), 10, ALTURA_TELA - self._base_piso),
            ((856, self._base_piso), 10, ALTURA_TELA - self._base_piso),
            ((770, ALTURA_TELA - 10), 96, 10),
        ]
        paredes: list[Bloco] = []
        for pos, largura, altura in lista:
            bloco = Bloco(pos, largura, altura, "topleft")
            bloco.fill_surface(COR_PAREDE)
            paredes.append(bloco)
        return paredes

    def _cria_moveis(self) -> list[MovelLab]:
        altura_bancada_cima = self._y_portao - self._topo_piso
        altura_bancada_baixo = self._base_piso - self._y_bancada_baixo

        moveis: list[MovelLab] = [
            # Mesa do professor no canto esquerdo
            MovelLab((158, self._topo_piso), 58, altura_bancada_cima, COR_MOVEL, "Mesa"),
            # Armário horizontal no canto superior direito
            MovelLab((744, self._topo_piso), 152, 36, COR_MOVEL, "Armário"),
            # Armário vertical na parede direita
            MovelLab((882, 238), 30, 140, COR_MOVEL, "Armário"),
        ]

        # 3 fileiras com 2 bancadas cada (82 de largura cobre a mesa e as cadeiras mas não travar a parte ali dos corredores)
        for coluna_x in self._colunas_x:
            moveis.append(MovelLab((coluna_x, self._topo_piso), 82, altura_bancada_cima, COR_BANCADA, "Bancada"))
            moveis.append(MovelLab((coluna_x, self._y_bancada_baixo), 82, altura_bancada_baixo, COR_BANCADA, "Bancada"))
        return moveis

    def _cria_portao(self) -> list[Portao]:
        largura_portao = 38
        portoes: list[Portao] = []
        for index, coluna_x in enumerate(self._colunas_x, start=1):
            # Centraliza a barreira verde no meio da bancada, fechando o corredor horizontal
            portao_x = coluna_x + 8
            portoes.append(
                Portao(
                    (portao_x, self._y_portao),
                    largura_portao,
                    self._altura_passagem,
                    index,
                    self._sprite_barreira,
                )
            )
        return portoes

    def _criar_painel(self) -> list[PainelCircuito]:
        titulo_circuitos = [
            "1º Circuito",
            "2º Circuito",
            "3º Circuito",
        ]
        paineis: list[PainelCircuito] = []
        for index, (coluna_x, titulo) in enumerate(zip(self._colunas_x, titulo_circuitos), start=1):
            # Painel fica preso no canto da bancada de cima, logo acima da barreira
            paineis.append(PainelCircuito((coluna_x + 4, self._y_portao - 32), index, titulo))
        return paineis

    def _criar_itens(self) -> list[ItemPorta]:
        # Peças distribuídas por zona para garantir solução progressiva dos 3 circuitos sem travar
        return [
            # Primeira área (OR é a porta que resolve esse circuito 1)
            ItemPorta((255, 325), "NOT"),
            ItemPorta((265, 225), "OR"),
            ItemPorta((276, 412), "AND"),
            ItemPorta((140, 250), "XOR"),
            # Segunda área (XOR e a NOT são as portas que resolvem esse segundo circuito)
            ItemPorta((426, 215), "XOR"),
            ItemPorta((426, 317), "NOT"),
            ItemPorta((426, 418), "NOT"),
            # Terceira área (NOT, XOR e OR resolvem o teceiro circuito)
            ItemPorta((566, 205), "NOT"),
            ItemPorta((566, 278), "XOR"),
            ItemPorta((566, 425), "OR"),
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
            # Troca o sprite do Stefan assim que o 3º portão é liberado
            self._aplicar_sprite_stefan("sprites/personagens/Stefan.png", altura_alvo=60)
            self.mensagem_feedback = "Portão 3 aberto e Stefan liberto! Vá até ele e aperte [E]"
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

            if evento.type != pygame.KEYDOWN:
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

        if self.modo == "PAINEL" and self.circuito_ativo is not None:
            self.circuito_ativo.atualizar(dt)
            return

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
            tela.blit(self._fundo_mapa, (OFFSET_X_MAPA, HUD_ALTURA))
        else:
            for parede in self.paredes:
                tela.blit(parede.get_surface(), parede.retangulo())

            for movel in self.moveis:
                rect = movel.retangulo()
                tela.blit(movel.get_surface(), rect)
                pygame.draw.rect(tela, (110, 118, 140), rect, 2)
                if movel.label:
                    surf_rotulo = self._fonte_label.render(movel.label, True, COR_SECUNDARIA)
                    tela.blit(surf_rotulo, surf_rotulo.get_rect(center=rect.center))

        # Portões desenhados por cima do piso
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

        inv_str = "  ".join(f"{porta}: {qtd}" for porta, qtd in self.inventario.items())
        texto_inv = self._fonte_hud.render(f"Portas:  {inv_str}", True, COR_TEXTO)
        tela.blit(texto_inv, texto_inv.get_rect(right=LARGURA_TELA - 20, centery=24))

        texto_msg = self._fonte_hud.render(self.mensagem_feedback, True, COR_SECUNDARIA)
        tela.blit(texto_msg, texto_msg.get_rect(centerx=LARGURA_TELA // 2, bottom=ALTURA_TELA - 26))

    def _desenhar_dica_interacao(self, tela: pygame.Surface) -> None:
        if self.modo != "EXPLORANDO":
            return

        dica: str | None = None
        painel = self._perto_de_painel()
        if painel is not None and not painel.resolvido:
            dica = f"[E] Abrir {painel.titulo}"
        elif self._paineis_resolvidos() == len(self.paineis) and self._perto_de_stefan():
            dica = "[E] Falar com Stefan e avançar!"

        if dica is not None:
            surf = self._fonte_aviso.render(dica, True, COR_DESTAQUE)
            rect = surf.get_rect(centerx=LARGURA_TELA // 2, top=HUD_ALTURA + 16)
            fundo = rect.inflate(20, 10)
            pygame.draw.rect(tela, (16, 17, 24), fundo, border_radius=6)
            pygame.draw.rect(tela, COR_DESTAQUE, fundo, 1, border_radius=6)
            tela.blit(surf, rect)