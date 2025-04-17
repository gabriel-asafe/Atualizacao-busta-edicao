from enum import Enum


class GroupEnum(Enum):
    GESTOR = ("gestor", "Gestor")
    FINANCEIRO = ("financeiro", "Financeiro")
    SECRETARIO = ("secretario", "Secretário")
    COMPRAS = ("compras", "Compras")
    CONTABILIDADE = ("contabilidade", "Contabilidade")

    def __init__(self, value, display_name):
        self._value_ = value
        self.display_name = display_name

    def __str__(self):
        return self.display_name
