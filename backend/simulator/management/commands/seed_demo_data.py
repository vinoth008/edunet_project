from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.vehicles.models import Alert, SensorReading, Vehicle
from simulator.scenarios import generate_reading_payload

User = get_user_model()


class Command(BaseCommand):
    help = "Seed demo users (Owner, Driver, Service Centre, Admin), vehicles, and initial telemetry."

    def handle(self, *args, **options):
        users_spec = [
            ("owner@evintel.dev", "Vinoth EV Owner", "OWNER", "DemoPass123!"),
            ("driver@evintel.dev", "Arun EV Driver", "DRIVER", "DemoPass123!"),
            ("service@evintel.dev", "VoltCare Service Centre", "SERVICE_CENTRE", "DemoPass123!"),
            ("admin@evintel.dev", "System Admin", "ADMIN", "AdminPass123!"),
        ]
        created_users = {}
        for email, name, role, pwd in users_spec:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={"full_name": name, "role": role, "is_staff": role == "ADMIN", "is_superuser": role == "ADMIN"},
            )
            if created:
                user.set_password(pwd)
                user.save()
            created_users[role] = user

        owner = created_users["OWNER"]
        vehicles_spec = [
            {
                "name": "Nexon EV Long Range",
                "manufacturer": "Tata",
                "model": "Nexon.ev Empowered+ LR",
                "registration_no": "TN-29-EV-2026",
                "battery_capacity_kwh": 45.0,
                "nominal_voltage_v": 350.0,
                "baseline_efficiency_kwh_per_km": 0.145,
                "current_soc_pct": 76.0,
                "current_soh_pct": 95.4,
                "odometer_km": 14200.0,
                "charge_cycles": 210,
                "manufacture_year": 2024,
                "fast_charge_ratio": 0.22,
            },
            {
                "name": "Ioniq 5 Flagship",
                "manufacturer": "Hyundai",
                "model": "Ioniq 5 RWD 72.6 kWh",
                "registration_no": "KA-01-EV-9090",
                "battery_capacity_kwh": 72.6,
                "nominal_voltage_v": 400.0,
                "baseline_efficiency_kwh_per_km": 0.165,
                "current_soc_pct": 62.0,
                "current_soh_pct": 97.1,
                "odometer_km": 8450.0,
                "charge_cycles": 115,
                "manufacture_year": 2025,
                "fast_charge_ratio": 0.35,
            },
        ]

        for spec in vehicles_spec:
            v, created = Vehicle.objects.get_or_create(
                registration_no=spec["registration_no"],
                defaults={**spec, "owner": owner},
            )
            if created:
                for i in range(12):
                    tag = "NORMAL" if i < 10 else "NORMAL"
                    payload = generate_reading_payload(v, tag)
                    SensorReading.objects.create(vehicle=v, **payload)
                    v.current_soc_pct = payload["soc_pct"]
                v.save(update_fields=["current_soc_pct"])
                Alert.objects.create(
                    vehicle=v,
                    user=owner,
                    alert_type=Alert.AlertType.CHARGING,
                    severity=Alert.Severity.INFO,
                    title=f"Off-peak charging window tonight for {v.name}",
                    message="Schedule charging between 00:00 and 06:00 to save ~28% vs standard tariff.",
                )

        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))
        self.stdout.write("Demo Owner login: owner@evintel.dev / DemoPass123!")
        self.stdout.write("Demo Admin login: admin@evintel.dev / AdminPass123!")
