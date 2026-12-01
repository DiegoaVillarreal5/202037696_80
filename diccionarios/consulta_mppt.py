# ==========================================
# SCRIPT DE CONSULTA SEGURA PARA MPPT PHOCOS
# Curso: Lenguajes Interpretados - UNAD
# Diego Andres Villarreal Barbosa
# Código: 80162901 | Grupo: 80
# ==========================================

# Diccionario anidado corregido, armado con el mapa de registros Modbus
mppt_phocos = {
    "0x10": {
        "hardware_source": "Terminales de paneles solares (ADC)",
        "max_safe_value": 95.0,
        "system_flag": "FLAG_PV_OVERVOLTAGE",
    },
    "0x11": {
        "hardware_source": "Sensor de corriente (Shunt/Hall)",
        "max_safe_value": 30.0,
        "system_flag": "FLAG_BATT_OVERCURRENT",
    },
    "0x15": {
        "hardware_source": "Bornes de salida de carga",
        "max_safe_value": 1.0,
        "system_flag": "FLAG_LOAD_OUTPUT_ACTIVE",
    },
}

# Nombre, unidad y condición de cada registro, tomados del mismo mapa
PARAMETROS = {
    "0x10": ("Voltaje del Arreglo FV", "V", "1 si V > Vmax"),
    "0x11": ("Corriente de Carga", "A", "1 si I > Imax"),
    "0x15": (
        "Estado del Relevador",
        "(0 = abierto, 1 = cerrado)",
        "1 si está energizado",
    ),
}

MAX_INTENTOS = 5  # el ciclo nunca da más de 5 vueltas
MAX_LARGO = 30     # se descarta cualquier texto más largo
DIR_MAX = 0xFF     # dirección máxima válida (1 byte)


def a_direccion(texto):
    """Convierte '0x10' o '10' en la clave '0x10' (None si no es válida)."""
    try:
        valor = int(texto, 16)
    except ValueError:
        return None
    return f"0x{valor:02x}" if 0 <= valor <= DIR_MAX else None


def buscar(consulta):
    """Busca por dirección hex o por nombre. Devuelve (clave, registro)."""
    clave = a_direccion(consulta)
    if clave is None and len(consulta) >= 3:
        coincide = [k for k, p in PARAMETROS.items()
                    if consulta.lower() in p[0].lower()]
        clave = coincide[0] if len(coincide) == 1 else None
    return clave, mppt_phocos.get(clave)


def mostrar(clave, reg):
    nombre, unidad, condicion = PARAMETROS.get(clave, ("N/D", "", "N/D"))
    print(f"  Registro {clave} - {nombre}")
    print("  Origen        :", reg.get("hardware_source", "N/D"))
    print("  Límite seguro :", reg.get("max_safe_value", "N/D"), unidad)
    bandera = reg.get("system_flag", "N/D")
    print("  Bandera       :", bandera, f"({condicion})\n")


print("Registros disponibles (mapa Modbus Phocos MPPT):")
for clave, p in PARAMETROS.items():
    print(f"  {clave}  {p[0]}")
print("Escribe una dirección hex o un nombre ('salir' para terminar)\n")

for intento in range(1, MAX_INTENTOS + 1):
    try:
        consulta = input(f"[{intento}/{MAX_INTENTOS}] Registro: ").strip()
    except EOFError:
        break
    if consulta.lower() == "salir":
        break
    if not consulta or len(consulta) > MAX_LARGO:
        print("  Entrada vacía o demasiado larga.\n")
        continue
    clave, reg = buscar(consulta)
    if reg is None:
        print("  No existe ese registro en el mapa.\n")
        continue
    mostrar(clave, reg)
else:
    print("Se alcanzó el máximo de consultas.")
