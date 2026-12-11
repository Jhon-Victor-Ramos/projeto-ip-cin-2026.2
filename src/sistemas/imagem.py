import pygame
from pathlib import Path

base = Path(__file__).resolve().parent
base_str = str(base)
base_str = base_str[:-12]
arquivo = Path(base_str) / "assets"

l = 1280 
a = 720 

cenarios = {
    "entrada": "mapas/entrada.jpeg",
    "copa": "mapas/copa.jpeg"
}

persona = {
    "zelador": "sprites/personagens/cruzado",
    "zeladorconstrangido": "sprites/personagens/zeladorconstrangido",
    "zeladorenvergonhado": "sprites/personagens/zeladorenvergonhado",
    "alex": "sprites/personagens/alexsilhouetta"
}

def localizar_imagem(caminho):

    pasta = caminho.parent

    arquivos = []

    for arquivo in pasta.glob(caminho.name + "*"):

        if arquivo.is_file():

            if arquivo.suffix.lower() in (
                ".png", ".jpg", ".jpeg", ".webp"
            ):

                arquivos.append(arquivo)

    if len(arquivos) != 1:

        raise FileNotFoundError(
            f"Esperava encontrar uma imagem para: {caminho}"
        )

    return arquivos[0]


def carregar_cenarios():

    carregar_cenarios = {}

    for nome in cenarios:
        caminho = arquivo / cenarios[nome]
        imagem = pygame.image.load(str(caminho)).convert()
        imagem = pygame.transform.smoothscale(imagem, (l, a))
        carregar_cenarios[nome] = imagem
    return carregar_cenarios

def carregar_personagens():
    personagens = {}
    for nome in persona:
        caminho = arquivo / persona[nome]
        caminho = localizar_imagem(caminho)
        imagem = pygame.image.load(str(caminho)).convert_alpha()
        imagem.set_colorkey((0,0,0))
        altura = 600 
        largura = int(imagem.get_width() * altura / imagem.get_height())
        imagem = pygame.transform.smoothscale(imagem, (largura, altura))
        personagens[nome] = imagem
    return personagens

def desenhar_cenario(tela, cenarios, nome):
    tela.fill((0, 0, 0))
    if nome in cenarios:
        tela.blit(cenarios[nome], (0, 0))
        
def desenhar_personagem(tela, personagens, nome,x=640, y=620, opacidade=255):

    if nome in personagens:
        imagem = personagens[nome].copy()
        imagem.set_alpha(opacidade)
        posicao = imagem.get_rect(midbottom=(x, y))
        tela.blit(imagem, posicao)


def visual(estado):

    cena = estado["cenas"][estado["dialogo_atual"]]
    cenario = cena.get("cenario", "preto")
    sprite = cena.get("sprite", "")
    x = cena.get("x", 640)
    y = cena.get("y", 620)
    opacidade = cena.get("opacidade", 255)
    falas = cena.get("falas", [])
    indice = min(estado["indice"], len(falas) - 1)
    for i in range(indice + 1):
        fala = falas[i]
        cenario = fala.get("cenario", cenario)
        sprite = fala.get("sprite", sprite)
        x = fala.get("x", x)
        y = fala.get("y", y)
        opacidade = fala.get("opacidade", opacidade)
    return cenario, sprite, x, y, opacidade

def desenho(tela, estado):
    cenario, sprite, x, y, opacidade = visual(estado)
    desenhar_cenario(tela,estado["cenarios"],cenario)
    desenhar_personagem(tela,estado["personagens"],sprite,x,y,opacidade)
