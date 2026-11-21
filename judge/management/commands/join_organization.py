from django.core.management import BaseCommand

from judge.models import Organization, Profile


class Command(BaseCommand):
    help = 'join organization'

    def add_arguments(self, parser):
        parser.add_argument('--one-org', dest='is_one_organization', action='store_true',
                            help='interpret organizations argument as a organization short name instead of a file of organizations')
        parser.add_argument('users', type=str, help='file with usernames (one per line)')
        parser.add_argument('organizations', type=str,
                            help='''file with organizations (one per line) or
                             organization shot name if --one-org argument is specified''')

    def handle(self, *args, **options):
        is_one_organization = options['is_one_organization']
        users_file = options['users']

        with open(users_file) as usernames:
            if is_one_organization:
                organization_short_name = options['organizations']

                def generate_org_short_name():
                    while True:
                        yield organization_short_name

                organizations = generate_org_short_name()
                self.join_organization(usernames, organizations)
            else:
                organizations_file = options['organizations']
                with open(organizations_file) as organizations:
                    self.join_organization(usernames, organizations)

    def join_organization(self, usernames, organizations):
        count = 0

        for username, organization in zip(usernames, organizations):
            username = username.strip()
            short_name = organization.strip()

            try:
                organization = Organization.objects.get(short_name=short_name)
                profile = Profile.objects.get(user__username=username)
                profile.organizations.add(organization)
                count += 1
            except Organization.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'Organization {short_name} does not exist.'))
            except Profile.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'User profile {username} does not exist.'))

        if count > 0:
            self.stdout.write(self.style.SUCCESS(f'Successfully updated {count} users.'))
