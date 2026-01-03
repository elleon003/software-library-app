from django.core.management.base import BaseCommand
from library.models import Category


class Command(BaseCommand):
    help = 'Seed initial global software categories'

    def handle(self, *args, **options):
        categories = [
            {
                'name': 'Design Tools',
                'icon': '🎨',
                'color': '#f59e0b',
                'description': 'Graphic design, UI/UX, and creative software'
            },
            {
                'name': 'Productivity',
                'icon': '⚡',
                'color': '#10b981',
                'description': 'Task management, note-taking, and workflow tools'
            },
            {
                'name': 'Development',
                'icon': '💻',
                'color': '#3b82f6',
                'description': 'Code editors, version control, and developer tools'
            },
            {
                'name': 'Marketing',
                'icon': '📢',
                'color': '#ec4899',
                'description': 'Email marketing, social media, and analytics'
            },
            {
                'name': 'Communication',
                'icon': '💬',
                'color': '#8b5cf6',
                'description': 'Team chat, video conferencing, and collaboration'
            },
            {
                'name': 'Finance',
                'icon': '💰',
                'color': '#14b8a6',
                'description': 'Accounting, invoicing, and financial management'
            },
            {
                'name': 'CRM & Sales',
                'icon': '📊',
                'color': '#06b6d4',
                'description': 'Customer relationship management and sales tools'
            },
            {
                'name': 'Security',
                'icon': '🔒',
                'color': '#6366f1',
                'description': 'Password managers, VPNs, and security software'
            },
            {
                'name': 'Cloud Storage',
                'icon': '☁️',
                'color': '#0ea5e9',
                'description': 'File storage and backup solutions'
            },
            {
                'name': 'Project Management',
                'icon': '📋',
                'color': '#a855f7',
                'description': 'Project planning and team coordination'
            },
            {
                'name': 'Analytics',
                'icon': '📈',
                'color': '#f97316',
                'description': 'Data analysis and business intelligence'
            },
            {
                'name': 'Content Creation',
                'icon': '✏️',
                'color': '#ef4444',
                'description': 'Video editing, writing, and content tools'
            },
            {
                'name': 'HR & Recruiting',
                'icon': '👥',
                'color': '#84cc16',
                'description': 'Human resources and talent management'
            },
            {
                'name': 'E-commerce',
                'icon': '🛒',
                'color': '#f43f5e',
                'description': 'Online store platforms and payment processing'
            },
            {
                'name': 'Documentation',
                'icon': '📖',
                'color': '#6366f1',
                'description': 'Knowledge bases and documentation tools'
            },
            {
                'name': 'Other',
                'icon': '📦',
                'color': '#64748b',
                'description': 'Miscellaneous software and tools'
            },
        ]

        created_count = 0
        updated_count = 0

        for category_data in categories:
            category, created = Category.objects.update_or_create(
                name=category_data['name'],
                defaults={
                    'icon': category_data['icon'],
                    'color': category_data['color'],
                    'description': category_data['description']
                }
            )

            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Created category: {category.name}')
                )
            else:
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f'↻ Updated category: {category.name}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\nSeeding complete: {created_count} created, {updated_count} updated'
            )
        )
