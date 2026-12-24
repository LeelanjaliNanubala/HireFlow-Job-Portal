"""Skill catalogue and skill detection. Pure Python (no Django): easy to read and easy to test.

How it works: every skill has a main name and a few aliases ("js" -> JavaScript). A skill is "found" in a text
when one of its names appears as a whole word/phrase. This is simple, explainable keyword matching - not machine learning.
"""
import re
from collections import Counter

SKILL_CATALOG = {
    # Programming languages
    'Python': ['python', 'python3'],
    'Java': ['java', 'core java'],
    'JavaScript': ['javascript', 'js', 'es6', 'ecmascript'],
    'TypeScript': ['typescript'],
    'C': ['c programming', 'c language'],
    'C++': ['c++', 'cpp'],
    'C#': ['c#', 'c sharp'],
    'Go': ['golang', 'go language'],
    'PHP': ['php'],
    'R': ['r programming', 'r language'],
    'Kotlin': ['kotlin'],
    'Swift': ['swift programming', 'swiftui'],
    'Shell Scripting': ['shell scripting', 'bash scripting', 'bash', 'powershell'],
    # Web
    'HTML': ['html', 'html5'],
    'CSS': ['css', 'css3'],
    'Bootstrap': ['bootstrap'],
    'React': ['react', 'reactjs', 'react.js'],
    'Angular': ['angular', 'angularjs'],
    'Vue.js': ['vue', 'vuejs', 'vue.js'],
    'Node.js': ['node.js', 'nodejs', 'node js'],
    'jQuery': ['jquery'],
    'Django': ['django'],
    'Flask': ['flask'],
    'FastAPI': ['fastapi'],
    'Spring Boot': ['spring boot', 'spring framework'],
    '.NET': ['.net', 'dotnet', 'asp.net'],
    'REST API': ['rest api', 'rest apis', 'restful api', 'restful apis', 'restful', 'web services'],
    'GraphQL': ['graphql'],
    'Android': ['android', 'android development'],
    # Databases
    'SQL': ['sql', 'structured query language'],
    'MySQL': ['mysql'],
    'PostgreSQL': ['postgresql', 'postgres'],
    'MongoDB': ['mongodb', 'mongo db'],
    'SQLite': ['sqlite'],
    'NoSQL': ['nosql'],
    # Tools and platforms
    'Git': ['git', 'github', 'gitlab', 'bitbucket', 'version control'],
    'Docker': ['docker', 'containers'],
    'Kubernetes': ['kubernetes', 'k8s'],
    'Linux': ['linux', 'ubuntu', 'unix'],
    'AWS': ['aws', 'amazon web services'],
    'Azure': ['azure', 'microsoft azure'],
    'Google Cloud': ['gcp', 'google cloud'],
    'CI/CD': ['ci/cd', 'ci cd', 'jenkins', 'github actions', 'continuous integration'],
    'Networking': ['networking', 'tcp/ip', 'computer networks', 'network administration'],
    'Windows': ['windows', 'windows server'],
    'Troubleshooting': ['troubleshooting', 'technical support', 'help desk', 'helpdesk'],
    'Jira': ['jira'],
    'Agile': ['agile', 'scrum', 'kanban'],
    'Cybersecurity': ['cybersecurity', 'cyber security', 'information security', 'ethical hacking'],
    # Computer science basics
    'OOP': ['oop', 'object oriented programming', 'object-oriented programming', 'object oriented'],
    'Data Structures': ['data structures', 'algorithms', 'dsa'],
    # Testing
    'Testing': ['testing', 'manual testing', 'software testing', 'test cases', 'quality assurance', 'qa',
                'test automation'],
    'Selenium': ['selenium'],
    'Postman': ['postman'],
    'API Testing': ['api testing'],
    'Unit Testing': ['unit testing', 'pytest', 'unittest', 'junit'],
    'Bug Reporting': ['bug reporting', 'defect tracking', 'bug tracking'],
    # Data and AI
    'Data Analysis': ['data analysis', 'data analytics'],
    'Excel': ['excel', 'ms excel', 'microsoft excel', 'advanced excel', 'vlookup', 'pivot tables', 'pivot table'],
    'Google Sheets': ['google sheets'],
    'Power BI': ['power bi', 'powerbi'],
    'Tableau': ['tableau'],
    'Data Visualization': ['data visualization', 'data visualisation', 'dashboards', 'dashboard'],
    'Statistics': ['statistics', 'statistical analysis'],
    'Pandas': ['pandas'],
    'NumPy': ['numpy'],
    'Matplotlib': ['matplotlib', 'seaborn'],
    'Data Cleaning': ['data cleaning', 'data cleansing', 'data wrangling', 'etl'],
    'Machine Learning': ['machine learning', 'ml'],
    'scikit-learn': ['scikit-learn', 'sklearn'],
    'Deep Learning': ['deep learning', 'neural networks'],
    'TensorFlow': ['tensorflow', 'keras'],
    'PyTorch': ['pytorch'],
    'NLP': ['nlp', 'natural language processing'],
    # Design
    'Figma': ['figma'],
    'Wireframing': ['wireframing', 'wireframes', 'prototyping'],
    'UX Research': ['ux research', 'user research'],
    'UI Design': ['ui design', 'ui/ux', 'user interface design', 'ux design'],
    'Photoshop': ['photoshop', 'adobe photoshop'],
    # Marketing, finance, HR, business
    'SEO': ['seo', 'search engine optimization', 'search engine optimisation'],
    'Social Media': ['social media', 'social media marketing'],
    'Content Writing': ['content writing', 'copywriting', 'blogging'],
    'Google Analytics': ['google analytics', 'ga4'],
    'Email Marketing': ['email marketing'],
    'Accounting': ['accounting', 'bookkeeping', 'accounts payable', 'accounts receivable'],
    'Tally': ['tally', 'tally erp', 'tallyprime'],
    'GST': ['gst', 'taxation'],
    'Financial Analysis': ['financial analysis', 'financial modeling', 'financial modelling'],
    'Recruitment': ['recruitment', 'talent acquisition', 'sourcing candidates'],
    'MS Office': ['ms office', 'microsoft office', 'powerpoint', 'ms word'],
    'Requirement Analysis': ['requirement analysis', 'requirements gathering', 'business analysis',
                             'business requirements'],
    'Project Management': ['project management', 'pmp'],
    'SAP': ['sap'],
    'Salesforce': ['salesforce'],
    # Soft skills (only counted when written explicitly)
    'Communication': ['communication', 'communication skills', 'verbal communication', 'presentation skills'],
    'Documentation': ['documentation', 'technical writing'],
    'Problem Solving': ['problem solving', 'problem-solving', 'analytical skills', 'analytical thinking'],
    'Customer Service': ['customer service', 'customer support', 'client handling'],
    'Teamwork': ['teamwork', 'team player', 'collaboration'],
}

ALIAS_TO_CANONICAL = {}
for _canonical, _aliases in SKILL_CATALOG.items():
    ALIAS_TO_CANONICAL[_canonical.lower()] = _canonical
    for _alias in _aliases:
        ALIAS_TO_CANONICAL.setdefault(_alias.lower(), _canonical)


def _alias_pattern(alias):
    escaped = re.escape(alias).replace(r'\ ', r'[\s\-]+')
    return r'(?<![A-Za-z0-9+#.])' + escaped + r'(?![A-Za-z0-9+#])'


def _compile(names):
    ordered = sorted(set(names), key=len, reverse=True)
    return re.compile('|'.join(_alias_pattern(name) for name in ordered), re.IGNORECASE)


# Names that are ordinary words/letters: only their longer aliases ("r programming") count, never the bare name.
AMBIGUOUS = {'C', 'R', 'Go', 'Swift'}
_CATALOG_REGEX = {
    canonical: _compile(list(aliases) if canonical in AMBIGUOUS else [canonical.lower()] + list(aliases))
    for canonical, aliases in SKILL_CATALOG.items()
}
_EXTRA_REGEX_CACHE = {}


def canonical_name(name):
    """'js' -> 'JavaScript'. Unknown skills keep the spelling the user gave."""
    cleaned = ' '.join((name or '').split())
    return ALIAS_TO_CANONICAL.get(cleaned.lower(), cleaned)


def skill_key(name):
    return canonical_name(name).lower()


def extract_skills(text):
    """All catalogue skills that appear in the text (sorted list of canonical names)."""
    text = text or ''
    return sorted(canonical for canonical, regex in _CATALOG_REGEX.items() if regex.search(text))


def skill_present(text, name):
    """Is this skill (or one of its aliases) written in the text? Works for skills outside the catalogue too."""
    canonical = canonical_name(name)
    regex = _CATALOG_REGEX.get(canonical)
    if regex is None:
        regex = _EXTRA_REGEX_CACHE.get(canonical.lower())
        if regex is None:
            regex = _EXTRA_REGEX_CACHE[canonical.lower()] = _compile([canonical.lower()])
    return bool(regex.search(text or ''))


# ---------------------------------------------------------------- job keywords
STOPWORDS = set('''
about above ability able across after again against also analysis and any are around aspects assist based be been
before being below between both build building but can candidate candidates career careers client clients closely company
could day days demonstrated department description desirable detail details develop developing development different
document does done during duties each effective either employee employees end ensure environment equivalent etc excellent
experience experienced expected familiar field following from fresher freshers full good great growth have help high
highly ideal including industry information involved job join keep key knowledge large latest learn learning level like
looking maintain make manage many may meet more most must need needs new nice not offer opportunity opportunities
other our out over own part perform plus position preferred prior process processes provide provided qualification
qualifications range related relevant required requirements requires responsibilities responsibility responsible role
roles same should skills skill solid some strong such support take tasks team teams technical than that the their them
then there these they this those through time tools towards training under understand understanding until use used using
various very want well what when where which while who will with within without work working would year years you your
'''.split())

_WORD = re.compile(r'[A-Za-z][A-Za-z+#.\-]{2,}')


def _clean_word(word):
    return word.lower().strip('.-')


def stem(word):
    for suffix in ('ing', 'ed', 'es', 's'):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[:-len(suffix)]
    return word


def text_stems(text):
    return {stem(_clean_word(word)) for word in _WORD.findall(text or '')}


def jd_keywords(text, exclude_skills=(), limit=12):
    """The most frequent meaningful words of a job description that are not skills already counted."""
    skip = set()
    for skill in exclude_skills:
        skip.update(re.findall(r'[a-z]+', skill.lower()))
    counts = Counter(_clean_word(word) for word in _WORD.findall(text or ''))
    candidates = [(word, count) for word, count in counts.items()
                  if len(word) >= 5 and word not in STOPWORDS and word not in skip and word not in ALIAS_TO_CANONICAL]
    candidates.sort(key=lambda item: (-item[1], item[0]))
    return [word for word, _ in candidates[:limit]]
