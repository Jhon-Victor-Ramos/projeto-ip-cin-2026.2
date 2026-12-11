# Projeto IP — CIn-UFPE 2026.2

![Badge Concluído](https://img.shields.io/static/v1?label=STATUS&message=MVP%20CONCLU%C3%8DDO&color=GREEN&style=for-the-badge)

Projeto final da disciplina de Introdução à Programação (2026.2) do Centro de Informática da UFPE. **"Aventuras *CIn*bernéticas"** é um jogo 2D em *pixel art* ambientado no Bloco A do CIn, onde o jogador atravessa quatro fases temáticas (**CAD**, **SD**, **MD** e **IP**) — alternando entre *visual novel*, *top-down* e plataforma —, coleta itens ([portas lógicas](https://furtado.prof.ufu.br/site/teaching/SD/SD-Modulo4.pdf) e operadores matemáticos) com contagem em tempo real e resgata os professores capturados.


## Documentação e Apresentação
- **Relatório do Projeto:** [Acessar documento](https://docs.google.com/document/d/1aZmNyOK5qkGXTzo3HftiQaWREx6oXbeT1k1pehadd_E/edit?usp=sharing)
- **Slides da Apresentação:** [Acessar apresentação](https://docs.google.com/presentation/d/1b72Eo2k6xAZmWS5jNEPwj3IcBJ_6nuskFAUmt6laSTQ/edit?usp=sharing) — vale ressaltar que, esse link, somente pessoas do [CIn-UFPE](https://portal.cin.ufpe.br/) conseguem acessar.


## Como executar
**Pré-requisitos:**
- [Python 3.10+](https://www.python.org/downloads/)
- Biblioteca *Pygame*

**Explicação passo a passo:**
1. Clona o repositório e entra na pasta
```bash
git clone [https://github.com/Jhon-Victor-Ramos/projeto-ip-cin-2026.2.git](https://github.com/Jhon-Victor-Ramos/projeto-ip-cin-2026.2.git)
cd projeto-ip-cin-2026.2
```

2. Instala as dependências

```bash
pip install -r requirements.txt
```

3. Executa o jogo

```bash
python main.py
```

---

## Metodologia ágil escolhida

A metodologia ágil escolhida foi **Scrum** combinada com um quadro **Kanban** no GitHub Projects (*Backlog → Ready → In Progress → In Review → Done*). Para o código, adotamos branches dedicadas por funcionalidade (`feat/`, `fix/`, `docs/`), proteção da branch `main` com revisão obrigatória via Pull Requests e alinhamentos rápidos pelo WhatsApp e Discord.

---

## Tecnologias e arquitetura usada no projeto

* **Python 3 e Pygame:** base de todo o jogo, responsável pela janela, *game loop* a 60 FPS, captura de teclado/mouse, colisões (`pygame.Rect`), renderização de sprites e trilha sonora (`pygame.mixer.music`).
* **Aseprite:** criação das artes em *pixel art* (cenários das 4 fases, personagens, itens e tela inicial).
* **Git, GitHub e VS Code / VSCodium:** versionamento em equipe, controle de tarefas e desenvolvimento.
* **Arquitetura modular (`src/`):**
* `src/entidades/`: classes base e físicas do jogo (`ObjetoDeJogo`, `Bloco`, `Jogador`).
* `src/sistemas/`: colisões, controles, diálogos, carregamento com cache de imagens e fontes (`recursos.py`) e lógica dos puzzles (`circuito_sd.py`, `equacoes_md.py`, `logica_ip.py`).
* `src/cenas/`: classe abstrata `CenaBase`, estado compartilhado entre fases (`EstadoDoJogo`) e as cenas isoladas de cada nível.



---

## Prints do jogo

### Tela Inicial
![Tela Inicial](assets/prints/menu.png)

### Fase 1 — Concepção de Artefatos Digitais (CAD)
| Diálogo e escolhas | Progressão e afinidade |
| :---: | :---: |
| ![Fase 1 CAD 1](assets/prints/fase1_cad.png) | ![Fase 1 CAD 2](assets/prints/fase1_cad-2.png) |

### Fase 2 — Sistemas Digitais (SD)
| Laboratório de Hardware (Mapa) | Painel de Circuitos Booleanos | Resgate de Stefan |
| :---: | :---: | :---: |
| ![Fase 2 SD Mapa](assets/prints/fase2_sd_mapa.png) | ![Fase 2 SD Circuito](assets/prints/fase2_sd_circuito.png) | ![Fase 2 SD Final](assets/prints/fase2_sd_mapa-2.png) |

### Fase 3 — Matemática Discreta (MD)
| Sala e livros de desafios | Resolução de equações | Resgate de Nivan |
| :---: | :---: | :---: |
| ![Fase 3 MD Mapa](assets/prints/fase3_md_mapa.png) | ![Fase 3 MD Equação](assets/prints/fase3_md_equacao.png) | ![Fase 3 MD Final](assets/prints/fase3_md_mapa-2.png) |

### Fase 4 — Introdução à Programação (IP)
| Seleção de upgrades | Confronto com Navin | Decisão final |
| :---: | :---: | :---: |
| ![Fase 4 IP Upgrades](assets/prints/fase4_ip_upgrades.png) | ![Fase 4 IP Mapa](assets/prints/fase4_ip_mapa.png) | ![Fase 4 IP Decisão](assets/prints/fase4_ip_mapa-2.png) |

### Tela de Vitória
![Tela Final](assets/prints/tela_final.png)

---

## Lições aprendidas e desafios

* **Maior erro:** editar arquivos compartilhados ao mesmo tempo (como o `main.py`) e atualizar sprites de cenário com dimensões diferentes entre branches sem alinhar antes, gerando conflitos de merge e quebras no recorte de mapas (`subsurface`). Resolvemos reforçando a revisão dos Pull Requests antes do merge e alinhando alterações estruturais em grupo.
* **Maior desafio:** integrar quatro fases com mecânicas bem distintas (*Visual Novel*, circuitos lógicos *top-down*, equações com câmera e plataforma) dentro do prazo, conciliando os diferentes níveis de experiência da equipe com Pygame. Superamos isso definindo desde o início uma arquitetura modular (`CenaBase` e `EstadoDoJogo`) para cada frente avançar sem bloquear as demais.
* **Lições aprendidas:** garantir primeiro um MVP jogável antes de partir para incrementos, planejar a divisão de pastas e classes desde o começo, manter commits pequenos em branches organizadas e manter comunicação constante entre a equipe.

---

## Equipe e como o trabalho foi divido

### Equipe:

| Nome | GitHub | Canal de contato | Papel / Contribuição |
| --- | --- | --- | --- |
| **Jhon Victor Ramos Martins** | [@Jhon-Victor-Ramos](https://github.com/Jhon-Victor-Ramos) | [LinkedIn](https://www.linkedin.com/in/jhon-victor-ramos/) ; [Instagram](https://www.instagram.com/jhonvictor_dev?vrfl=cGEyZGp5N3Nyd2M4) | Arquitetura modular, gerenciador de cenas (`CenaBase`/`EstadoDoJogo`), cache/recorte de sprites (`recursos.py`), organização Git/Kanban e desenvolvimento da Fase 2 (SD e circuitos booleanos). |
| **Maria Luiza da Silva Nascimento** | [@mlsn-stack](https://github.com/mlsn-stack) | [LinkedIn](https://www.linkedin.com/in/luiza-nascimento-1b8b96346/) | Desenvolvimento da Fase 1 (CAD) em estilo *Visual Novel* (diálogos, escolhas e sistema de afinidade) e produção da trilha sonora original. |
| **Clarice** | [@ccfsp](https://github.com/ccfsp) | [Linkedin](http://www.linkedin.com/in/claricecarvalhof) | Pixel art dos personagens, objetos, tela inicial e cenários das 4 fases; implementação da trilha sonora no código (`pygame.mixer.music`). |
| **Juan** | [@juanvgoes](https://github.com/juanvgoes) | [LinkedIn](https://www.linkedin.com/in/juangoes/) ; [Instagram](https://www.instagram.com/juanvinicius.goes) | Apoio na arquitetura e Kanban, implementação da tela inicial e configurações de volume, composição musical, sistema de equações/livros da Fase 3 (MD) e resolução de conflitos de PRs. |
| **Guilherme** | [@guilhermeunderthestars](https://github.com/guilhermeunderthestars) | [LinkedIn](https://www.linkedin.com/in/guilherme-sim%C3%B5es-santos-800b2a44b/) | Criação de classes base (`ObjetoDeJogo`), sprites da Fase 4, desenvolvimento da Fase 4 (`CenaIP`), integração da Fase 1 na `main` e telas de vitória/derrota. |
| **Samuel Galdino** | [@leumashmmn](https://github.com/leumashmmn) | [LinkedIn](https://www.linkedin.com/in/samuelgaldino/) | Desenvolvimento da Fase 3 (MD), incluindo mapa, movimentação com câmera, interface visual de encaixe em slots das equações e resgate do professor Nivan. |

### Divisão do trabalho:

A equipe decidiu dividir-se em 3 frentes flexíveis. Ou seja, cada um é, inicialmente, designado para uma determinada área — com base no que se consideram mais íntimos —, mas podem transitar livremente entre elas, para que tenham contato com todas as partes e todo o processo do desenvolvimento de um *software*.