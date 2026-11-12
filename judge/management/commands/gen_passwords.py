import random

from django.core.management import BaseCommand

consonants = 'bcdfghjkmnprstvwxyz'
vowels = 'aeu'
digits = '23456789'
others = '!/*-+'


def random_word():
    letters = ''.join(random.choice(consonants) + random.choice(vowels) for _ in range(3))
    other = ''.join(random.choice(others + digits) for _ in range(2))
    return letters + other


class Command(BaseCommand):
    help = 'generate passwords'

    def add_arguments(self, parser):
        parser.add_argument('total', type=int, help='number of passwords to generate')

    def handle(self, *args, **options):
        total = options['total']

        for _ in range(total):
            print(random_word())
