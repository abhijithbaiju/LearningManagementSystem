from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import Profile, Class


class Command(BaseCommand):
    help = 'Create profiles for users who do not have one'

    def handle(self, *args, **options):
        users_without_profile = User.objects.filter(profile__isnull=True)
        count = 0
        
        # Get all available classes
        classes = list(Class.objects.all())
        class_index = 0
        
        for user in users_without_profile:
            # Assign class in round-robin fashion
            assigned_class = classes[class_index % len(classes)] if classes else None
            Profile.objects.create(user=user, role='teacher', class_assigned=assigned_class)
            count += 1
            class_name = assigned_class.name if assigned_class else "None"
            self.stdout.write(
                self.style.SUCCESS(f'Created profile for user: {user.username} (Class: {class_name})')
            )
            class_index += 1
        
        self.stdout.write(
            self.style.SUCCESS(f'\nTotal profiles created: {count}')
        )
