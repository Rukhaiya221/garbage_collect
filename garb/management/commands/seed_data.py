from django.core.management.base import BaseCommand

from garb.models import CollectionPoint


class Command(BaseCommand):
    help = 'Seed sample collection points for the waste management system'

    def handle(self, *args, **options):
        points = [
            {
                'name': 'Connaught Place Bin A',
                'address': 'Connaught Place, New Delhi, India',
                'latitude': 28.6315,
                'longitude': 77.2167,
            },
            {
                'name': 'India Gate Collection Point',
                'address': 'India Gate, Rajpath, New Delhi, India',
                'latitude': 28.6129,
                'longitude': 77.2295,
            },
            {
                'name': 'Karol Bagh Market Bin',
                'address': 'Karol Bagh, New Delhi, India',
                'latitude': 28.6519,
                'longitude': 77.1909,
            },
            {
                'name': 'Lajpat Nagar Central',
                'address': 'Lajpat Nagar, New Delhi, India',
                'latitude': 28.5677,
                'longitude': 77.2431,
            },
            {
                'name': 'Saket District Centre',
                'address': 'Saket, New Delhi, India',
                'latitude': 28.5244,
                'longitude': 77.2066,
            },
            {
                'name': 'Dwarka Sector 10',
                'address': 'Dwarka Sector 10, New Delhi, India',
                'latitude': 28.5921,
                'longitude': 77.0460,
            },
        ]

        created = 0
        for data in points:
            _, was_created = CollectionPoint.objects.get_or_create(
                name=data['name'],
                defaults=data,
            )
            if was_created:
                created += 1

        self.stdout.write(self.style.SUCCESS(
            f'Seeded {created} new collection points ({CollectionPoint.objects.count()} total).'
        ))
