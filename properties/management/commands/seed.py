from django.core.management.base import BaseCommand
from properties.models import Property, Area
from inspectors.models import Inspector
from templates_app.models import InspectionTemplate, ChecklistItem


class Command(BaseCommand):
    help = 'Seeds the database with demo data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Clearing existing data...')
        ChecklistItem.objects.all().delete()
        InspectionTemplate.objects.all().delete()
        Area.objects.all().delete()
        Property.objects.all().delete()
        Inspector.objects.all().delete()

        self.stdout.write('Creating properties...')
        studio_a = Property.objects.create(name='Studio A', address='12 Creative Lane, London, E1 6RF')
        studio_b = Property.objects.create(name='Studio B', address='45 Warehouse Road, London, E2 8TH')

        Area.objects.bulk_create([
            Area(property=studio_a, name='Reception'),
            Area(property=studio_a, name='Kitchen'),
            Area(property=studio_a, name='Main Hall'),
            Area(property=studio_a, name='Bathroom'),
            Area(property=studio_a, name='Storage Room'),
            Area(property=studio_b, name='Reception'),
            Area(property=studio_b, name='Kitchen'),
            Area(property=studio_b, name='Main Hall'),
            Area(property=studio_b, name='Bathroom'),
            Area(property=studio_b, name='Storage Room'),
        ])

        self.stdout.write('Creating inspectors...')
        Inspector.objects.bulk_create([
            Inspector(name='James Patel'),
            Inspector(name='Sarah Okonkwo'),
            Inspector(name='Mike Thompson'),
        ])

        self.stdout.write('Creating template...')
        template = InspectionTemplate.objects.create(name='Standard Building Inspection')

        ChecklistItem.objects.bulk_create([
            # Cleanliness
            ChecklistItem(template=template, label='Floors are clean and free of debris', category='Cleanliness', order=1),
            ChecklistItem(template=template, label='Surfaces and countertops are wiped down', category='Cleanliness', order=2),
            ChecklistItem(template=template, label='Bins emptied and replaced with fresh liners', category='Cleanliness', order=3),
            # Condition
            ChecklistItem(template=template, label='Walls and paintwork in good condition', category='Condition', order=4),
            ChecklistItem(template=template, label='Furniture and fixtures undamaged', category='Condition', order=5),
            ChecklistItem(template=template, label='Windows and doors functioning correctly', category='Condition', order=6),
            # Safety
            ChecklistItem(template=template, label='Fire exits are clear and unobstructed', category='Safety', order=7),
            ChecklistItem(template=template, label='Smoke detectors present and indicator light active', category='Safety', order=8),
            ChecklistItem(template=template, label='No visible trip hazards or exposed wiring', category='Safety', order=9),
        ])

        self.stdout.write(self.style.SUCCESS('✅ Seed complete!'))