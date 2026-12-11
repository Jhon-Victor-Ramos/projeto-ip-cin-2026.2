OPERADORES_INICIAIS = ["+", "-", "*", "//", "%", "+"]


def criar_equacoes_md():
    '''
    Retorna a lista de dicionarios
    A função cria operações em dicionarios a serem usados, pode ser alterado para classe se necessário futuramente
    id - identificador apenas
    antes - representa a parte inicial da equação 
    depois - representa a parte seguinte da equação 
    (o antes e o depois são separados pelo espaço destinado ao operador)
    correto - é o operador correto para cada operação
    atual - é o operador que está na devida função, começa vazio
    resolvida - identificador de se a operação está resolvida ou não (começa False)
    '''
    return [
        {"id": 1, "antes": "4", "depois": "2 = 6", "correto": "+", "atual": None, "resolvida": False},
        {"id": 2, "antes": "9", "depois": "3 = 6", "correto": "-", "atual": None, "resolvida": False},
        {"id": 3, "antes": "3", "depois": "4 = 12", "correto": "*", "atual": None, "resolvida": False},
        {"id": 4, "antes": "10", "depois": "3 = 3", "correto": "//", "atual": None, "resolvida": False},
        {"id": 5, "antes": "7", "depois": "4 = -1", "correto": "%", "atual": None, "resolvida": False},
    ]


def tentar_encaixar_operador(equacao, operador, disponiveis):
    if equacao["resolvida"]:
        return False, "Equacao ja resolvida."
    if operador not in disponiveis:
        return False, "Operador indisponivel."
    if operador != equacao["correto"]:
        return False, "Expressao continua falsa."

    #caso em que operador encaixado é o correto 
    disponiveis.remove(operador)
    equacao["atual"] = operador
    equacao["resolvida"] = True
    
    return True, "Equacao valida!"


def todas_resolvidas(lista_equacoes):
    #verifica se todas as operacoes foram resolvidas
    for equacao in lista_equacoes:
        if not equacao['resolvida']: #se houver alguma operação não resolvida retorna False
            return False
    
    if len(lista_equacoes) > 0: #se tiver tudo ok, retorna como True
        return True

    return False #Caso a lista recebida seja vazia, retorne falso

def devolver_operador(equacao, disponiveis):
    if equacao["atual"] is None:
        return False
    if equacao["resolvida"]:
        return False

    disponiveis.append(equacao["atual"])
    equacao["atual"] = None
    equacao["resolvida"] = False
    return True