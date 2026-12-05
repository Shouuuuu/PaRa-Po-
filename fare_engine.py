import math
from config import BASE_FARE, PER_KM_RATE, DISCOUNT_RATE

def calculate_fare(distance_km: float, passenger_type: str = "Regular") -> dict:
    if distance_km < 0:
        raise ValueError("Distance cannot be negative.")


    if math.isclose(distance_km, 0.0, abs_tol=1e-9):
        raise ValueError("Invalid destination: Distance is 0.0 km (same location as the terminal).")


    if distance_km <= 1.0:
        standard_fare = BASE_FARE
        excess_km = 0.0
    else:
        excess_km = distance_km - 1.0
        standard_fare = BASE_FARE + (excess_km * PER_KM_RATE)
        
    is_discounted = passenger_type in ["Student", "Senior", "PWD"]
    discount_amount = (standard_fare * DISCOUNT_RATE) if is_discounted else 0.0
    final_fare = standard_fare - discount_amount
    
    return {
        "distance_km": round(distance_km, 2),
        "standard_fare": round(standard_fare, 2),
        "discount_amount": round(discount_amount, 2),
        "total_fare": round(final_fare, 2),
        "passenger_type": passenger_type
    }