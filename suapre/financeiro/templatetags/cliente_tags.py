from django import template

register = template.Library()


@register.filter
def tem_modulo(cliente, nome_modulo):
    """
    Verifica se o cliente possui um módulo com o nome informado.
    Uso no template: {% if cliente|has_modulo:"Financeiro" %}
    """
    return cliente.modulos.filter(nome=nome_modulo).exists()
