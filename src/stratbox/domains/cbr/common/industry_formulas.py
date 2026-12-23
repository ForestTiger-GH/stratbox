"""One source of coefficients and required controls for the CBR industry series."""
from decimal import Decimal, localcontext

from stratbox.shared.errors import StratboxValueError


AGRICULTURE = "agriculture_hunting_services"
FORESTRY_AGRICULTURE = "agriculture_hunting_forestry"
FOOD = "manufacturing_food_beverages_tobacco"
MACHINERY = "manufacturing_machinery_agriculture_forestry"
WOOD = "manufacturing_wood_products"

FORMULAS = (
    ('lpk', ((WOOD, 1), (FORESTRY_AGRICULTURE, 1), (AGRICULTURE, -1))),
    ('apk', ((FOOD, 1), (MACHINERY, 1), (WOOD, 1), (FORESTRY_AGRICULTURE, 1))),
)
COMPONENTS = (AGRICULTURE, FORESTRY_AGRICULTURE, FOOD, MACHINERY, WOOD)


def terms(member, use):
    """The zero-weight child proves the forestry remainder for publication."""
    if member not in ('apk', 'lpk') or use not in ('regional', 'arithmetic'):
        raise StratboxValueError('cbr.apk_metric_selection_invalid')
    expression = dict(FORMULAS)[member]
    if member == 'apk' and use == 'regional':
        return expression + ((AGRICULTURE, 0),)
    return expression


def fields_for(*members, use='regional'):
    """Resolve the minimum closed set of publisher fields for one physical read."""
    if not members:
        raise StratboxValueError('cbr.apk_metric_selection_invalid')
    roles = {role for name in members for role, _ in terms(name, use)}
    return tuple(role for role in COMPONENTS if role in roles)


def amount(expression, values):
    """Apply one reviewed linear combination with exact finite precision."""
    numbers = tuple(Decimal(str(values[role])) for role, _ in expression)
    if any(not number.is_finite() for number in numbers):
        raise StratboxValueError('cbr.apk_finite_operands_required')
    largest = max(number.adjusted() for number in numbers)
    smallest = min(number.as_tuple().exponent for number in numbers)
    span = largest - smallest + 4
    if span > 100_000 or largest > 100_000 or smallest < -100_000:
        raise StratboxValueError('cbr.apk_precision_limit')
    with localcontext() as arithmetic:
        arithmetic.prec = max(28, span)
        arithmetic.Emin, arithmetic.Emax = -200_000, 200_000
        return sum((n * weight for n, (_, weight) in zip(numbers, expression, strict=True)), Decimal(0))


CURRENCY = ('total', 'rubles', 'foreign_currency_and_precious_metals')


def currency_residual(points):
    """Signed total minus the two independently reported scopes, in millions of rubles."""
    expression = tuple(zip(CURRENCY, (1, -1, -1), strict=True))
    return amount(expression, dict(zip(CURRENCY, points, strict=True)))
