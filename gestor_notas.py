import struct
from .nota import Nota


class GestorNotas:
    """Administra una colección de notas y su persistencia en texto y binario."""

    # Cabecera binaria: 4 bytes mágicos ("NOT1") + 1 entero sin signo (cantidad de notas)
    HEADER_STRUCT = struct.Struct("!4sI")
    MAGIC_BYTES = b"NOT1"
    # Estructura para la longitud en bytes de cada campo (título, contenido, fecha)
    LEN_STRUCT = struct.Struct("!III")

    def __init__(self):
        self._notas: list[Nota] = []

    def agregar_nota(self, titulo: str, contenido: str, fecha: str) -> Nota:
        """Crea y añade una nueva nota a la lista."""
        nota = Nota(titulo.strip(), contenido.strip(), fecha.strip())
        self._notas.append(nota)
        return nota

    def listar_notas(self) -> None:
        """Muestra todas las notas almacenadas en memoria."""
        if not self._notas:
            print("\nNo hay notas registradas actualmente.")
            return

        print(f"\n--- Notas registradas ({len(self._notas)}) ---")
        for i, nota in enumerate(self._notas, start=1):
            print(f"{i}. {nota}")
            print("-" * 40)

    def buscar_por_titulo(self, titulo: str) -> list[Nota]:
        """Devuelve las notas cuyo título coincide (sin distinguir mayúsculas/minúsculas)."""
        termino = titulo.strip().lower()
        return [nota for nota in self._notas if nota.titulo.lower() == termino]

    def guardar_texto(self, ruta: str) -> bool:
        """Guarda las notas en un archivo de texto legible usando UTF-8."""
        try:
            with open(ruta, "w", encoding="utf-8") as archivo:
                for nota in self._notas:
                    titulo_seguro = nota.titulo.replace("|", "/").replace("\n", " ")
                    contenido_seguro = nota.contenido.replace("|", "/").replace("\n", " ")
                    fecha_segura = nota.fecha.replace("|", "/").replace("\n", " ")
                    archivo.write(f"{fecha_segura} | {titulo_seguro} | {contenido_seguro}\n")
            return True
        except OSError as e:
            print(f"\nError al guardar el archivo de texto: {e}")
            return False

    def cargar_texto(self, ruta: str) -> bool:
        """Lee un archivo de texto UTF-8 y reconstruye las notas."""
        try:
            notas_cargadas: list[Nota] = []
            with open(ruta, "r", encoding="utf-8") as archivo:
                for numero_linea, linea in enumerate(archivo, start=1):
                    linea_limpia = linea.rstrip("\r\n")
                    if not linea_limpia.strip():
                        continue
                    partes = linea_limpia.split(" | ", maxsplit=2)
                    if len(partes) != 3:
                        print(f"\nAdvertencia: línea {numero_linea} con formato inválido, se omitió.")
                        continue
                    fecha, titulo, contenido = partes
                    nota = Nota.from_dict({
                        "fecha": fecha.strip(),
                        "titulo": titulo.strip(),
                        "contenido": contenido.strip(),
                    })
                    notas_cargadas.append(nota)

            self._notas = notas_cargadas
            return True
        except FileNotFoundError:
            print(f"\nError: no se encontró el archivo de texto '{ruta}'.")
            return False
        except UnicodeDecodeError as e:
            print(f"\nError de codificación al leer '{ruta}': {e}")
            return False
        except OSError as e:
            print(f"\nError de lectura en '{ruta}': {e}")
            return False

    def guardar_binario(self, ruta: str) -> bool:
        """Guarda las notas en un archivo binario compacto usando struct."""
        try:
            with open(ruta, "wb") as archivo:
                cabecera = self.HEADER_STRUCT.pack(self.MAGIC_BYTES, len(self._notas))
                archivo.write(cabecera)

                for nota in self._notas:
                    titulo_bytes = nota.titulo.encode("utf-8")
                    contenido_bytes = nota.contenido.encode("utf-8")
                    fecha_bytes = nota.fecha.encode("utf-8")

                    longitudes = self.LEN_STRUCT.pack(
                        len(titulo_bytes),
                        len(contenido_bytes),
                        len(fecha_bytes),
                    )
                    archivo.write(longitudes)
                    archivo.write(titulo_bytes)
                    archivo.write(contenido_bytes)
                    archivo.write(fecha_bytes)
            return True
        except OSError as e:
            print(f"\nError al guardar el archivo binario: {e}")
            return False

    def cargar_binario(self, ruta: str) -> bool:
        """Lee un archivo binario empaquetado con struct y reconstruye las notas."""
        try:
            notas_cargadas: list[Nota] = []
            with open(ruta, "rb") as archivo:
                cabecera_raw = archivo.read(self.HEADER_STRUCT.size)
                if len(cabecera_raw) != self.HEADER_STRUCT.size:
                    raise struct.error("Cabecera incompleta o archivo truncado.")

                magic, total_notas = self.HEADER_STRUCT.unpack(cabecera_raw)
                if magic != self.MAGIC_BYTES:
                    raise struct.error("Firma de archivo binario inválida o corrupta.")

                for _ in range(total_notas):
                    len_raw = archivo.read(self.LEN_STRUCT.size)
                    if len(len_raw) != self.LEN_STRUCT.size:
                        raise struct.error("Encabezado de longitudes incompleto.")

                    len_titulo, len_contenido, len_fecha = self.LEN_STRUCT.unpack(len_raw)

                    titulo_raw = archivo.read(len_titulo)
                    contenido_raw = archivo.read(len_contenido)
                    fecha_raw = archivo.read(len_fecha)

                    if (
                        len(titulo_raw) != len_titulo
                        or len(contenido_raw) != len_contenido
                        or len(fecha_raw) != len_fecha
                    ):
                        raise struct.error("Datos de nota incompletos o corruptos.")

                    nota = Nota(
                        titulo=titulo_raw.decode("utf-8"),
                        contenido=contenido_raw.decode("utf-8"),
                        fecha=fecha_raw.decode("utf-8"),
                    )
                    notas_cargadas.append(nota)

                if archivo.read(1):
                    raise struct.error("Datos adicionales inesperados al final del archivo.")

            self._notas = notas_cargadas
            return True
        except FileNotFoundError:
            print(f"\nError: no se encontró el archivo binario '{ruta}'.")
            return False
        except struct.error as e:
            print(f"\nError: el archivo binario '{ruta}' está corrupto o tiene formato inválido ({e}).")
            return False
        except UnicodeDecodeError as e:
            print(f"\nError: el archivo binario '{ruta}' está corrupto al decodificar texto UTF-8 ({e}).")
            return False
        except OSError as e:
            print(f"\nError de lectura en '{ruta}': {e}")
            return False
