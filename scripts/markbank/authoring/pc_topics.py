#!/usr/bin/env python3
"""Physics and Chemistry (LC023): which syllabus topic an ask is about.

The heading list is the Physics and Chemistry syllabus outline in curriculum.ts
(physics-and-chemistry-<strand>-<topic>): the same ids the Topic Atlas already
files this subject's printed questions under (scripts/paper-trail/topic-tags/
tags/physics-and-chemistry.json), so a card's topic and its Atlas heading are
one id (PLAN section 5, M2). The Atlas's exam-topic labels for this subject
(data/examTopics/physics-and-chemistry.json) have no heading for sound, waves,
the Doppler effect, circular motion, the electron or particle physics, so they
cannot file every ask; the outline can.

An ask is filed by what IT asks (R9): its own words first, then its stem, then
the scheme's answer to it, scored against each topic's vocabulary. Section I
(Questions 1-6) is Physics and Section II (Questions 7-12) Chemistry, on every
paper 2010-2026, so a part is only ever filed in its own section's strands.
Where no topic's words are found the question's Atlas topic decides.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
P = 'physics-and-chemistry-'

# topic suffix -> vocabulary (regular expressions, matched case-insensitively on word starts).
VOCAB = {
    '0-0': r'speed|velocity|displacement|distance travelled|km per hour|km/h|average speed|motion graph|velocity-time',
    '0-1': r'vector|scalar|resultant|parallelogram',
    '0-2': r"newton'?s (?:first|second|third)|first law of motion|second law of motion|third law of motion|"
           r'acceleration|accelerat|\bforce\b|\bnewton\b|inertia|friction|f = ma|mass of \d',
    '0-3': r'momentum|collision|collides|recoil|conservation of momentum',
    '0-4': r'gravit|weight|free fall|acceleration due to gravity|\bg\b =|satellite|orbit|moon',
    '0-5': r'density|pressure|pascal|archimedes|upthrust|float|barometer|atmospheric|hydraulic|manometer',
    '0-6': r'moment|lever|torque|couple|pivot|fulcrum|principle of moments|see-saw|plank|metre stick',
    '0-7': r'equilibrium|centre of gravity|stable|stability',
    '0-8': r'work done|\bwork\b|joule',
    '0-9': r'energy|kinetic|potential energy|conservation of energy|energy conversion',
    '0-10': r'power|watt|efficien',
    '0-11': r'circular|centripetal|angular velocity|radian|rad s',
    '0-12': r"simple harmonic|shm|hooke|spring|pendulum|oscillat|periodic time",
    '1-0': r'temperature',
    '1-1': r'thermometric property',
    '1-2': r'thermometer|celsius|kelvin|fixed point|reference temperature|triple point|absolute zero|scale of temperature',
    '1-3': r"boyle|charles|gas law|ideal gas|kinetic theory|brownian|equation of state|pressure law|real gas|gas particles|molecules of a gas",
    '2-0': r'\bheat\b|quantity of heat|internal energy',
    '2-1': r'specific heat capacity|heat capacity|mcδθ|mc∆θ|joule meter',
    '2-2': r'latent heat|fusion of ice|vaporisation|melting|boiling|evaporat|condens',
    '2-3': r'conduct(?:ion|or of heat)|u-value|insulat',
    '2-4': r'convection',
    '2-5': r'radiation of heat|heat radiation|infra-?red|black body|thermal radiation|solar panel',
    '3-0': r'wave|wavelength|frequency|amplitude|transverse|longitudinal|crest|trough|period of a wave',
    '3-1': r'interference|diffraction|polari[sz]|reflection of waves|refraction of waves|stationary wave',
    '3-2': r'doppler',
    '4-0': r'sound|speed of sound|vacuum|echo|ultrasound',
    '4-1': r'pitch|loudness|quality|timbre|overtone|harmonic|characteristics of a (?:musical )?note',
    '4-2': r'resonan|natural frequency',
    '4-3': r'string|pipe|fundamental frequency|sonometer|tuning fork|organ|violin|guitar',
    '4-4': r'sound intensity|decibel|db\b|db\(a\)|intensity level|hearing|threshold',
    '5-0': r'laws of reflection|angle of reflection|plane mirror|reflected ray|lateral inversion|periscope',
    '5-1': r'mirror|concave|convex mirror|focal length of (?:a|the) (?:concave|convex) mirror|radius of curvature',
    '5-2': r"refract|snell|refractive index|real depth|apparent depth",
    '5-3': r'critical angle|total internal reflection|optical fibre|endoscope|prism',
    '5-4': r'lens|converging|diverging|focal length|magnif|dioptre|power of a lens|short sight|long sight|eye',
    '5-5': r'diffraction|interference|young|slits|grating|fringe',
    '5-6': r'polari[sz]|transverse wave',
    '5-7': r'dispersion|spectrum of white light|rainbow',
    '5-8': r'colour|primary colours|secondary colours|complementary|filter|pigment',
    '5-9': r'electromagnetic|ultraviolet|infrared|x-ray|microwave|radio wave|gamma ray|visible light',
    '5-10': r'spectrometer|collimator',
    '6-0': r'charged by|friction charg|electrification|static|polythene|perspex',
    '6-1': r'induction(?! coil)|by induction|earthed|earthing',
    '6-2': r'distribution of charge|point discharge|lightning conductor|hollow conductor|van de graaff|charge on a conductor',
    '6-3': r'electroscope',
    '6-4': r"coulomb'?s law|force between (?:two )?(?:point )?charges|inverse square",
    '6-5': r'electric field|field lines|field strength|n c',
    '6-6': r'potential difference|\bvolt\b|voltage|potential',
    '6-7': r'capacit|farad|dielectric',
    '6-8': r'electric current|\bcurrent\b|ampere|ammeter|charge flow|coulomb',
    '6-9': r'cell|battery|e\.m\.f|emf|electrolyte|thermocouple|solar cell|source of',
    '6-10': r'semiconductor|conduction in|doping|p-type|n-type|diode|ldr|thermistor|insulator',
    '6-11': r"resistance|resistor|ohm|resistivity|series|parallel|wheatstone|metre bridge|rheostat",
    '6-12': r'heating effect|chemical effect|magnetic effect|electrolysis|joule\'?s law|i²r|kilowatt-hour|kwh|unit of electrical energy',
    '6-13': r'fuse|circuit breaker|rcd|earth wire|live wire|neutral|plug|ring circuit|mcb|domestic|bonding',
    '6-14': r'magnet|magnetic field|magnetic flux|compass|solenoid|electromagnet|field lines around',
    '6-15': r'force on a (?:current|conductor)|current-carrying|left-hand rule|\bmotor\b|galvanometer|loudspeaker',
    '6-16': r"electromagnetic induction|faraday'?s law|lenz|induced emf|induced current|dynamo|generator",
    '6-17': r'alternating current|a\.c\.|\bac\b|rms|peak voltage|mains',
    '6-18': r'transformer|self-induction|mutual induction|turns|primary coil|secondary coil|step-up|step-down',
    '7-0': r'electron(?!ic)|cathode ray|e/m|charge on the electron',
    '7-1': r'thermionic|cathode ray tube|crt|oscilloscope|x-ray tube',
    '7-2': r'photoelectric|photon|threshold frequency|work function|photocell|planck',
    '7-3': r'x-ray',
    '7-4': r'rutherford|gold foil|structure of the atom|bohr|nucleus was|alpha particle scattering',
    '7-5': r'nucleus|nucleon|proton|neutron|isotope|mass number|atomic number|nuclide',
    '7-6': r'radioactiv|alpha|beta|gamma|half-life|half life|decay|geiger|becquerel|ionising',
    '7-7': r'fission|fusion|chain reaction|nuclear reactor|e = mc|mass-energy|moderator|control rod',
    '7-8': r'hazard|radiation dose|shielding|smoke detector|tracer|sterilis|radon|nuclear waste|uses of radio',
    '7-9': r'quark|lepton|baryon|meson|antimatter|particle accelerator|cockcroft|positron|neutrino',
    '8-0': r'atomic|electron configuration|energy level|orbital|sublevel|periodic table|group|period|isotope|'
           r'relative atomic mass|mass spectrometer|emission spectrum|flame test|bohr|electronegativity|ionisation energy|'
           r'atomic radius|alkali metal|halogen|noble gas|transition metal|protons|neutrons',
    '8-1': r'bond|ionic|covalent|polar|intermolecular|van der waals|hydrogen bond|lattice|shape|vsepr|dot and cross|'
           r'valency|allotrope|graphite|diamond|crystal',
    '8-2': r'acid|base|alkali|ph\b|indicator|titrat|neutralis|volumetric|burette|pipette|molarity|concentration|'
           r'standard solution|arrhenius|brønsted|bronsted|salt|conical flask|end point',
    '8-3': r'oxidis|reduc|oxidation|redox|oxidation number|electrochemical series|activity series|electrolysis|'
           r'electrode|anode|cathode|corrosion|rust|galvanis|displacement|faraday|electroplat|half-?cell',
    '8-4': r'organic|hydrocarbon|alkane|alkene|alkyne|methane|ethane|ethene|ethyne|propane|butane|benzene|aromatic|'
           r'homologous|isomer|functional group|alcohol|carboxylic|ester|polymer|polythene|cracking|fractional distillation|'
           r'crude oil|octane|combustion|substitution|addition reaction|structural formula|c₂h|c₃h|c₄h|ch₄|ethanol|'
           r'methyl|phenol',
    '8-5': r'heat of reaction|heat of combustion|heat of formation|exothermic|endothermic|enthalpy|δh|∆h|bomb calorimeter|'
           r'mole|molar mass|relative molecular mass|percentage by mass|empirical formula|equation|balance|'
           r'rate of reaction|catalyst|equilibrium|le chatelier|hardness|water treatment|chloride|oxide|hydride|'
           r'fertiliser|haber|contact process|ozone|greenhouse|pollution|fuel|hydrogen|oxygen|nitrogen|sulfur|'
           r'chlorine|metal|sodium|aluminium|iron|copper',
}

# Words too common to decide a topic alone: each scores a fifth of a topic-naming
# term, so "speed" in a collision question does not outvote "collides".
WEAK = {'speed', 'velocity', r'\bforce\b', r'\bnewton\b', 'energy', 'temperature', r'\bheat\b', r'\bcurrent\b',
        'potential', 'wave', 'frequency', 'atomic', 'bond', 'equation', 'metal', 'acid', 'power', 'weight', 'cell',
        'string', 'colour', 'shape', 'group', 'period', 'lens', 'eye', 'electron(?!ic)', 'nucleus', 'proton', 'neutron',
        'isotope', 'mole', 'hydrogen', 'oxygen', 'sodium', 'copper', 'iron', 'chloride', 'oxide', 'salt', 'balance',
        'distance travelled', r'\bwork\b', 'kinetic', 'accelerat', 'acceleration', 'mirror', 'refract', 'decay',
        'concentration', 'combustion', 'fuel', 'catalyst', 'equilibrium', 'spring', 'orbit', 'moon', 'satellite',
        'transverse wave', 'vacuum', 'organic', 'quality', 'plug', 'neutral', 'series', 'parallel', 'lattice', 'crystal',
        'electrode', 'joule', 'watt', 'efficien', 'float', 'stable', 'moment', 'induction(?! coil)'}
COMPILED = {}
for k, v in VOCAB.items():
    alts = v.split('|')
    strong = [a for a in alts if a not in WEAK]
    weak = [a for a in alts if a in WEAK]
    COMPILED[k] = (re.compile('|'.join(strong), re.I) if strong else None,
                   re.compile('|'.join(weak), re.I) if weak else None)
# A topic named outright outweighs one whose words merely occur: the specific
# vocabulary of a sub-topic beats the general one ("specific heat capacity"
# before "heat", "half-life" before "nucleus").
SPECIFIC_FIRST = ['1-1', '1-2', '1-3', '2-1', '2-2', '3-2', '4-4', '5-3', '5-10', '6-3', '6-7', '6-13', '6-18', '7-2', '7-7',
                  '7-9', '0-3', '0-11', '0-12', '5-7', '5-5', '6-16', '6-15']


def _tags():
    path = os.path.join(ROOT, 'scripts', 'paper-trail', 'topic-tags', 'tags', 'physics-and-chemistry.json')
    out = {}
    for p in json.load(open(path, encoding='utf-8')):
        if p['lang'] != 'ev':
            continue
        for q in p['q']:
            out[(p['year'], p['level'], q['n'])] = [q.get('primary'), q.get('secondary')]
    return out


TAGS = _tags()


def topic_for(q, ask, stem='', answer='', year=None, level=None, context=''):
    """The curriculum topic id for one ask; `context` is the rest of its printed letter."""
    chem = q >= 7
    keys = [k for k in VOCAB if (k.startswith('8-') if chem else not k.startswith('8-'))]

    def score(text, weight):
        sc = {}
        for k in keys:
            strong, weak = COMPILED[k]
            n = len(strong.findall(text or '')) if strong else 0
            n_weak = len(weak.findall(text or '')) if weak else 0
            if n or n_weak:
                sc[k] = sc.get(k, 0) + weight * (n + 0.2 * n_weak) + (weight * 0.5 if k in SPECIFIC_FIRST and n else 0)
        return sc
    total = {}
    for text, w in ((ask, 3.0), (stem, 1.5), (answer, 1.0), (context, 0.6)):
        for k, v in score(text, w).items():
            total[k] = total.get(k, 0) + v
    prior = [t for t in TAGS.get((year, {'hl': 'higher', 'ol': 'ordinary'}.get(level, level), str(q)), []) if t]
    for t in prior:
        k = t[len(P):]
        if k in keys:
            total[k] = total.get(k, 0) + 0.75
    if total:
        best = max(total, key=lambda k: (total[k], -keys.index(k)))
        return P + best
    if prior:
        return prior[0]
    return P + ('8-5' if chem else '0-2')
