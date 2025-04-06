MENU_STRUCTURE = {
    "main": {
        "title": (
            "Este é um canal de ouvidoria onde você pode fazer denúncias "
            "para que a prefeitura de seu município tome as devidas "
            "providências.\n\n"
            "Por favor, escolha uma opção:"
        ),
        "options": {
            "1": {"text": "Fazer uma denúncia", "next_menu": "identificacao"},
        },
    },
    "identificacao": {
        "title": "Deseja se identificar?",
        "options": {
            "1": {"text": "Sim, quero me identificar", "next_menu": "nome"},
            "2": {
                "text": "Não, prefiro manter o anonimato",
                "next_menu": "municipio",
            },
        },
    },
    "nome": {
        "input": "Por favor, informe seu nome completo:",
        "next_menu": "municipio",
    },
    "municipio": {
        "input": "Informe o município onde deseja registrar a denúncia:",
        "dynamic_check": "check_municipio",
        "next_menu": "tipo_denuncia",
        "fallback_menu": "main",
    },
    "tipo_denuncia": {
        "title": "Selecione o tipo de denúncia:",
        "options": {
            "1": {"text": "Ambiental", "next_menu": "tipo_crime_ambiental"},
        },
    },
    "tipo_crime_ambiental": {
        "title": "Selecione o tipo de crime ambiental:",
        "options": {
            "1": {"text": "Queimada", "next_menu": "data_ocorrido"},
            "2": {"text": "Desmatamento", "next_menu": "data_ocorrido"},
            "3": {"text": "Poluição da Água", "next_menu": "data_ocorrido"},
            "4": {"text": "Poluição do Ar", "next_menu": "data_ocorrido"},
            "5": {"text": "Poluição do Solo", "next_menu": "data_ocorrido"},
            "6": {"text": "Caça Ilegal", "next_menu": "data_ocorrido"},
            "7": {"text": "Pesca Predatória", "next_menu": "data_ocorrido"},
            "8": {
                "text": "Tráfico de Animais Silvestres",
                "next_menu": "data_ocorrido",
            },
            "9": {
                "text": "Exploração Mineral Ilegal",
                "next_menu": "data_ocorrido",
            },
            "10": {
                "text": "Construção em Área de Preservação",
                "next_menu": "data_ocorrido",
            },
            "11": {
                "text": "Disposição Irregular de Resíduos",
                "next_menu": "data_ocorrido",
            },
            "12": {
                "text": "Dano a Recifes de Corais",
                "next_menu": "data_ocorrido",
            },
            "13": {"text": "Dano a Cavernas", "next_menu": "data_ocorrido"},
            "14": {"text": "Outro", "next_menu": "data_ocorrido"},
        },
    },
    "data_ocorrido": {
        "input": "Informe a data do ocorrido (DD/MM/AAAA):",
        "next_menu": "hora_ocorrido",
    },
    "hora_ocorrido": {
        "input": "Informe a hora aproximada do ocorrido (HH:MM), se souber:",
        "next_menu": "descricao_ocorrido",
    },
    "descricao_ocorrido": {
        "input": "Descreva o que aconteceu:",
        "next_menu": "local_ocorrido",
    },
    "local_ocorrido": {
        "input": "Informe o local do ocorrido (bairro e rua):",
        "next_menu": "finaliza_denuncia",  # mudar para possui_foto
    },
    "possui_foto": {
        "title": "Você possui uma foto do ocorrido?",
        "options": {
            "1": {
                "text": "Sim, quero enviar uma foto",
                "next_menu": "aguarda_foto",
            },
            "2": {"text": "Não tenho foto", "next_menu": "finaliza_denuncia"},
        },
    },
    "aguarda_foto": {
        "input": "Por favor, envie a foto agora.",
        "next_menu": "finaliza_denuncia",
    },
    "finaliza_denuncia": {
        "title": "Sua denúncia foi registrada com sucesso. Obrigado!\n\n",
        "options": {"1": {"text": "Voltar ao início", "next_menu": "main"}},
    },
}
