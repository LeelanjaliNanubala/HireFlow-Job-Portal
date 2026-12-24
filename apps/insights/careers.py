"""Entry-level role catalogue for career guidance. Hand-written general guidance, not a prediction of jobs or pay."""
from .skills import skill_key

TRACKS = [
    ('data', 'Data & Analytics'),
    ('web', 'Web & Software Development'),
    ('testing', 'Software Testing / QA'),
    ('cloud', 'Cloud, DevOps & Systems'),
    ('ai', 'AI & Machine Learning'),
    ('support', 'IT Support & Operations'),
    ('design', 'UI/UX & Design'),
    ('marketing', 'Digital Marketing'),
    ('business', 'Business & Operations'),
    ('finance', 'Finance & Accounting'),
    ('hr', 'HR & Recruitment'),
]
TRACK_LABELS = dict(TRACKS)

ROLES = [
    {
        'key': 'junior-data-analyst', 'title': 'Junior Data Analyst', 'track': 'data',
        'summary': 'Collect, clean and analyse data to answer business questions and build simple reports.',
        'required': ['SQL', 'Excel', 'Python'], 'nice': ['Power BI', 'Tableau', 'Statistics', 'Pandas', 'Data Visualization'],
        'learn': ['SQL joins, GROUP BY and window functions', 'Excel pivot tables and lookups', 'Python with Pandas for cleaning data',
                  'A dashboard tool (Power BI or Tableau)', 'Basic statistics: averages, spread, correlation'],
        'projects': ['Analyse a public sales or COVID dataset in SQL and write 5 findings', 'Build a Power BI/Excel dashboard for a small business case',
                     'Clean a messy CSV with Pandas and document each step'],
        'roadmap': ['Weeks 1-3: SQL basics and joins', 'Weeks 4-5: Excel for analysis', 'Weeks 6-8: Python and Pandas',
                    'Weeks 9-10: one dashboard project', 'Weeks 11-12: publish projects on GitHub and update your resume'],
        'job_keywords': ['data analyst', 'analyst', 'reporting'],
    },
    {
        'key': 'reporting-analyst', 'title': 'Reporting Analyst', 'track': 'data',
        'summary': 'Prepare regular reports and dashboards so teams can track performance.',
        'required': ['Excel', 'SQL'], 'nice': ['Power BI', 'Tableau', 'Data Visualization', 'Documentation'],
        'learn': ['Advanced Excel: pivot tables, charts, lookups', 'SQL for report queries', 'Dashboard design basics',
                  'Writing clear report notes'],
        'projects': ['Create a monthly sales report in Excel with charts', 'Build a dashboard with filters in Power BI'],
        'roadmap': ['Weeks 1-3: Advanced Excel', 'Weeks 4-6: SQL reporting queries', 'Weeks 7-9: a dashboard tool',
                    'Weeks 10-12: two portfolio reports'],
        'job_keywords': ['reporting', 'mis', 'analyst'],
    },
    {
        'key': 'business-analyst-trainee', 'title': 'Business Analyst Trainee', 'track': 'business',
        'summary': 'Understand business needs, write requirements and work between users and technical teams.',
        'required': ['Excel', 'Communication', 'Requirement Analysis'], 'nice': ['SQL', 'Documentation', 'Problem Solving', 'Agile', 'Jira'],
        'learn': ['Writing user stories and requirements', 'Process mapping (flowcharts)', 'SQL basics', 'Agile and Scrum basics',
                  'Presenting findings clearly'],
        'projects': ['Document requirements for a simple app (user stories + flowchart)', 'Analyse a case study and present recommendations'],
        'roadmap': ['Weeks 1-2: requirements and user stories', 'Weeks 3-4: process mapping', 'Weeks 5-7: SQL basics',
                    'Weeks 8-10: Agile/Jira basics', 'Weeks 11-12: two case-study write-ups'],
        'job_keywords': ['business analyst', 'analyst trainee', 'operations'],
    },
    {
        'key': 'data-operations-associate', 'title': 'Data Operations Associate', 'track': 'business',
        'summary': 'Keep business data accurate: entering, checking, cleaning and reporting on records.',
        'required': ['Excel', 'Data Cleaning'], 'nice': ['SQL', 'Google Sheets', 'Documentation', 'Communication'],
        'learn': ['Excel data validation and cleaning', 'SQL SELECT and filtering', 'Documenting data processes', 'Attention to detail checks'],
        'projects': ['Clean and standardise a messy customer list in Excel', 'Write a short data-quality checklist'],
        'roadmap': ['Weeks 1-3: Excel cleaning tools', 'Weeks 4-6: SQL basics', 'Weeks 7-8: data quality checks', 'Weeks 9-10: a documented cleaning project'],
        'job_keywords': ['data operations', 'data entry', 'operations associate'],
    },
    {
        'key': 'junior-python-django-developer', 'title': 'Junior Python / Django Developer', 'track': 'web',
        'summary': 'Build and maintain web applications and APIs with Python and Django.',
        'required': ['Python', 'Django', 'SQL', 'Git'], 'nice': ['REST API', 'HTML', 'CSS', 'JavaScript', 'MySQL', 'Unit Testing'],
        'learn': ['Python OOP', 'Django models, views and templates', 'SQL and database design', 'Git and GitHub workflow',
                  'REST APIs with Django REST Framework', 'Writing tests'],
        'projects': ['A blog or job-board website with login', 'A REST API with token authentication and tests', 'Deploy one project online'],
        'roadmap': ['Weeks 1-3: Python and OOP', 'Weeks 4-7: Django basics', 'Weeks 8-9: databases and SQL', 'Weeks 10-11: REST API project',
                    'Week 12: Git, tests and resume update'],
        'job_keywords': ['python', 'django', 'backend'],
    },
    {
        'key': 'frontend-developer-trainee', 'title': 'Frontend Developer Trainee', 'track': 'web',
        'summary': 'Create responsive user interfaces for websites and web apps.',
        'required': ['HTML', 'CSS', 'JavaScript'], 'nice': ['Bootstrap', 'React', 'Git', 'Figma', 'TypeScript'],
        'learn': ['Semantic HTML and accessibility', 'Responsive CSS (flexbox, grid)', 'Modern JavaScript (ES6)', 'A framework such as React',
                  'Git basics'],
        'projects': ['A responsive portfolio website', 'A to-do or weather app that calls a public API', 'Clone one landing page'],
        'roadmap': ['Weeks 1-3: HTML and CSS', 'Weeks 4-7: JavaScript', 'Weeks 8-10: React or Bootstrap project', 'Weeks 11-12: publish and document projects'],
        'job_keywords': ['frontend', 'front-end', 'web developer', 'ui developer'],
    },
    {
        'key': 'java-developer-trainee', 'title': 'Java Developer Trainee', 'track': 'web',
        'summary': 'Write and test Java applications and services under guidance.',
        'required': ['Java', 'OOP', 'SQL'], 'nice': ['Spring Boot', 'Git', 'Data Structures', 'REST API', 'Unit Testing'],
        'learn': ['Core Java and OOP', 'Collections and exceptions', 'JDBC / SQL', 'Spring Boot basics', 'JUnit testing'],
        'projects': ['A library or bank management console app', 'A Spring Boot REST API with a database'],
        'roadmap': ['Weeks 1-4: Core Java and OOP', 'Weeks 5-6: SQL and JDBC', 'Weeks 7-10: Spring Boot', 'Weeks 11-12: project and tests'],
        'job_keywords': ['java', 'software engineer trainee', 'developer trainee'],
    },
    {
        'key': 'qa-test-engineer-trainee', 'title': 'QA / Software Test Engineer Trainee', 'track': 'testing',
        'summary': 'Test software, write test cases and report bugs so releases are reliable.',
        'required': ['Testing', 'SQL'], 'nice': ['Postman', 'Selenium', 'Bug Reporting', 'API Testing', 'Git', 'Jira'],
        'learn': ['Test case design', 'Bug reporting in Jira', 'SQL for checking data', 'API testing with Postman', 'Selenium basics'],
        'projects': ['Write 30 test cases for a public website and log bugs', 'Test a public REST API with a Postman collection'],
        'roadmap': ['Weeks 1-2: testing basics', 'Weeks 3-5: test cases and bug reports', 'Weeks 6-7: SQL basics', 'Weeks 8-10: Postman API testing',
                    'Weeks 11-12: simple Selenium script'],
        'job_keywords': ['qa', 'test engineer', 'testing', 'quality'],
    },
    {
        'key': 'junior-devops-cloud-associate', 'title': 'Junior Cloud / DevOps Associate', 'track': 'cloud',
        'summary': 'Help run servers, deployments and cloud services.',
        'required': ['Linux', 'Git'], 'nice': ['AWS', 'Docker', 'CI/CD', 'Networking', 'Shell Scripting', 'Python'],
        'learn': ['Linux command line', 'Networking basics', 'Git workflows', 'Docker containers', 'One cloud platform (AWS or Azure) fundamentals', 'CI/CD basics'],
        'projects': ['Deploy a small web app on a cloud VM', 'Containerise an app with Docker', 'Create a CI pipeline that runs tests'],
        'roadmap': ['Weeks 1-3: Linux and networking', 'Weeks 4-5: Git', 'Weeks 6-8: Docker', 'Weeks 9-11: cloud fundamentals', 'Week 12: CI/CD project'],
        'job_keywords': ['devops', 'cloud', 'system administrator', 'sysadmin'],
    },
    {
        'key': 'junior-ml-ai-trainee', 'title': 'Junior ML / AI Trainee', 'track': 'ai',
        'summary': 'Support teams building machine-learning models: preparing data, training and evaluating.',
        'required': ['Python', 'Machine Learning', 'Statistics'], 'nice': ['Pandas', 'NumPy', 'scikit-learn', 'SQL', 'Deep Learning', 'Matplotlib'],
        'learn': ['Python, NumPy and Pandas', 'Statistics and probability basics', 'scikit-learn models and evaluation', 'Data cleaning', 'Intro to deep learning'],
        'projects': ['House-price or churn prediction with scikit-learn', 'A text classifier on a small public dataset', 'Explain your model results in a short report'],
        'roadmap': ['Weeks 1-3: Python data stack', 'Weeks 4-5: statistics', 'Weeks 6-9: ML with scikit-learn', 'Weeks 10-12: two end-to-end projects'],
        'job_keywords': ['machine learning', 'ml', 'ai', 'data scientist trainee'],
    },
    {
        'key': 'technical-support-associate', 'title': 'Technical Support Associate', 'track': 'support',
        'summary': 'Help users solve software, hardware and network problems.',
        'required': ['Troubleshooting', 'Communication'], 'nice': ['Windows', 'Networking', 'Linux', 'SQL', 'Customer Service', 'Documentation'],
        'learn': ['Windows and Linux basics', 'Networking basics (IP, DNS, Wi-Fi)', 'Ticketing tools', 'Clear written and spoken communication', 'Writing help articles'],
        'projects': ['Write 5 troubleshooting guides for common problems', 'Set up a small home lab network and document it'],
        'roadmap': ['Weeks 1-3: OS and hardware basics', 'Weeks 4-6: networking basics', 'Weeks 7-8: ticketing and documentation', 'Weeks 9-10: communication practice'],
        'job_keywords': ['support', 'help desk', 'service desk', 'technical support'],
    },
    {
        'key': 'ui-ux-design-trainee', 'title': 'UI/UX Design Trainee', 'track': 'design',
        'summary': 'Design screens and flows that are easy and pleasant to use.',
        'required': ['Figma', 'Wireframing'], 'nice': ['UX Research', 'UI Design', 'HTML', 'CSS', 'Photoshop'],
        'learn': ['Figma basics', 'Wireframing and prototyping', 'User research basics', 'Design systems and accessibility', 'HTML/CSS basics to talk to developers'],
        'projects': ['Redesign one screen of an app you use and explain why', 'Design a 5-screen mobile app prototype in Figma'],
        'roadmap': ['Weeks 1-3: design principles and Figma', 'Weeks 4-6: wireframes and prototypes', 'Weeks 7-9: user research', 'Weeks 10-12: portfolio case studies'],
        'job_keywords': ['ui', 'ux', 'designer', 'design'],
    },
    {
        'key': 'digital-marketing-executive', 'title': 'Digital Marketing Executive (Entry level)', 'track': 'marketing',
        'summary': 'Plan and run online campaigns, content and social media.',
        'required': ['SEO', 'Social Media', 'Content Writing'], 'nice': ['Google Analytics', 'Email Marketing', 'Excel', 'Communication'],
        'learn': ['SEO basics', 'Social media content planning', 'Writing for the web', 'Google Analytics reports', 'Email campaigns'],
        'projects': ['Grow a small blog or page for 8 weeks and report the results', 'Write an SEO plan for a local business'],
        'roadmap': ['Weeks 1-3: SEO and content', 'Weeks 4-6: social media planning', 'Weeks 7-9: analytics', 'Weeks 10-12: one campaign case study'],
        'job_keywords': ['digital marketing', 'seo', 'social media', 'content'],
    },
    {
        'key': 'junior-accountant', 'title': 'Junior Accountant / Finance Executive', 'track': 'finance',
        'summary': 'Record transactions, prepare statements and support audits and tax filing.',
        'required': ['Accounting', 'Excel'], 'nice': ['Tally', 'GST', 'Financial Analysis', 'MS Office', 'Communication'],
        'learn': ['Bookkeeping and double entry', 'Tally or a similar accounting package', 'GST basics', 'Excel for finance', 'Reading financial statements'],
        'projects': ['Record one month of sample transactions in Tally', 'Build an Excel budget vs actual tracker'],
        'roadmap': ['Weeks 1-3: bookkeeping', 'Weeks 4-6: Tally', 'Weeks 7-8: GST basics', 'Weeks 9-12: Excel finance projects'],
        'job_keywords': ['accountant', 'accounts', 'finance executive', 'accounting'],
    },
    {
        'key': 'hr-recruitment-trainee', 'title': 'HR / Recruitment Trainee', 'track': 'hr',
        'summary': 'Support hiring: sourcing, screening, scheduling interviews and keeping records.',
        'required': ['Communication', 'Recruitment'], 'nice': ['Excel', 'MS Office', 'Documentation', 'Social Media'],
        'learn': ['The hiring process end to end', 'Sourcing on job portals', 'Screening and interview scheduling', 'Excel trackers', 'Professional email writing'],
        'projects': ['Create a hiring tracker in Excel', 'Write 3 job descriptions and a screening checklist'],
        'roadmap': ['Weeks 1-2: hiring process', 'Weeks 3-5: sourcing and screening', 'Weeks 6-8: Excel tracking', 'Weeks 9-10: communication practice'],
        'job_keywords': ['hr', 'recruiter', 'recruitment', 'talent acquisition'],
    },
]


def candidate_keys(skills):
    return {skill_key(name) for name in skills}


def recommend(skills, interests=(), preferred_text='', limit=6):
    """Rank roles. fit = 70 x core skills + 10 x nice-to-have skills + 20 x stated interest/preferred role.

    Only information given by the candidate (skills, interests, preferred roles) is used."""
    have = candidate_keys(skills)
    interests = set(interests or [])
    preferred = (preferred_text or '').lower()
    results = []
    for role in ROLES:
        required = role['required']
        nice = role['nice']
        have_req = [s for s in required if skill_key(s) in have]
        miss_req = [s for s in required if skill_key(s) not in have]
        have_nice = [s for s in nice if skill_key(s) in have]
        miss_nice = [s for s in nice if skill_key(s) not in have]
        interest_hit = role['track'] in interests
        title_hit = bool(preferred) and any(word and word in preferred for word in
                                            [role['title'].lower()] + [k for k in role['job_keywords'] if len(k) > 3])
        req_cov = len(have_req) / len(required)
        nice_cov = len(have_nice) / len(nice) if nice else 0
        fit = round(70 * req_cov + 10 * nice_cov + (20 if (interest_hit or title_hit) else 0))
        reasons = []
        if have_req:
            reasons.append('You already list ' + ', '.join(have_req) + ' - core skills for this role.')
        if have_nice:
            reasons.append('Useful extras you have: ' + ', '.join(have_nice) + '.')
        if interest_hit:
            reasons.append(f'You selected the interest "{TRACK_LABELS[role["track"]]}".')
        if title_hit:
            reasons.append('It matches a role you said you prefer.')
        results.append({
            'role': role, 'fit': fit, 'have_required': have_req, 'missing_required': miss_req,
            'have_nice': have_nice, 'missing_nice': miss_nice, 'reasons': reasons,
            'interest': interest_hit or title_hit,
        })
    # Show only roles with some signal from the candidate.
    results = [item for item in results if item['have_required'] or item['have_nice'] or item['interest']]
    results.sort(key=lambda item: (-item['fit'], item['role']['title']))
    return results[:limit]
