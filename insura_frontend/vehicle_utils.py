import json

def infer_vehicle_type(details):
    d = details if isinstance(details, dict) else json.loads(details)
    make_model = d.get("Make/Model", "").lower().replace(" ", "")
    type_of_policy = d.get("Type of Policy", "").lower().replace(" ", "")
    model_map = {
        "activa": "Scooter", "dio": "Scooter", "splendor": "Bike", "shine": "Bike", "pulsar": "Bike", "access": "Scooter", "swift": "Car", "alto": "Car", "wagonr": "Car", "baleno": "Car", "innova": "Car", "creta": "Car", "bullet": "Bike", "classic": "Bike", "apache": "Bike", "jupiter": "Scooter", "ntorq": "Scooter", "gixxer": "Bike", "fascino": "Scooter", "destini": "Scooter", "grazia": "Scooter", "unicorn": "Bike", "xuv": "Car", "scorpio": "Car", "verna": "Car", "city": "Car", "civic": "Car", "elantra": "Car", "dzire": "Car", "ertiga": "Car", "ciaz": "Car", "santro": "Car", "tiago": "Car", "nexon": "Car", "harrier": "Car", "safari": "Car", "fortuner": "Car", "eco": "Car", "omni": "Car", "thar": "Car", "venue": "Car", "magnite": "Car", "kiger": "Car", "seltos": "Car", "sonet": "Car", "altroz": "Car", "ignis": "Car", "brezza": "Car"
    }
    inferred_type = None
    if any(x in make_model for x in ["car", "hatchback", "sedan"]):
        inferred_type = "Car"
    elif "scooter" in make_model:
        inferred_type = "Scooter"
    elif any(x in make_model for x in ["bike", "motorcycle", "twowheeler"]):
        inferred_type = "Bike"
    elif any(x in type_of_policy for x in ["car", "hatchback", "sedan"]):
        inferred_type = "Car"
    elif "scooter" in type_of_policy:
        inferred_type = "Scooter"
    elif any(x in type_of_policy for x in ["bike", "motorcycle", "twowheeler"]):
        inferred_type = "Bike"
    else:
        for model, vtype in model_map.items():
            if model in make_model:
                inferred_type = vtype
                break
    if not inferred_type:
        cc = d.get("Cubic Capacity", "").lower()
        if any(x in cc for x in ["cc", "110", "125", "150", "160", "180", "200", "220", "350", "500"]):
            inferred_type = "Bike"
        elif any(x in cc for x in ["800", "1000", "1200", "1300", "1400", "1500", "1600", "2000", "2500", "3000"]):
            inferred_type = "Car"
        else:
            if "two" in make_model or "two" in type_of_policy:
                inferred_type = "Bike"
            else:
                inferred_type = "Car"
    return inferred_type

def filter_by_vehicle_type(details, vehicle_category):
    inferred_type = infer_vehicle_type(details)
    if vehicle_category == "All":
        return True
    return inferred_type == vehicle_category 