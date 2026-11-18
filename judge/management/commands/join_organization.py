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

        if is_one_organization:
            organization_short_name = options['organizations']
            self.join_organization2(users_file, organization_short_name)
        else:
            organizations_file = options['organizations']
            self.join_organization1(users_file, organizations_file)

    def join_organization1(self, users_file, organizations_file):
        count = 0
        with open(users_file) as usernames, open(organizations_file) as organizations:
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

    def join_organization2(self, users_file, organization_short_name):
        short_name = organization_short_name.strip()

        try:
            organization = Organization.objects.get(short_name=short_name)

            count = 0
            with open(users_file) as usernames:
                for username in usernames:
                    username = username.strip()

                    try:
                        profile = Profile.objects.get(user__username=username)
                        profile.organizations.add(organization)
                        count += 1
                    except Profile.DoesNotExist:
                        self.stdout.write(self.style.ERROR(f'User profile {username} does not exist.'))

            if count > 0:
                self.stdout.write(self.style.SUCCESS(f'Successfully updated {count} users.'))
        except Organization.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'Organization {short_name} does not exist.'))
