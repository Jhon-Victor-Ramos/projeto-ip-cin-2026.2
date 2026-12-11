import pygame

from fase1 import fase_1, afinidades

from caixa_dialogos import (
    criar_dialogo,
    desenhar_dialogo,
    processar_evento
)

pygame.init()

largura = 1280
altura = 720

cor = (0, 0, 0)

tela = pygame.display.set_mode((largura, altura))
pygame.display.set_caption("FASE 1 - CAD")

relogio = pygame.time.Clock()

estado = criar_dialogo(fase_1, afinidades)

rodando = True

while rodando:

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:

            rodando = False

        elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:

            rodando = False

        else:

            processar_evento(evento, estado)

    if estado["concluido"]:

        print("Fase 1 concluída!")
        print(f'Próxima fase: {estado["proxima_fase"]}')
        rodando = False

    tela.fill(cor)

    desenhar_dialogo(tela, estado)

    pygame.display.flip()

    relogio.tick(60)

pygame.quit()
