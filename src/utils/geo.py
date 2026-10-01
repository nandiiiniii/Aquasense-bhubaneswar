import numpy as np
import math
from typing import List, Tuple, Dict, Any

def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculates the great-circle distance between two points on the Earth surface in km."""
    R = 6371.0 # Earth's radius in kilometers
    
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    
    a = math.sin(delta_phi / 2.0) ** 2 + \
        math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    
    return R * c

def compute_spatial_distance_matrix(stations: List[Dict[str, Any]]) -> np.ndarray:
    """Computes pairwise spatial distance matrix in km for a list of station dicts with 'latitude' and 'longitude'."""
    n = len(stations)
    dist_matrix = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            d = haversine_distance_km(
                stations[i]['latitude'], stations[i]['longitude'],
                stations[j]['latitude'], stations[j]['longitude']
            )
            dist_matrix[i, j] = d
            dist_matrix[j, i] = d
    return dist_matrix

def find_k_nearest_neighbors(target_lat: float, target_lon: float, stations: List[Dict[str, Any]], k: int = 3, max_radius_km: float = 10.0) -> List[Dict[str, Any]]:
    """Finds k nearest neighboring stations within max_radius_km."""
    results = []
    for stn in stations:
        d = haversine_distance_km(target_lat, target_lon, stn['latitude'], stn['longitude'])
        if 0.0001 < d <= max_radius_km:
            results.append({**stn, "distance_km": round(d, 3)})
            
    results.sort(key=lambda x: x["distance_km"])
    return results[:k]
