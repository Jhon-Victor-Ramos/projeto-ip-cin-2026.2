afinidades = {
    "Zelador": 50,
    "Alex": 50
}

fase_1 = {

    "introducao": {
        "cenario": "entrada",
        "sprite": "",

        "falas": [
            {"personagem": "Narrador", "texto": "(É um lindo dia no Centro de Informática.)"},
            {"personagem": "Narrador", "texto": "(Há ânimo entre os alunos, e desespero no olhar de outros.)"},

            {"personagem": "Aluno", "texto": "Ah, sim. A última semana de aula deste semestre."},
            {"personagem": "Aluno", "texto": "Tenho que admitir que estou animado para relaxar a mente nestes futuros 3 meses."},
            {"personagem": "Aluno", "texto": "Porém, não posso deixar isso me distrair por agora."},
            {"personagem": "Aluno", "texto": "Preciso encontrar o professor Alex!"},

            {"personagem": "Narrador", "texto": "(Você apressa seus passos ao redor do campus, correndo contra o tempo até sua última aula do semestre.)"},
            {"personagem": "Narrador", "texto": "(Mas, de repente...)"}
        ],
        "proximo": "esbarrao"
    },

    "esbarrao": {
        "cenario": "entrada",
        "sprite": "",
        "x": 640,
        "y": 620,
        "falas": [
            {"personagem": "Aluno", "texto": "Ah!"},
            {"personagem": "Narrador", "texto": "(Você não presta atenção e esbarra em alguém.)"},
            {"personagem": "Narrador", "texto": "(O baque foi tão forte que o fez se desequilibrar e cair no chão.)"},

            {"personagem": "Aluno", "texto": "Cara... Isso doeu..."},

            {"personagem": "???", "texto": "Ai, meu Deus! Você está bem??"},

            {"personagem": "Narrador", "texto": "(Você olha para cima, o sol do meio-dia atrapalhando sua visão.)"},
            {"personagem": "Narrador", "texto": "(Você apoia a mão contra sua testa, fazendo com que a luz forte ofusque menos sua visão.)"},

            {
                "personagem": "Narrador",
                "texto": "(Você vê finalmente em quem esbarrou.)",
                "sprite": "zelador"
            },

            {"personagem": "???", "texto": "Peço-lhe mil perdões! Não vi você passando."},

            {"personagem": "Narrador", "texto": "(Um dos zeladores que estava passando pelos arredores aproxima sua mão de você, oferecendo ajuda para levantar.)"},
            {"personagem": "Zelador", "texto": "Tudo bem com você?"}
        ],

        "opcoes": [
            {
                "texto": "Não aceitar a ajuda",
                "afinidade": -10,
                "alvo_afinidade": "Zelador",
                "proximo": "recusar_ajuda"
            },
            {
                "texto": "Aceitar a ajuda e pedir desculpas",
                "afinidade": 10,
                "alvo_afinidade": "Zelador",
                "proximo": "aceitar_ajuda"
            }
        ]
    },

    "recusar_ajuda": {
        "cenario": "entrada",
        "sprite": "zelador",

        "falas": [
            {"personagem": "Narrador", "texto": "(Você rejeita a ajuda do Zelador e sorri.)"},

            {"personagem": "Aluno", "texto": "Tudo bem! Eu que não te vi passando."},

            {
                "personagem": "Narrador",
                "texto": "(Você se levanta. O Zelador fica sem graça e aparenta estar decepcionado.)",
                "sprite": "zeladorconstrangido"
            },

            {"personagem": "Zelador", "texto": "Ah! Não, não, a culpa foi minha... Espero que realmente esteja bem..."},

            {
                "personagem": "Narrador",
                "texto": "(O Zelador acena e começa a se afastar.)",
                "sprite": ""
            },

            {"personagem": "Narrador", "texto": "(O semblante dele parecia de frustração...)"},

            {
                "personagem": "Narrador",
                "texto": "(Porém, antes de ir embora, ele para e olha novamente para você.)",
                "sprite": "zelador"
            },

            {"personagem": "Zelador", "texto": "Perdão pela curiosidade, mas por que tanta pressa?"}
        ],

        "proximo": "motivo_pressa"
    },

    "aceitar_ajuda": {
        "cenario": "entrada",
        "sprite": "zelador",

        "falas": [
            {"personagem": "Aluno", "texto": "Oh, não! Eu que lhe peço mil desculpas, senhor!"},

            {"personagem": "Narrador", "texto": "(Você não pensa duas vezes antes de aceitar a ajuda dele.)"},
            {"personagem": "Narrador", "texto": "(Ora, a culpa foi sua e ele ainda está sendo gentil!)"},
            {"personagem": "Narrador", "texto": "(Você sorri e sente o Zelador lhe puxar de uma forma que te tira do chão na hora.)"},

            {
                "personagem": "Narrador",
                "texto": "(Você o nota. Ele vira o rosto imediatamente.)",
                "sprite": "zeladorenvergonhado"
            },

            {"personagem": "Aluno", "texto": "Muito obrigado! Espero não ter te atrapalhado."},

            {"personagem": "Zelador", "texto": "Ah, não, que isso..."},

            {
                "personagem": "Zelador",
                "texto": "Você nunca me atrapalha...",
                "tamanho": "pequeno",
                "sprite": "zelador"
            },

            {"personagem": "Aluno", "texto": "O quê?"},

            {
                "personagem": "Narrador",
                "texto": "(Você nota o nervosismo dele.)",
                "sprite": "zeladorconstrangido"
            },

            {"personagem": "Zelador", "texto": "A-Ah! Nada... Apenas curioso com sua pressa."},

            {"personagem": "Narrador", "texto": "(Ele para ali mesmo, não se incomodando com sua presença ou por estar gastando o seu tempo.)"}
        ],

        "proximo": "motivo_pressa"
    },

    "motivo_pressa": {
        "cenario": "entrada",
        "sprite": "zelador",

        "falas": [],

        "opcoes": [
            {
                "texto": "Contar a verdade",
                "afinidade": 10,
                "alvo_afinidade": "Zelador",
                "proximo": "contar_verdade"
            },
            {
                "texto": "Mentir",
                "afinidade": -10,
                "alvo_afinidade": "Zelador",
                "proximo": "mentir"
            }
        ]
    },

    "mentir": {
        "cenario": "entrada",
        "sprite": "zelador",

        "falas": [
            {"personagem": "Aluno", "texto": "Ah, é que eu estou com pressa para minha próxima aula! Sabe como é, né..."},

            {"personagem": "Narrador", "texto": "(Você desvia o olhar. Ele percebe e entende que está lhe incomodando.)"},

            {
                "personagem": "Zelador",
                "texto": "Eita, perdão por ficar no seu caminho...",
                "sprite": "zeladorconstrangido"
            },

            {"personagem": "Narrador", "texto": "(Ele se envergonha e começa a apertar o passo de forma apressada.)"},

            {"personagem": "Zelador", "texto": "Tenha uma ótima aula!"},

            {
                "personagem": "Narrador",
                "texto": "(Você o observa se afastando.)",
                "sprite": ""
            },

            {"personagem": "Aluno", "texto": "Sei que posso encontrá-lo sem ajuda!"},

            {"personagem": "Narrador", "texto": "(Porém, ao observar o tamanho do campus, você percebe que não possui tempo suficiente para procurar Alex sozinho.)"},
            {"personagem": "Narrador", "texto": "(Você reconsidera sua decisão e chama o Zelador antes que ele se afaste.)"},

            {"personagem": "Aluno", "texto": "Senhor! Espere um momento!"},

            {"personagem": "Narrador", "texto": "(O Zelador para imediatamente e se vira para você.)"},

            {
                "personagem": "Zelador",
                "texto": "Algum problema?",
                "sprite": "zelador"
            },

            {"personagem": "Aluno", "texto": "Na verdade, eu preciso encontrar alguém..."}
        ],

        "proximo": "contar_verdade"
    },

    "contar_verdade": {
        "cenario": "entrada",
        "sprite": "zelador",

        "falas": [
            {"personagem": "Narrador", "texto": "(Você conta a situação em que o CIn se encontra e o motivo mais importante no momento: encontrar o professor Alex.)"},

            {"personagem": "Zelador", "texto": "Alex?"},
            {"personagem": "Zelador", "texto": "Ah, sim!"},
            {"personagem": "Zelador", "texto": "Tenho certeza de que o vi no Bloco A agora há pouco."},

            {"personagem": "Narrador", "texto": "(Você o observa com atenção.)"},

            {"personagem": "Zelador", "texto": "Siga mais à frente por dentro do Bloco A e entre no primeiro corredor à esquerda."},
            {"personagem": "Zelador", "texto": "Depois disso, siga mais à frente e vire novamente à esquerda."},
            {"personagem": "Zelador", "texto": "Muito provavelmente, ele estará na copa."},

            {
                "personagem": "Narrador",
                "texto": "(Ele sorri, um pouco envergonhado.)",
                "sprite": "zeladorenvergonhado"
            }
        ],

        "opcoes": [
            {
                "texto": "Acreditar nele",
                "afinidade": 10,
                "alvo_afinidade": "Zelador",
                "proximo": "acreditar"
            },
            {
                "texto": "Não acreditar",
                "afinidade": -10,
                "alvo_afinidade": "Zelador",
                "proximo": "nao_acreditar"
            }
        ]
    },

    "acreditar": {
        "cenario": "entrada",
        "sprite": "zeladorenvergonhado",

        "falas": [
            {"personagem": "Narrador", "texto": "Você oferece um sorriso radiante para o Zelador."},

            {"personagem": "Aluno", "texto": "O senhor salvou minha pele! Te agradeço muito pela ajuda!"},

            {"personagem": "Narrador", "texto": "(Você acena e se despede dele, já apressando os passos.)"},

            {
                "personagem": "Narrador",
                "texto": "(O Zelador acena de longe, feliz por ter ajudado.)",
                "sprite": ""
            },

            {"personagem": "Narrador", "texto": "(Ele não para de pensar no quanto te deixou feliz por ter lhe ajudado.)"}
        ],

        "proximo": "encontro_alex"
    },

    "nao_acreditar": {
        "cenario": "entrada",
        "sprite": "zeladorenvergonhado",

        "falas": [
            {"personagem": "Aluno", "texto": "Tem certeza? Acho que ele deve estar em outro lugar..."},

            {"personagem": "Narrador", "texto": "(O Zelador perde o sorriso por um instante.)"},

            {
                "personagem": "Zelador",
                "texto": "Bem... Foi onde eu o vi pela última vez. Mas você quem sabe.",
                "sprite": "zelador"
            },

            {
                "personagem": "Narrador",
                "texto": "(Você se despede e decide procurar Alex por conta própria.)",
                "sprite": ""
            },

            {"personagem": "Aluno", "texto": "Sei que posso encontrá-lo sem ajuda!"},

            {
                "personagem": "Narrador",
                "texto": "(Você corre para todos os lados do campus. Procura na Área II e entra em vários blocos.)",
                "cenario": "preto",
                "sprite": ""
            },

            {"personagem": "Narrador", "texto": "(Apesar de seus esforços, não encontra Alex em canto algum.)"},
            {"personagem": "Narrador", "texto": "(Sua última aula está cada vez mais próxima.)"},

            {
                "personagem": "Narrador",
                "texto": "(Depois de muito procurar, você decide voltar para o Bloco A.)",
                "cenario": "entrada"
            },

            {"personagem": "Aluno", "texto": "Talvez eu devesse ter acreditado nele..."},

            {"personagem": "Narrador", "texto": "(Sem outras alternativas, você decide seguir as orientações do Zelador.)"}
        ],

        "proximo": "encontro_alex"
    },

    "encontro_alex": {
        "cenario": "preto",
        "sprite": "",

        "falas": [
            {"personagem": "Narrador", "texto": "(Você segue rapidamente até a copa do Bloco A.)"},

            {
                "personagem": "Narrador",
                "texto": "(Imediatamente, à sua frente, você encontra Alex.)",
                "cenario": "copa",
                "sprite": "alex"
            },

            {"personagem": "Narrador", "texto": "(Ele parece estar ocupado.)"}
        ],

        "opcoes": [
            {
                "texto": "Falar com ele",
                "afinidade": 10,
                "alvo_afinidade": "Alex",
                "proximo": "falar_alex"
            },
            {
                "texto": "Deixar pra lá",
                "afinidade": -10,
                "alvo_afinidade": "Alex",
                "proximo": "ignorar_alex"
            }
        ]
    },

    "ignorar_alex": {
        "cenario": "copa",
        "sprite": "",

        "falas": [
            {"personagem": "Narrador", "texto": "(Você decide não incomodá-lo.)"},
            {"personagem": "Narrador", "texto": "(Você não quer atrapalhar o que quer que ele esteja fazendo.)"},
            {"personagem": "Narrador", "texto": "(Então, você decide procurar o professor Stefan sozinho.)"},

            {"personagem": "Aluno", "texto": "Sei que posso encontrá-lo sem ajuda!"},

            {
                "personagem": "Narrador",
                "texto": "(Antes que você consiga sair do refeitório, Alex percebe sua presença.)",
                "sprite": "alex"
            },

            {"personagem": "Alex", "texto": "Ei! Já está indo embora?"},

            {"personagem": "Narrador", "texto": "(Você para imediatamente, um pouco envergonhado.)"},

            {"personagem": "Aluno", "texto": "Ah! Perdão, professor! Não queria incomodá-lo."},

            {"personagem": "Alex", "texto": "Não se preocupe. Aconteceu alguma coisa?"}
        ],

        "proximo": "conversa_alex"
    },

    "falar_alex": {
        "cenario": "copa",
        "sprite": "alex",

        "falas": [
            {"personagem": "Aluno", "texto": "Boa tarde, professor..."},

            {"personagem": "Narrador", "texto": "(Você se aproxima de forma gentil, quase hesitante.)"},
            {"personagem": "Narrador", "texto": "(Alex nota sua presença e lhe oferece um grande sorriso.)"},

            {"personagem": "Alex", "texto": "Olá! Que bom ver você por aqui."},
            {"personagem": "Alex", "texto": "Achei que estivesse na aula."},

            {"personagem": "Aluno", "texto": "Ah, sabe como é, né..."},

            {"personagem": "Narrador", "texto": "(Você coça a nuca.)"}
        ],

        "proximo": "conversa_alex"
    },

    "conversa_alex": {
        "cenario": "copa",
        "sprite": "alex",

        "falas": [
            {"personagem": "Aluno", "texto": "É que eu preciso muito falar com o senhor!"},

            {"personagem": "Narrador", "texto": "(Você explica a situação para Alex e cita o motivo mais importante no momento: encontrar o professor Stefan.)"},

            {"personagem": "Alex", "texto": "Eita... É uma situação bem complicada."},

            {"personagem": "Narrador", "texto": "(Alex desvia o olhar. O ar do ambiente transmuta de calma para um pouco tenso.)"},

            {"personagem": "Alex", "texto": "Bem, a sua sorte é que eu tenho certeza de que o vi em alguma sala aqui dentro do Bloco A."}
        ],

        "opcoes": [
            {
                "texto": "Pedir mais detalhes",
                "afinidade": 10,
                "alvo_afinidade": "Alex",
                "proximo": "pedir_detalhes"
            },
            {
                "texto": "Não perguntar mais nada",
                "afinidade": 0,
                "alvo_afinidade": "Alex",
                "proximo": "nao_perguntar"
            }
        ]
    },

    "nao_perguntar": {
        "cenario": "copa",
        "sprite": "alex",

        "falas": [
            {"personagem": "Narrador", "texto": "(Você acena com a cabeça e sorri de volta.)"},

            {"personagem": "Aluno", "texto": "Agradeço pela ajuda!"},

            {
                "personagem": "Narrador",
                "texto": "(Você começa a sair disparado à procura de Stefan.)",
                "sprite": ""
            },

            {"personagem": "Alex", "texto": "Opa! Espere um pouco!"},
            {"personagem": "Alex", "texto": "O Bloco A possui muitas salas. Você vai acabar perdendo seu tempo procurando por ele."},

            {
                "personagem": "Narrador",
                "texto": "(Você para e volta sua atenção para Alex.)",
                "sprite": "alex"
            },

            {"personagem": "Alex", "texto": "Deixe-me explicar onde exatamente o vi."}
        ],

        "proximo": "localizacao_stefan"
    },

    "pedir_detalhes": {
        "cenario": "copa",
        "sprite": "alex",

        "falas": [
            {"personagem": "Aluno", "texto": "Mas, onde exatamente o senhor o viu?"},

            {"personagem": "Narrador", "texto": "(Você indaga Alex, na tentativa de ter mais informações.)"}
        ],

        "proximo": "localizacao_stefan"
    },

    "localizacao_stefan": {
        "cenario": "copa",
        "sprite": "alex",

        "falas": [
            {"personagem": "Alex", "texto": "Bom, então..."},
            {"personagem": "Alex", "texto": "Quando entrei no Bloco, o avistei dentro do Laboratório de Hardware."},
            {"personagem": "Alex", "texto": "Quando você sair da copa em que estamos, siga o mesmo caminho que seguiu."},
            {"personagem": "Alex", "texto": "Porém, não faça o corte de caminho."},
            {"personagem": "Alex", "texto": "Siga em frente até avistar o Laboratório de Pós-graduação que fica próximo aos banheiros."},
            {"personagem": "Alex", "texto": "Vire à direita e siga em frente até avistar, à sua esquerda, o nome Laboratório de Hardware."},
            {"personagem": "Alex", "texto": "O semblante dele não confunde ninguém."},

            {"personagem": "Narrador", "texto": "(Você sorri radiante, sentindo o triunfo em suas mãos.)"},

            {"personagem": "Aluno", "texto": "Te agradeço de coração, Alex!"},
            {"personagem": "Aluno", "texto": "Você ajudou muito!"},

            {
                "personagem": "Narrador",
                "texto": "(Você vira rapidamente depois de acenar e se despedir de Alex.)",
                "sprite": ""
            },

            {"personagem": "Aluno", "texto": "Finalmente... Stefan, aí vou eu!"}
        ],

        "proximo": "fase_2"
    },

    "fase_2": {
        "cenario": "preto",
        "sprite": "",

        "falas": [
            {"personagem": " ", "texto": "Fase 1 concluída!"}
        ],

        "fim": True,
        "proxima_fase": "sd"
    }
}
