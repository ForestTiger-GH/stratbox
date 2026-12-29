"""FNS-owned statistical vocabulary. Codes select members, not spreadsheet offsets."""
from stratbox.domains.russia.fns.common.mappings import KINDS, MEASURE_ORDER
from stratbox.shared.data.harmonisation.specs import IndicatorSpec, MemberSpec


LEGAL = 'fns.1yur'
SME = 'fns.sme'
FORMULA = 'fns.register_subtotals'
USES = ('source', 'regional', 'model', 'model_candidate')
COUNT = {'ru': 'единиц', 'en': 'count'}


def _concept(key, population, ru, en, short_ru, short_en, *synonyms, restricted=False):
    axes = ('legal_kind',) if key.startswith(LEGAL + '.') else ('entity_class', 'size')
    return IndicatorSpec(key, 'fns', key + '.v1', en, population,
        'published_count' if restricted else 'stock',
        'unknown_accumulation_interval' if restricted else 'snapshot',
        'monthly', 'count', 1, 'no_aggregation' if restricted else 'disjoint_same_snapshot',
        {'ru': ru, 'en': en}, {'ru': short_ru, 'en': short_en}, COUNT, axes, axes,
        ('source',) if restricted else USES,
        aliases={lang: tuple(pair[i] for pair in synonyms) for i, lang in enumerate(('ru', 'en'))})


Y1, Y2, Y3, REGISTER = INDICATORS = (
    _concept(LEGAL + '.' + MEASURE_ORDER[0], 'registered_including_bankruptcy_proceedings',
             'Юридические лица, не прекратившие деятельность', 'Legal entities that have not ceased activity',
             'ЮЛ, не прекратившие деятельность', 'Non-ceased entities', ('ЮЛ по реестру', 'Registered legal entities')),
    _concept(LEGAL + '.' + MEASURE_ORDER[1], 'in_proceedings_as_defined_in_release',
             'Юридические лица в процедуре банкротства', 'Legal entities in bankruptcy proceedings',
             'ЮЛ в процедуре банкротства', 'In bankruptcy proceedings', ('Банкротство', 'Bankruptcy')),
    _concept(LEGAL + '.' + MEASURE_ORDER[2], 'liquidated_through_bankruptcy',
             'Юридические лица, ликвидированные вследствие банкротства', 'Legal entities liquidated through bankruptcy',
             'Ликвидация при банкротстве', 'Bankruptcy liquidations', ('Банкротство', 'Bankruptcy'), restricted=True),
    _concept(SME + '.registered', 'subjects_in_unified_sme_register',
             'Субъекты малого и среднего предпринимательства в реестре', 'Registered SME subjects',
             'Субъекты МСП', 'Registered SMEs', ('Реестр МСП', 'SME register')),
)

# Physical JSON key, archive alias, then the two independent statistical axes.
COUNTERS = (
    ('cnt_total', 'total', 'all', 'all'),
    ('cnt_ul_total', 'ul_total', 'legal_entity', 'all'),
    ('cnt_ip_total', 'ip_total', 'individual_entrepreneur', 'all'),
    ('cnt_ul_micro', 'ul_micro', 'legal_entity', 'micro'),
    ('cnt_ul_mini', 'ul_small', 'legal_entity', 'small'),
    ('cnt_ul_normal', 'ul_medium', 'legal_entity', 'medium'),
    ('cnt_ip_micro', 'ip_micro', 'individual_entrepreneur', 'micro'),
    ('cnt_ip_mini', 'ip_small', 'individual_entrepreneur', 'small'),
    ('cnt_ip_normal', 'ip_medium', 'individual_entrepreneur', 'medium'),
)
_SIZE = {'micro': ('Микропредприятия', 'Microenterprises'), 'small': ('Малые предприятия', 'Small enterprises'),
         'medium': ('Средние предприятия', 'Medium-sized enterprises'), 'all': ('Субъекты МСП', 'Registered SMEs')}
_CLASS = {'legal_entity': ('юридические лица', 'legal entities'),
          'individual_entrepreneur': ('индивидуальные предприниматели', 'individual entrepreneurs'),
          'all': ('все категории', 'all entity classes')}
_KIND_NAMES = {
    '1000': ('Все формы', 'All legal forms'),
    '1100': ('Коммерческие организации', 'Commercial organisations'),
    '1110': ('Полные товарищества', 'General partnerships'),
    '1120': ('Товарищества на вере', 'Limited partnerships'),
    '1130': ('ООО, включая ОДО', 'Limited liability companies including additional liability companies'),
    '1131': ('Общества с дополнительной ответственностью', 'Additional liability companies'),
    '1140': ('Акционерные общества', 'Joint-stock companies'),
    '1141': ('Публичные акционерные общества', 'Public joint-stock companies'),
    '1142': ('Непубличные акционерные общества', 'Non-public joint-stock companies'),
    '1143': ('Открытые акционерные общества', 'Open joint-stock companies'),
    '1144': ('Закрытые акционерные общества', 'Closed joint-stock companies'),
    '1150': ('Производственные кооперативы', 'Production cooperatives'),
    '1151': ('Сельскохозяйственные производственные кооперативы', 'Agricultural production cooperatives'),
    '1160': ('Крестьянские (фермерские) хозяйства', 'Peasant farms'),
    '1170': ('Унитарные предприятия', 'Unitary enterprises'),
    '1171': ('Федеральные унитарные предприятия', 'Federal unitary enterprises'),
    '1172': ('Региональные унитарные предприятия', 'Regional unitary enterprises'),
    '1173': ('Муниципальные унитарные предприятия', 'Municipal unitary enterprises'),
    '1174': ('Федеральные казённые предприятия', 'Federal treasury enterprises'),
    '1175': ('Региональные казённые предприятия', 'Regional treasury enterprises'),
    '1176': ('Муниципальные казённые предприятия', 'Municipal treasury enterprises'),
    '1180': ('Прочие коммерческие организации', 'Other commercial organisations'),
    '1190': ('Коммерческие организации с особым порядком регистрации в Банке России',
             'Commercial organisations subject to special registration by the Bank of Russia'),
    '1200': ('Некоммерческие организации', 'Non-profit organisations'),
    '1210': ('Потребительские кооперативы', 'Consumer cooperatives'),
    '1220': ('Товарищества собственников недвижимости', 'Real estate owners associations'),
    '1221': ('Садоводческие некоммерческие товарищества', 'Non-profit gardening associations'),
    '1222': ('Товарищества собственников жилья', 'Homeowners associations'),
    '1230': ('Учреждения', 'Institutions'),
    '1231': ('Федеральные учреждения', 'Federal institutions'),
    '1232': ('Региональные учреждения', 'Regional institutions'),
    '1233': ('Муниципальные учреждения', 'Municipal institutions'),
    '1240': ('НКО с особым порядком регистрации', 'Non-profits subject to special registration'),
    '1241': ('НКО с особым порядком регистрации в Минюсте',
             'Non-profits subject to special registration by the Ministry of Justice'),
    '1242': ('НКО с особым порядком регистрации в Банке России',
             'Non-profits subject to special registration by the Bank of Russia'),
    '1250': ('Прочие НКО', 'Other non-profit organisations'),
    '1251': ('Личные фонды', 'Personal foundations'),
}


def _members():
    for index, concept in enumerate((Y1, Y2, Y3), 1):
        for number, kind in KINDS.items():
            ru, en = _KIND_NAMES[number]
            suffix = {'ru': ru, 'en': en}
            code = 'Y' + str(index) + ('' if kind == 'all' else '.' + number)
            labels = {lang: concept.titles[lang] + ' / ' + title for lang, title in suffix.items()}
            yield code, MemberSpec(concept.id, {'legal_kind': kind}, labels,
                {lang: concept.short_titles[lang] + ' / ' + title for lang, title in suffix.items()})
    axes = [(entity, size) for _, _, entity, size in COUNTERS]
    axes.extend(('all', size) for size in ('micro', 'small', 'medium'))
    for i, (entity, size) in enumerate(axes, 1):
        titles = {lang: _SIZE[size][j] + ' / ' + _CLASS[entity][j] for j, lang in enumerate(('ru', 'en'))}
        yield f'M{i:02}', MemberSpec(REGISTER.id, {'entity_class': entity, 'size': size}, titles,
            {lang: title.replace('юридические лица', 'ЮЛ').replace('индивидуальные предприниматели', 'ИП')
             for lang, title in titles.items()},
            status='computable' if i > 9 else 'reported', calculation=FORMULA if i > 9 else '')


MEMBERS = dict(_members())
SYNONYMS = {'corporate microenterprises': 'M04', 'микропредприятия-юрлица': 'M04',
            'микропредприятия юрлица': 'M04', 'legal entity microenterprises': 'M04'}
