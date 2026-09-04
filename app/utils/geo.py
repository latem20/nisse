# Coordenadas aproximadas del centro de cada sector/parroquia
PARROQUIAS_COORDS = {
    "Yaruquíes": {"lat": -1.7011, "lng": -78.6492},
    "Lizarzaburu": {"lat": -1.6565, "lng": -78.6431},
    "Velasco": {"lat": -1.6702, "lng": -78.6514},
    "Maldonado": {"lat": -1.6740, "lng": -78.6580},
    "Cacha": {"lat": -1.7000, "lng": -78.6833},
    "Pungalá": {"lat": -1.7512, "lng": -78.5821},
    "La Estación": {"lat": -1.6668, "lng": -78.6534},
    "General": {"lat": -1.6731, "lng": -78.6545} # Centro urbano Riobamba
}

def obtener_coordenadas(ubicacion_str):
    for clave, coords in PARROQUIAS_COORDS.items():
        if clave.lower() in ubicacion_str.lower():
            return coords
    return PARROQUIAS_COORDS["General"]