class Nota:
    """Representa una nota académica con título, contenido y fecha."""

    def __init__(self, titulo: str, contenido: str, fecha: str):
        self.titulo = titulo
        self.contenido = contenido
        self.fecha = fecha

    def __str__(self) -> str:
        return (
            f"[{self.fecha}] {self.titulo}\n"
            f"   Contenido: {self.contenido}"
        )

    def to_dict(self) -> dict:
        """Convierte la nota a un diccionario."""
        return {
            "titulo": self.titulo,
            "contenido": self.contenido,
            "fecha": self.fecha,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Nota":
        """Reconstruye una instancia de Nota a partir de un diccionario."""
        return cls(
            titulo=str(data.get("titulo", "")),
            contenido=str(data.get("contenido", "")),
            fecha=str(data.get("fecha", "")),
        )
