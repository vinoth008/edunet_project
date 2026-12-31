from django.core.management.base import BaseCommand

from apps.vehicles.models import SensorReading, Vehicle
from simulator.scenarios import SCENARIOS, generate_reading_payload


class Command(BaseCommand):
    help = "Generate simulated EV sensor readings for active vehicles."

    def add_arguments(self, parser):
        parser.add_argument("--scenario", type=str, default="NORMAL", choices=list(SCENARIOS.keys()))
        parser.add_argument("--count", type=int, default=5)

    def handle(self, *args, **options):
        scenario = options["scenario"].upper()
        count = options["count"]
        vehicles = Vehicle.objects.filter(is_active=True)
        if not vehicles.exists():
            self.stdout.write(self.style.WARNING("No active vehicles found. Run seed_demo_data first."))
            return
        total = 0
        for vehicle in vehicles:
            for _ in range(count):
                payload = generate_reading_payload(vehicle, scenario)
                SensorReading.objects.create(vehicle=vehicle, **payload)
                vehicle.current_soc_pct = payload["soc_pct"]
                total += 1
            vehicle.save(update_fields=["current_soc_pct", "updated_at"])
        self.stdout.write(self.style.SUCCESS(f"Created {total} simulated readings ({scenario})."))
