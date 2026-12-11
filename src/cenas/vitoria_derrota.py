import pygame

from src.entidades.bloco import Bloco
from src.entidades.jogador import Jogador
from src.entidades.objeto_jogo import ObjetoDeJogo
from src.cenas.cena_base import CenaBase, EstadoDoJogo
from src.sistemas.recursos import carregar_fonte, carregar_imagem
from src.config import *

class CenaDER(CenaBase):

    def __init__(self, estado:EstadoDoJogo):
        super().__init__(estado)
        self._fundo = carregar_imagem('mapas/derrota.jpg', (LARGURA_TELA, ALTURA_TELA))
        self._highlight:int = 0

    def processar_eventos(self, eventos:list[pygame.event.Event]):

        for evento in eventos:

            if pygame.rect.Rect((740, 440), (220, 65)).collidepoint(pygame.mouse.get_pos()):

                self._highlight = 1

            elif pygame.rect.Rect((740, 360), (220, 65)).collidepoint(pygame.mouse.get_pos()):

                self._highlight = -1

            else:

                self._highlight = 0

            if evento.type == pygame.MOUSEBUTTONDOWN:

                if pygame.rect.Rect((740, 440), (220, 65)).collidepoint(pygame.mouse.get_pos()):
                    self.estado.sair = True
                elif pygame.rect.Rect((740, 360), (220, 65)).collidepoint(pygame.mouse.get_pos()):
                    self.proxima_cena = 'inicio'

    def atualizar(self, dt):

        pass

    def desenhar(self, tela:pygame.Surface):

        tela.blit(self._fundo, self._fundo.get_rect(topleft = (0,0)))

        fonte = carregar_fonte(60)
        fonte_menor = carregar_fonte(40)

        mensagem_vitoria = fonte.render("Você perdeu... Navin o derrotou :<", True, "#0051FF")

        tela.blit(mensagem_vitoria, mensagem_vitoria.get_rect(center = (512, 100)))

        sair = fonte_menor.render("SAIR", True, "#FFFFFF")

        if self._highlight == 1:

            pygame.draw.rect(tela, "#FF53FC", pygame.rect.Rect((735, 435), (230, 75)))

        pygame.draw.rect(tela, "#F3281D", pygame.rect.Rect((740, 440), (220, 65)))
        inicio = fonte_menor.render("INÍCIO", True, "#FFFFFF")
        tela.blit(sair, sair.get_rect(center = (850, 472)))

        if self._highlight == -1:

            pygame.draw.rect(tela, "#FF53FC", pygame.rect.Rect((735, 355), (230, 75)))

        pygame.draw.rect(tela, "#F3281D", pygame.rect.Rect((740, 360), (220, 65)))
        tela.blit(inicio, inicio.get_rect(center = (850, 392)))

class CenaVIT(CenaBase):

    def __init__(self, estado:EstadoDoJogo):
        super().__init__(estado)
        self._fundo = carregar_imagem('mapas/vitoria.jpeg', (LARGURA_TELA, ALTURA_TELA))
        self._highlight:int = 0

    def processar_eventos(self, eventos:list[pygame.event.Event]):

        for evento in eventos:

            if pygame.rect.Rect((740, 440), (220, 65)).collidepoint(pygame.mouse.get_pos()):

                self._highlight = 1

            elif pygame.rect.Rect((740, 360), (220, 65)).collidepoint(pygame.mouse.get_pos()):

                self._highlight = -1

            else:

                self._highlight = 0

            if evento.type == pygame.MOUSEBUTTONDOWN:

                if pygame.rect.Rect((740, 440), (220, 65)).collidepoint(pygame.mouse.get_pos()):
                    self.estado.sair = True
                elif pygame.rect.Rect((740, 360), (220, 65)).collidepoint(pygame.mouse.get_pos()):
                    self.proxima_cena = 'inicio'

    def atualizar(self, dt):

        pass

    def desenhar(self, tela:pygame.Surface):

        tela.blit(self._fundo, self._fundo.get_rect(topleft = (0,0)))

        fonte = carregar_fonte(60)
        fonte_menor = carregar_fonte(40)

        mensagem_vitoria = fonte.render("Você venceu! Navin foi derrotado :D", True, "#0051FF")

        tela.blit(mensagem_vitoria, mensagem_vitoria.get_rect(center = (512, 100)))

        sair = fonte_menor.render("SAIR", True, "#FFFFFF")

        if self._highlight == 1:

            pygame.draw.rect(tela, "#FF53FC", pygame.rect.Rect((735, 435), (230, 75)))

        pygame.draw.rect(tela, "#F3281D", pygame.rect.Rect((740, 440), (220, 65)))
        inicio = fonte_menor.render("INÍCIO", True, "#FFFFFF")
        tela.blit(sair, sair.get_rect(center = (850, 472)))

        if self._highlight == -1:

            pygame.draw.rect(tela, "#FF53FC", pygame.rect.Rect((735, 355), (230, 75)))

        pygame.draw.rect(tela, "#F3281D", pygame.rect.Rect((740, 360), (220, 65)))
        tela.blit(inicio, inicio.get_rect(center = (850, 392)))