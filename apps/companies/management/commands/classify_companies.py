"""Suggest IT / Non-IT for companies that have no sector yet, using the free-text "industry" field.

    python manage.py classify_companies            # dry run: only prints what it WOULD do (changes nothing)
    python manage.py classify_companies --apply    # saves the suggestions

Only companies with an empty sector are touched, and only when the industry text clearly says IT or Non-IT.
Everything else is left empty so you can decide yourself (recruiters can also set it on their company page).
"""
import re

from django.core.management.base import BaseCommand

from apps.companies.models import Company

IT_WORDS = re.compile(r'\b(software|it|information technology|technology|tech|saas|cloud|cyber\w*|data|ai|'
                      r'artificial intelligence|machine learning|internet|web|app|apps|digital|devops|'
                      r'computer\w*|telecom\w*|it services|e-?commerce platform)\b', re.I)
NON_IT_WORDS = re.compile(r'\b(manufactur\w*|retail|education|school|college|health\w*|hospital|pharma\w*|bank\w*|'
                          r'finance|insurance|hospitality|hotel\w*|restaurant|logistics|transport\w*|construction|'
                          r'real estate|agricultur\w*|automobile|automotive|textile|media|marketing|consulting|'
                          r'legal|food|travel|energy|mining)\b', re.I)


class Command(BaseCommand):
    help = 'Suggest IT / Non-IT for companies without a sector (dry run unless --apply is given).'

    def add_arguments(self, parser):
        parser.add_argument('--apply', action='store_true', help='Save the suggestions to the database.')

    def handle(self, *args, **options):
        changed = skipped = 0
        for company in Company.objects.filter(sector=''):
            text = company.industry or ''
            is_it, is_non_it = bool(IT_WORDS.search(text)), bool(NON_IT_WORDS.search(text))
            if is_it == is_non_it:  # neither or both: not clear enough
                skipped += 1
                self.stdout.write(f'  skip   {company.name!r} (industry: {text!r}) - decide manually')
                continue
            sector = Company.Sector.IT if is_it else Company.Sector.NON_IT
            self.stdout.write(f'  {sector.label:6} {company.name!r} (industry: {text!r})')
            if options['apply']:
                company.sector = sector
                company.save(update_fields=['sector', 'updated_at'])
            changed += 1
        mode = 'Saved' if options['apply'] else 'Would save (dry run, use --apply)'
        self.stdout.write(self.style.SUCCESS(f'{mode}: {changed} companies. Left unclassified: {skipped}.'))
