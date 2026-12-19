import os
from app.database import SessionLocal
from app.models import Part, ReferenceImage

ROOT = os.path.expanduser("~/Documents/FYP/car parts")
EXT = (".jpg", ".jpeg", ".png", ".webp")

CATEGORY = {
    "AIR COMPRESSOR": "Engine", "ALTERNATOR": "Electrical", "BATTERY": "Electrical",
    "BRAKE CALIPER": "Brakes", "BRAKE PAD": "Brakes", "BRAKE ROTOR": "Brakes",
    "CAMSHAFT": "Engine", "CARBERATOR": "Fuel System", "COIL SPRING": "Suspension",
    "CRANKSHAFT": "Engine", "CYLINDER HEAD": "Engine", "DISTRIBUTOR": "Ignition",
    "ENGINE BLOCK": "Engine", "FUEL INJECTOR": "Fuel System", "FUSE BOX": "Electrical",
    "GAS CAP": "Fuel System", "HEADLIGHTS": "Lighting", "IDLER ARM": "Steering",
    "IGNITION COIL": "Ignition", "LEAF SPRING": "Suspension",
    "LOWER CONTROL ARM": "Suspension", "MUFFLER": "Exhaust", "OIL FILTER": "Filters",
    "OIL PAN": "Engine", "OVERFLOW TANK": "Cooling", "OXYGEN SENSOR": "Exhaust",
    "PISTON": "Engine", "RADIATOR": "Cooling", "RADIATOR FAN": "Cooling",
    "RADIATOR HOSE": "Cooling", "RIM": "Wheels", "SPARK PLUG": "Ignition",
    "STARTER": "Electrical", "TAILLIGHTS": "Lighting", "THERMOSTAT": "Cooling",
    "TORQUE CONVERTER": "Transmission", "TRANSMISSION": "Transmission",
    "VACUUM BRAKE BOOSTER": "Brakes", "VALVE LIFTER": "Engine", "WATER PUMP": "Cooling",
}
NAME_FIX = {"CARBERATOR": "Carburetor"}
BRANDS = ["AutoPro", "MotorMax", "DriveTech", "PartsPlus"]  # sample brands

db = SessionLocal()
if db.query(Part).count() > 0:
    print("Parts already loaded. Nothing to do.")
    raise SystemExit

train_dir = os.path.join(ROOT, "train")
folders = sorted(d for d in os.listdir(train_dir) if os.path.isdir(os.path.join(train_dir, d)))

total_images = 0
for i, folder in enumerate(folders, start=1):
    name = NAME_FIX.get(folder, folder.title())
    part = Part(
        part_name=name,
        part_number=f"AP-{i:03d}",
        brand=BRANDS[i % len(BRANDS)],
        category=CATEGORY.get(folder, "General"),
        description=f"Sample catalog entry for {name}.",
    )
    db.add(part)
    db.flush()  # gives the part its part_id

    for f in sorted(os.listdir(os.path.join(train_dir, folder))):
        if f.lower().endswith(EXT):
            db.add(ReferenceImage(part_id=part.part_id, file_path=f"train/{folder}/{f}"))
            total_images += 1

db.commit()
print("Loaded", len(folders), "parts and", total_images, "reference images")
