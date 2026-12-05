# Estructura de áreas y fichas de AtencionPrimaria.org
# Cada área: id, slug ES, slug EN, consulta de imagen para Commons, y lista de fichas (titulo ES, titulo EN, consulta Commons)
import json, re, unicodedata, os

def slug(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = s.replace('’', '').replace("'", '')
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s

AREA_SLUG_EN = {
 'consulta': 'family-consultation', 'enfermeria': 'community-nursing', 'infancia': 'child-health',
 'motivos': 'reasons-for-consultation', 'prevencion': 'prevention', 'cronicos': 'chronic-conditions',
 'mental': 'mental-health', 'vida': 'life-stages', 'domicilio': 'home-care', 'comunidad': 'community',
 'rehabilitacion': 'rehabilitation', 'seguridad': 'safety-and-coordination', 'tecnicas': 'tests-and-procedures',
 'organizacion': 'organisation', 'digital': 'digital-health', 'equidad': 'equity-and-rights',
 'calidad': 'quality', 'profesion': 'profession', 'nutricion': 'nutrition', 'bienestar': 'wellbeing'}
AREA_SLUG_ES = {
 'consulta': 'la-consulta', 'enfermeria': 'enfermeria-familiar-y-comunitaria', 'infancia': 'pediatria-y-salud-infantojuvenil',
 'motivos': 'motivos-de-consulta', 'prevencion': 'prevencion-y-promocion', 'cronicos': 'cronicidad-y-multimorbilidad',
 'mental': 'salud-mental', 'vida': 'etapas-de-la-vida', 'domicilio': 'domicilio-y-cuidadores', 'comunidad': 'comunidad-y-equidad',
 'rehabilitacion': 'fisioterapia-y-rehabilitacion', 'seguridad': 'seguridad-y-coordinacion', 'tecnicas': 'pruebas-y-tecnicas',
 'organizacion': 'organizacion-y-acceso', 'digital': 'salud-digital', 'equidad': 'diversidad-y-derechos',
 'calidad': 'calidad-y-sostenibilidad', 'profesion': 'profesion-y-evidencia', 'nutricion': 'nutricion-y-dietetica',
 'bienestar': 'psicologia-y-bienestar'}

# Fichas añadidas a las 120 del esquema (2 por área)
EXTRA = {
 'consulta': [("Comunicar malas noticias", "Breaking bad news", "Comunicar una noticia difícil con verdad, ritmo y acompañamiento.", "Share difficult news truthfully, at the right pace and with support."),
              ("Consulta con acompañantes y familia", "Consultations with companions and family", "Integrar a la familia sin desplazar la voz de la persona.", "Include family without displacing the person's own voice.")],
 'enfermeria': [("Consulta de enfermería a demanda", "Nurse-led same-day care", "Resolver problemas de salud frecuentes desde la consulta enfermera.", "Resolve common health problems in nurse-led consultations."),
                ("Enfermería y cronicidad", "Nursing and chronic conditions", "Acompañar el día a día de las enfermedades crónicas y su autocuidado.", "Support everyday life with chronic conditions and self-care.")],
 'infancia': [("Fiebre en la infancia", "Fever in childhood", "Entender la fiebre, vigilar al niño y saber cuándo consultar.", "Understand fever, watch the child and know when to seek care."),
              ("Salud bucodental infantil", "Children's oral health", "Prevenir la caries desde el primer diente.", "Prevent tooth decay from the first tooth.")],
 'motivos': [("Molestias urinarias", "Urinary symptoms", "Escozor, urgencia o cambios al orinar: valorar contexto y evitar antibióticos innecesarios.", "Burning, urgency or changes in urination: assess context and avoid unnecessary antibiotics."),
             ("Dolor de espalda", "Back pain", "La mayoría mejora con movimiento; reconocer las señales que requieren valoración.", "Most improves with movement; recognise signs that need assessment.")],
 'prevencion': [("Consumo de alcohol", "Alcohol use", "Preguntar, informar y acompañar cambios sin juicio.", "Ask, inform and support change without judgement."),
                ("Salud bucodental en adultos", "Adult oral health", "Boca, encías y salud general: prevención cotidiana.", "Mouth, gums and general health: everyday prevention.")],
 'cronicos': [("Hipertensión arterial", "High blood pressure", "Medir bien, valorar el riesgo global y acordar un plan sostenible.", "Measure well, assess overall risk and agree a sustainable plan."),
              ("Enfermedad renal crónica", "Chronic kidney disease", "Detectar, proteger el riñón y ajustar medicamentos.", "Detect it, protect the kidney and adjust medicines.")],
 'mental': [("Riesgo de suicidio: preguntar y acompañar", "Suicide risk: asking and supporting", "Preguntar no aumenta el riesgo; escuchar y activar apoyos salva vidas.", "Asking does not increase risk; listening and activating support saves lives."),
            ("Malestar de la vida cotidiana", "Everyday distress", "No todo sufrimiento es un trastorno: acompañar sin medicalizar.", "Not all suffering is a disorder: support without medicalising.")],
 'vida': [("Embarazo y atención primaria", "Pregnancy and primary care", "Seguimiento compartido, hábitos, medicamentos y apoyo.", "Shared follow-up, habits, medicines and support."),
          ("Menopausia", "Menopause", "Cambios, síntomas y decisiones informadas en una etapa natural.", "Changes, symptoms and informed decisions in a natural stage.")],
 'domicilio': [("Atención en residencias", "Care homes", "Coordinar la atención sanitaria de las personas que viven en residencias.", "Coordinate healthcare for people living in care homes."),
               ("Úlceras por presión y cuidados de la piel", "Pressure ulcers and skin care", "Prevenir lesiones en personas con movilidad reducida.", "Prevent skin damage in people with reduced mobility.")],
 'comunidad': [("Recomendación de activos para la salud", "Social prescribing", "Conectar a las personas con recursos comunitarios que generan salud.", "Connect people with community resources that create health."),
               ("Vivienda, entorno y salud", "Housing, environment and health", "Cómo la casa, el barrio y el clima influyen en la salud.", "How home, neighbourhood and climate shape health.")],
 'rehabilitacion': [("Ejercicio terapéutico", "Therapeutic exercise", "El movimiento como tratamiento, adaptado a cada persona.", "Movement as treatment, adapted to each person."),
                    ("Grupos de espalda y movimiento", "Back care and movement groups", "Aprender en grupo a cuidar la espalda y moverse con confianza.", "Learn in groups to care for the back and move with confidence.")],
 'seguridad': [("Antibióticos con prudencia", "Antibiotic stewardship", "Usar antibióticos solo cuando aportan beneficio.", "Use antibiotics only when they add benefit."),
               ("Conciliación de la medicación", "Medication reconciliation", "Una lista de medicación única, actualizada y compartida.", "A single, up-to-date, shared medication list.")],
 'tecnicas': [("Retinografía y cribado de retinopatía", "Retinal photography and retinopathy screening", "Fotografiar la retina para detectar a tiempo la retinopatía diabética.", "Photograph the retina to detect diabetic retinopathy early."),
              ("Índice tobillo-brazo", "Ankle-brachial index", "Una prueba sencilla para la enfermedad arterial de las piernas.", "A simple test for peripheral artery disease.")],
 'organizacion': [("Atención continuada y urgencias", "Out-of-hours and urgent care", "Cómo se organiza la atención fuera de horario y las urgencias en AP.", "How out-of-hours and urgent care work in primary care."),
                  ("Trabajo en equipo y liderazgo", "Teamwork and leadership", "Roles claros, comunicación y liderazgo compartido en el centro de salud.", "Clear roles, communication and shared leadership in the health centre.")],
 'digital': [("Telemonitorización", "Telemonitoring", "Datos de salud desde casa con un propósito clínico claro.", "Health data from home with a clear clinical purpose."),
             ("Información de salud en internet", "Health information online", "Buscar, valorar y comentar con el equipo lo que se encuentra en la red.", "Find, appraise and discuss online health information with the team.")],
 'equidad': [("Personas migrantes", "Migrants and refugees", "Acceso, derechos, idioma y necesidades de salud de las personas migrantes.", "Access, rights, language and health needs of migrants."),
             ("Personas sin hogar", "People experiencing homelessness", "Atención accesible y coordinada para quien no tiene vivienda.", "Accessible, coordinated care for people without a home.")],
 'calidad': [("Variabilidad de la práctica", "Practice variation", "Entender por qué varía la atención entre centros y profesionales.", "Understand why care varies between centres and professionals."),
             ("Recomendaciones «no hacer»", "Low-value care: do-not-do recommendations", "Dejar de hacer lo que no aporta valor a las personas.", "Stop doing what adds no value for people.")],
 'profesion': [("Ética clínica en atención primaria", "Clinical ethics in primary care", "Confidencialidad, autonomía y dilemas cotidianos de la consulta.", "Confidentiality, autonomy and everyday dilemmas in practice."),
               ("Historia de la medicina de familia", "History of family medicine", "Del médico de cabecera a la especialidad y al equipo de atención primaria.", "From the general practitioner to the specialty and the primary care team.")],
 'nutricion': [("Obesidad sin estigma", "Obesity without stigma", "Un abordaje respetuoso, centrado en la salud y no en el peso.", "A respectful approach focused on health rather than weight."),
               ("Malnutrición en personas mayores", "Malnutrition in older people", "Detectar a tiempo la pérdida de peso y de músculo.", "Detect weight and muscle loss early.")],
 'bienestar': [("Mindfulness y técnicas de relajación", "Mindfulness and relaxation", "Herramientas sencillas para regular el estrés.", "Simple tools to regulate stress."),
               ("Bienestar emocional en adolescentes", "Adolescent emotional wellbeing", "Escuchar, acompañar y conectar a los jóvenes con apoyos.", "Listen to, support and connect young people with help.")],
}

AREA_IMG = {
 'consulta': 'general practitioner consultation', 'enfermeria': 'community nurse', 'infancia': 'pediatrician child examination',
 'motivos': 'stethoscope doctor patient', 'prevencion': 'vaccination clinic', 'cronicos': 'blood pressure measurement',
 'mental': 'counselling session', 'vida': 'elderly couple walking', 'domicilio': 'home care nurse elderly', 'comunidad': 'community health worker',
 'rehabilitacion': 'physiotherapy exercise', 'seguridad': 'medication pills pharmacy', 'tecnicas': 'electrocardiogram',
 'organizacion': 'health centre building', 'digital': 'telemedicine', 'equidad': 'sign language interpreter',
 'calidad': 'hand hygiene hospital', 'profesion': 'medical students lecture', 'nutricion': 'vegetables fruit market', 'bienestar': 'group therapy'}

def load():
    d = json.load(open(os.path.join(os.path.dirname(__file__), 'data', 'esquema.json')))
    areas = []
    for c in d['categories']:
        a = dict(id=c['id'], es=c['es'], en=c['en'], ds=c['ds'], de=c['de'],
                 slug_es=AREA_SLUG_ES[c['id']], slug_en=AREA_SLUG_EN[c['id']], img=AREA_IMG[c['id']], topics=[])
        allt = [(t['es'], t['en'], t['ds'], t['de']) for t in c['topics']] + EXTRA[c['id']]
        p2 = os.path.join(os.path.dirname(__file__), 'fichas2', c['id'] + '.json')
        if os.path.exists(p2):
            for x in json.load(open(p2)):
                allt.append((x['es']['titulo'], x['en']['titulo'], x['es']['resumen'], x['en']['resumen']))
        for es, en, ds, de in allt:
            a['topics'].append(dict(es=es, en=en, ds=ds, de=de, slug_es=slug(es), slug_en=slug(en), area=c['id']))
        areas.append(a)
    return areas

if __name__ == '__main__':
    A = load()
    n = sum(len(a['topics']) for a in A)
    print(len(A), 'areas', n, 'fichas')
    for a in A:
        for t in a['topics']:
            print(a['id'], t['slug_es'], '|', t['slug_en'])
