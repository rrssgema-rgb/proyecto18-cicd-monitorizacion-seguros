
from dataclasses import dataclass


class ErrorProveedor(Exception):
    """Error controlado al comunicarse con el proveedor de IA."""

    def __init__(self, codigo: str, estado_http: int):
        self.codigo = codigo
        self.estado_http = estado_http
        super().__init__(codigo)


@dataclass
class Clasificacion:
    categoria: str
    prioridad: str
    respuesta: str


class ProveedorDemo:
    """Proveedor ficticio para desarrollo y pruebas sin coste."""

    modelo = "demo-seguros"

    async def clasificar(self, texto: str) -> Clasificacion:
        texto_lower = texto.lower()

        if any(p in texto_lower for p in ["accidente", "golpe", "siniestro"]):
            categoria = "siniestro"
            prioridad = "alta"
            respuesta = "Hemos registrado tu incidencia de siniestro."
        elif any(p in texto_lower for p in ["recibo", "pago", "cobro"]):
            categoria = "recibos"
            prioridad = "media"
            respuesta = "Revisaremos la consulta relacionada con tu recibo."
        elif any(p in texto_lower for p in ["póliza", "poliza", "cobertura"]):
            categoria = "poliza"
            prioridad = "media"
            respuesta = "Revisaremos la información de tu póliza."
        else:
            categoria = "asistencia"
            prioridad = "baja"
            respuesta = "Hemos recibido tu consulta y la revisaremos."

        return Clasificacion(
            categoria=categoria,
            prioridad=prioridad,
            respuesta=respuesta,
        )
