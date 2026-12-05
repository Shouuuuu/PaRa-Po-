import requests
from config import NOMINATIM_URL, OSRM_URL, HTTP_HEADERS, TERMINAL_COORDS

LOCAL_LANDMARKS = {
    "sm cabanatuan": (15.4674, 120.9525),
    "sm megacenter": (15.4878, 120.9702),
    "wesleyan university": (15.4746, 120.9585),
    "cabanatuan city hall": (15.4865, 120.9671),
    "plaza lucero": (15.4831, 120.9664),
    "neust gen tinio": (15.4925, 120.9750)
}

TERMINAL_ALIASES = {
    "neust sumacab",
    "neust sumacab campus",
    "neust sumacab terminal",
    "neust sumacab toda",
    "neust sumacab toda terminal",
    "sumacab campus",
    "nueva ecija university of science and technology sumacab",
    "nueva ecija university of science and technology sumacab campus"
}
        
CABANATUAN_VIEWBOX = "120.8900,15.4100,121.0500,15.5600"

def geocode_address(place_name, location_bias="Cabanatuan City"):
    clean_name = place_name.strip().lower().replace(".", "")

    if len(clean_name) < 2:
        raise ValueError("Please enter a valid destination name.")

    if clean_name in TERMINAL_ALIASES:
        raise ValueError(
            "Destination cannot be NEUST Sumacab Campus because that is the starting terminal.\n"
            "Please enter a different drop-off location."
        )
    
    if clean_name in LOCAL_LANDMARKS:
        lat, lon = LOCAL_LANDMARKS[clean_name]
        return lat, lon, place_name

    for landmark_key, coords in LOCAL_LANDMARKS.items():
        if landmark_key in clean_name or clean_name in landmark_key:
            return coords[0], coords[1], place_name

    queries_to_try = [
        f"{place_name}, Cabanatuan City",
        place_name
    ]

    for q in queries_to_try:
        params = {
            "q": q,
            "format": "json",
            "limit": 1,
            "countrycodes": "ph",
            "viewbox": CABANATUAN_VIEWBOX,
            "bounded": 1  
        }
        try:
            response = requests.get(NOMINATIM_URL, params=params, headers=HTTP_HEADERS, timeout=6)
            response.raise_for_status()
            data = response.json()
            if data:
                result = data[0]
                display_name = result.get("display_name", "").lower()
                if "cabanatuan" in display_name:
                    return float(result["lat"]), float(result["lon"]), result.get("display_name", place_name)
        except requests.exceptions.RequestException:
            continue

    raise ValueError(
        f"Location '{place_name}' was not found inside Cabanatuan City.\n\n"
        "Tips:\n"
        "Check the spelling.\n"
        "Try entering a nearby barangay, street, or major landmark."
    )

def get_driving_distance(dest_coords, start_coords=TERMINAL_COORDS):
    url = f"{OSRM_URL}/{start_coords[1]},{start_coords[0]};{dest_coords[1]},{dest_coords[0]}?overview=false"
    try:
        response = requests.get(url, headers=HTTP_HEADERS, timeout=6)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == "Ok" and data.get("routes"):
            distance_meters = data["routes"][0]["distance"]
            return round(distance_meters / 1000.0, 2)
        else:
            raise ValueError("No drivable route found to the specified destination.")
            
    except requests.exceptions.Timeout:
        raise ConnectionError("Routing request timed out. Check network connection.")
    except requests.exceptions.RequestException as e:
        raise ConnectionError(f"Network error during routing: {e}")