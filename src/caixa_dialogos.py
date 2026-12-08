import pygame

largura = 1280
altura = 720

roxinho = (255, 0, 255)
magenta = (220, 0, 230)

cor_caixa = (102, 0, 0)
cor_caixa2 = (139, 0, 0)
cor_borda = (255, 255, 255)
cor_texto = (255, 255, 255)

caixa = pygame.Rect(40, 480, 1200, 200)
caixa2 = pygame.Rect(40, 480, 1200, 200)
caixa3 = pygame.Rect(120, 410, 300, 80)


def criar_dialogo(cenas, afinidades):

    estado = {
        "cenas": cenas,
        "afinidades": afinidades.copy(),
        "dialogo_atual": "introducao",
        "indice": 0,
        "concluido": False,
        "proxima_fase": 0,
        "fonte": pygame.font.SysFont("arial", 30),
        "fonte_nome": pygame.font.SysFont("arial", 32),
        "fonte_pequena": pygame.font.SysFont("arial", 22),
        "fonte_opcao": pygame.font.SysFont("arial", 24)
    }

    return estado


def obter_cena(estado):

    return estado["cenas"][estado["dialogo_atual"]]


def mudar_dialogo(estado, proximo):

    estado["dialogo_atual"] = proximo
    estado["indice"] = 0


def obter_opcoes(estado):

    cena = obter_cena(estado)

    if "opcoes" in cena:
        if estado["indice"] >= len(cena["falas"]) - 1:
            return cena["opcoes"]

    return []


def avancar_dialogo(estado):

    cena = obter_cena(estado)

    if not estado["concluido"] and not obter_opcoes(estado):

        if estado["indice"] < len(cena["falas"]) - 1:

            estado["indice"] += 1

        elif "fim" in cena:

            estado["concluido"] = True
            estado["proxima_fase"] = cena["proxima_fase"]

        elif "proximo" in cena:

            mudar_dialogo(estado, cena["proximo"])


def escolher_opcao(estado, opcao):

    personagem = opcao["alvo_afinidade"]
    pontos = opcao["afinidade"]

    estado["afinidades"][personagem] += pontos

    if estado["afinidades"][personagem] > 100:

        estado["afinidades"][personagem] = 100

    elif estado["afinidades"][personagem] < 0:

        estado["afinidades"][personagem] = 0

    mudar_dialogo(estado, opcao["proximo"])


def quebrar_texto(texto, fonte, limite):

    palavras = texto.split()
    linhas = []
    linha = ""

    for palavra in palavras:

        teste = (linha + " " + palavra).strip()

        if fonte.size(teste)[0] <= limite:

            linha = teste

        else:

            if linha != "":
                linhas.append(linha)

            linha = palavra

    if linha != "":
        linhas.append(linha)

    return linhas


def criar_botoes(opcoes):

    botoes = []

    for i in range(len(opcoes)):

        y = 333 - (len(opcoes) - 1 - i) * 68

        botao = pygame.Rect(240, y, 800, 54)

        botoes.append(botao)

    return botoes


def desenhar_opcoes(tela, estado):

    opcoes = obter_opcoes(estado)
    botoes = criar_botoes(opcoes)

    mouse = pygame.mouse.get_pos()

    for i in range(len(opcoes)):

        botao = botoes[i]

        if botao.collidepoint(mouse):

            cor_botao = (85, 30, 110)

        else:

            cor_botao = cor_caixa2

        pygame.draw.rect(
            tela, cor_botao, botao,
            width=0, border_radius=10
        )

        pygame.draw.rect(
            tela, cor_borda, botao,
            width=2, border_radius=10
        )

        texto = estado["fonte_opcao"].render(
            opcoes[i]["texto"], True, cor_texto
        )

        posicao = texto.get_rect(center=botao.center)

        tela.blit(texto, posicao)


def desenhar_afinidade(tela, estado):

    y = 20

    for personagem in estado["afinidades"]:

        pontos = estado["afinidades"][personagem]

        texto = estado["fonte_pequena"].render(
            f"Afinidade - {personagem}: {pontos}/100",
            True,
            cor_texto
        )

        tela.blit(texto, (40, y))

        y += 35


def desenhar_dialogo(tela, estado):

    cena = obter_cena(estado)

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

        fala = cena["falas"][estado["indice"]]

        personagem = fala["personagem"]
        texto = fala["texto"]

        if fala.get("tamanho") == "pequeno":

            fonte = estado["fonte_pequena"]

        else:

            fonte = estado["fonte"]

    else:

        personagem = "Aluno"
        texto = "O que devo fazer?"
        fonte = estado["fonte"]

    nome = estado["fonte_nome"].render(
        personagem, True, cor_texto
    )

    posicao_nome = nome.get_rect(center=caixa3.center)

    tela.blit(nome, posicao_nome)

    linhas = quebrar_texto(texto, fonte, 1130)

    y = 515

    for linha in linhas:

        texto_renderizado = fonte.render(
            linha, True, cor_texto
        )

        tela.blit(texto_renderizado, (75, y))

        y += fonte.get_linesize()

    if estado["concluido"]:

        instrucao = "Fase concluída!"

    elif obter_opcoes(estado):

        instrucao = "Selecione uma opção"

    else:

        instrucao = "Pressione ESPAÇO para continuar"

    aviso = estado["fonte_pequena"].render(
        instrucao, True, cor_texto
    )

    tela.blit(
        aviso,
        (1205 - aviso.get_width(), 645)
    )

    desenhar_opcoes(tela, estado)
    desenhar_afinidade(tela, estado)


def processar_evento(evento, estado):

    if not estado["concluido"]:

        if evento.type == pygame.KEYDOWN:

            if evento.key == pygame.K_SPACE:

                avancar_dialogo(estado)

        elif evento.type == pygame.MOUSEBUTTONDOWN:

            if evento.button == 1:

                opcoes = obter_opcoes(estado)

                if len(opcoes) > 0:

                    botoes = criar_botoes(opcoes)

                    for i in range(len(botoes)):

                        if botoes[i].collidepoint(evento.pos):

                            escolher_opcao(estado, opcoes[i])

                elif caixa.collidepoint(evento.pos):

                    avancar_dialogo(estado)