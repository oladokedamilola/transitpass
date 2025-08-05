import os
import django
import json
import shutil
from datetime import datetime

# Django setup
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bus_pass_system.settings")
django.setup()

from accounts.models import IdentityRecord, LicenseRecord
from transport.models import Route, Bus, TravelUpdate
from django.contrib.auth import get_user_model

User = get_user_model()

# Optional: colored output (requires termcolor)
try:
    from termcolor import colored
except ImportError:
    def colored(text, color, attrs=None): return text


def import_identity_records(json_file_path):
    print(colored("\n🔍 Importing Identity Records...", "cyan"))
    total, success, skipped, failed = 0, 0, 0, 0

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(colored(f"❌ Failed to load identity JSON file: {e}", "red"))
        return

    for record in data:
        total += 1
        try:
            obj, created = IdentityRecord.objects.update_or_create(
                id_number=record['id_number'],
                defaults={
                    'id_type': record['id_type'],
                    'first_name': record['first_name'],
                    'last_name': record['last_name'],
                    'middle_name': record.get('middle_name') or None,
                    'gender': record['gender'],
                    'date_of_birth': datetime.strptime(record['date_of_birth'], "%Y-%m-%d").date(),
                }
            )
            if created:
                print(colored(f"✅ Created: {obj.id_number} ({obj.first_name} {obj.last_name})", "green"))
                success += 1
            else:
                print(colored(f"🔄 Updated: {obj.id_number} ({obj.first_name} {obj.last_name})", "yellow"))
                skipped += 1
        except Exception as e:
            print(colored(f"❌ Error on {record.get('id_number')}: {e}", "red"))
            failed += 1

    print(colored("\n📊 Identity Records Summary", "blue"))
    print(f" - Total processed: {total}")
    print(colored(f" - Created: {success}", "green"))
    print(colored(f" - Updated: {skipped}", "yellow"))
    print(colored(f" - Failed: {failed}", "red"))


def import_license_records(json_file_path):
    print(colored("\n🔍 Importing License Records...", "cyan"))
    total, inserted, skipped, failed = 0, 0, 0, 0

    try:
        with open(json_file_path, "r", encoding="utf-8") as f:
            license_data = json.load(f)
    except Exception as e:
        print(colored(f"❌ Failed to load license JSON file: {e}", "red"))
        return

    for record in license_data:
        total += 1
        try:
            record["date_of_birth"] = datetime.strptime(record["date_of_birth"], "%Y-%m-%d").date()
        except (ValueError, KeyError) as e:
            print(colored(f"⚠️ Skipping license {record.get('license_number')} (invalid date): {e}", "magenta"))
            failed += 1
            continue

        try:
            obj, created = LicenseRecord.objects.get_or_create(
                license_number=record["license_number"],
                defaults=record
            )
            if created:
                print(colored(f"✅ Inserted: {obj.license_number}", "green"))
                inserted += 1
            else:
                print(colored(f"⏭️ Skipped (exists): {obj.license_number}", "yellow"))
                skipped += 1
        except Exception as e:
            print(colored(f"❌ Failed on {record.get('license_number')}: {e}", "red"))
            failed += 1

    print(colored("\n📊 License Records Summary", "blue"))
    print(f" - Total processed: {total}")
    print(colored(f" - Inserted: {inserted}", "green"))
    print(colored(f" - Skipped: {skipped}", "yellow"))
    print(colored(f" - Failed: {failed}", "red"))


def import_routes_and_buses(json_file_path):
    print(colored("\n🚍 Importing Routes and Buses...", "cyan"))
    total_routes, total_buses = 0, 0

    try:
        with open(json_file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(colored(f"❌ Failed to load routes/buses JSON file: {e}", "red"))
        return

    # Import routes
    for route_data in data.get("routes", []):
        try:
            route, created = Route.objects.get_or_create(
                name=route_data["name"],
                defaults={
                    "description": route_data.get("description", ""),
                    "stops": route_data.get("stops", "")
                }
            )
            status = "✅ Created" if created else "⏭️ Skipped (exists)"
            print(colored(f"{status}: Route '{route.name}'", "green" if created else "yellow"))
            total_routes += 1
        except Exception as e:
            print(colored(f"❌ Error adding route {route_data.get('name')}: {e}", "red"))

    # Import buses
    for bus_data in data.get("buses", []):
        try:
            route = Route.objects.get(name=bus_data["route_name"])
            bus, created = Bus.objects.get_or_create(
                plate_number=bus_data["plate_number"],
                defaults={
                    "capacity": bus_data["capacity"],
                    "route": route,
                    "driver": None
                }
            )
            status = "✅ Created" if created else "⏭️ Skipped (exists)"
            print(colored(f"{status}: Bus {bus.plate_number} on route '{route.name}'", "green" if created else "yellow"))
            total_buses += 1
        except Route.DoesNotExist:
            print(colored(f"❌ Route '{bus_data['route_name']}' not found for bus {bus_data['plate_number']}", "red"))
        except Exception as e:
            print(colored(f"❌ Error adding bus {bus_data['plate_number']}: {e}", "red"))

    print(colored("\n📊 Routes and Buses Import Summary", "blue"))
    print(f" - Routes processed: {total_routes}")
    print(f" - Buses processed: {total_buses}")


def import_travel_updates(json_file_path):
    print(colored("\n📰 Importing Travel Updates...", "cyan"))
    total, created_count, skipped = 0, 0, 0

    try:
        with open(json_file_path, "r", encoding="utf-8") as f:
            updates = json.load(f)
    except Exception as e:
        print(colored(f"❌ Failed to load travel updates JSON file: {e}", "red"))
        return

    # Paths
    static_images_path = os.path.join(os.getcwd(), "static", "images")
    media_upload_path = os.path.join(os.getcwd(), "media", "travel_updates")
    os.makedirs(media_upload_path, exist_ok=True)

    # Admin user
    admin_user = User.objects.filter(role='admin').first()
    if not admin_user:
        print(colored("❌ No admin user found. Cannot assign created_by.", "red"))
        return

    for data in updates:
        total += 1
        if TravelUpdate.objects.filter(title=data["title"]).exists():
            print(colored(f"⏭️ Skipped (exists): {data['title']}", "yellow"))
            skipped += 1
            continue

        image_filename = data.get("image")
        image_relative_path = None
        if image_filename:
            static_image_path = os.path.join(static_images_path, image_filename)
            if os.path.exists(static_image_path):
                shutil.copy(static_image_path, os.path.join(media_upload_path, image_filename))
                image_relative_path = f"travel_updates/{image_filename}"
            else:
                print(colored(f"⚠️ Image not found: {image_filename}", "magenta"))

        TravelUpdate.objects.create(
            title=data["title"],
            description=data["description"],
            image=image_relative_path,
            created_by=admin_user
        )
        print(colored(f"✅ Created: {data['title']}", "green"))
        created_count += 1

    print(colored("\n📊 Travel Updates Summary", "blue"))
    print(f" - Total processed: {total}")
    print(colored(f" - Created: {created_count}", "green"))
    print(colored(f" - Skipped: {skipped}", "yellow"))


if __name__ == "__main__":
    print(colored("🚀 Starting import process...\n", "cyan", attrs=["bold"]))
    import_identity_records("identity_records.json")
    import_license_records("license.json")
    import_routes_and_buses("routes_and_buses.json")
    import_travel_updates("travel_updates.json")
    print(colored("\n✅ Import process completed.\n", "cyan", attrs=["bold"]))
