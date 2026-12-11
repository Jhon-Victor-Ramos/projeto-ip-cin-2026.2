import pygame

from src.sistemas.fase1 import fase_1, afinidades

from src.cenas.cena_base import CenaBase, EstadoDoJogo

from src.sistemas.caixa_dialogos import *

class CenaCAD(CenaBase):

    def __init__(self, estado):
        super().__init__(estado)

        self.estado_cad = criar_dialogo(fase_1, afinidades)

    def processar_eventos(self, eventos_lista:list[pygame.event.Event]):

        for eventos in eventos_lista:

            if not self.estado_cad["concluido"]:

                if eventos.type == pygame.KEYDOWN:

                    if eventos.key == pygame.K_SPACE:

                        avancar_dialogo(self.estado_cad)

                elif eventos.type == pygame.MOUSEBUTTONDOWN:

                    if eventos.button == 1:

                        opcoes = obter_opcoes(self.estado_cad)

                        if len(opcoes) > 0:

                            botoes = criar_botoes(opcoes)

                            for i in range(len(botoes)):

                                if botoes[i].collidepoint(eventos.pos):

                                    escolher_opcao(self.estado_cad, opcoes[i])

                        elif caixa.collidepoint(eventos.pos):

                            avancar_dialogo(self.estado_cad)

    def atualizar(self, dt):
        return super().atualizar(dt)

    def desenhar(self, tela):
    
        desenho(tela, self.estado_cad)
        cena = obter_cena(self.estado_cad)

        pygame.draw.rect(
            tela, cor_caixa, caixa,
            width=0, border_radius=10
        )

        pygame.draw.rect(
            tela, cor_borda, caixa2,
            width=3, border_radius=10
        )

        pygame.draw.rect(
            tela, cor_caixa2, caixa3,
            width=0, border_radius=10
        )

        pygame.draw.rect(
            tela, cor_borda, caixa3,
            width=3, border_radius=10
        )

        if len(cena["falas"]) > 0:

            fala = cena["falas"][self.estado_cad["indice"]]

            personagem = fala["personagem"]
            texto = fala["texto"]

            if fala.get("tamanho") == "pequeno":

                fonte = self.estado_cad["fonte_pequena"]

            else:

                fonte = self.estado_cad["fonte"]

        else:

            personagem = "Aluno"
            texto = "O que devo fazer?"
            fonte = self.estado_cad["fonte"]

        nome = self.estado_cad["fonte_nome"].render(
            personagem, True, cor_texto
        )

        posicao_nome = nome.get_rect(center=caixa3.center)

        tela.blit(nome, posicao_nome)

        linhas = quebrar_texto(texto, fonte, 904)

        y = 515 // 1.25

        for linha in linhas:

            texto_renderizado = fonte.render(
                linha, True, cor_texto
            )

            tela.blit(texto_renderizado, (75 // 1.25, y))

            y += fonte.get_linesize()

        if self.estado_cad["concluido"]:

            instrucao = "Fase concluída!"
            self.proxima_cena = 'sd'

        elif obter_opcoes(self.estado_cad):

            instrucao = "Selecione uma opção"

        else:

            instrucao = "Pressione ESPAÇO para continuar"

        aviso = self.estado_cad["fonte_pequena"].render(
            instrucao, True, cor_texto
        )

        tela.blit(
            aviso,
            (1205 - aviso.get_width(), 645)
        )

        desenhar_opcoes(tela, self.estado_cad)
        desenhar_afinidade(tela, self.estado_cad)