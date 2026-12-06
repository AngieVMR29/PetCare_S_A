from django import template

register = template.Library()


@register.filter
def cop(value):
    """Formato colombiano de precios: 45000 -> $45.000 (hallazgo H-05 de la Actividad 2)."""
    try:
        return '$' + f'{int(value):,}'.replace(',', '.')
    except (TypeError, ValueError):
        return value


@register.filter
def stars(value):
    """Convierte una calificación (1 a 5) en estrellas llenas y vacías."""
    try:
        n = round(float(value))
    except (TypeError, ValueError):
        return ''
    return '★' * n + '☆' * (5 - n)
