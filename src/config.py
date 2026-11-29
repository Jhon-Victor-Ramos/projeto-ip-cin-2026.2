from pathlib import Path

# Caminhos "padrão" para o projeto (funciona tanto em Linux como no Windows)
PASTA_RAIZ_PROJETO = Path(__file__).resolve().parent.parent
PASTA_ASSETS_PROJETO = PASTA_RAIZ_PROJETO / "assets"

# Loop e janela do jogo
NOME_JOGO = "Projeto de IP" # No lugar de "Projeto de IP", a gente coloca o nome do jogo mesmo
LARGURA_TELA = 1024
ALTURA_TELA = 576
FPS = 60

# Cores base
COR_FUNDO = (24, 24, 32)
COR_TEXTO = (240, 240, 245)
COR_DESTAQUE = (130, 170, 255)
COR_SECUNDARIA = (170, 175, 190)