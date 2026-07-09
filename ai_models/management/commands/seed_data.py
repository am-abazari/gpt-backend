from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from ai_models.models import AIModel
from assistants.models import Assistant
from subscriptions.models import SubscriptionPlan

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed the database with initial AI models, subscription plans and public assistants.'

    def handle(self, *args, **options):
        models_data = [
            {'name': 'GPT-3.5', 'provider': 'OpenAI', 'requires_premium': False,
             'description': 'Fast general-purpose model available to all users.'},
            {'name': 'GPT-4', 'provider': 'OpenAI', 'requires_premium': True,
             'description': 'Most capable OpenAI model, premium users only.'},
            {'name': 'Claude-3', 'provider': 'Anthropic', 'requires_premium': True,
             'description': 'Anthropic flagship model, premium users only.'},
        ]
        for data in models_data:
            obj, created = AIModel.objects.get_or_create(name=data['name'], defaults=data)
            self.stdout.write(f'AIModel {obj.name}: {"created" if created else "exists"}')

        plans_data = [
            {'name': 'Free', 'plan_type': SubscriptionPlan.PlanType.FREE, 'price': 0,
             'daily_message_quota': 50, 'description': 'Basic models, 50 messages/day.'},
            {'name': 'Premium Monthly', 'plan_type': SubscriptionPlan.PlanType.PREMIUM, 'price': 199000,
             'daily_message_quota': None, 'description': 'All models, unlimited daily messages.'},
        ]
        for data in plans_data:
            obj, created = SubscriptionPlan.objects.get_or_create(name=data['name'], defaults=data)
            self.stdout.write(f'Plan {obj.name}: {"created" if created else "exists"}')

        assistant_data = {
            'title': 'دستیار عمومی',
            'description': 'دستیار پیش‌فرض سیستم برای گفتگوی عمومی.',
            'system_prompt': 'You are a helpful, general-purpose assistant.',
            'is_public': True,
            'created_by': None,
        }
        obj, created = Assistant.objects.get_or_create(
            title=assistant_data['title'], defaults=assistant_data
        )
        self.stdout.write(f'Assistant (id={obj.id}): {"created" if created else "exists"}')

        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(username='admin', email='admin@example.com', password='AdminPass123')
            self.stdout.write('Superuser "admin" created (password: AdminPass123)')
        else:
            self.stdout.write('Superuser "admin" already exists')

        self.stdout.write(self.style.SUCCESS('Seeding complete.'))
