import os
from datetime import datetime
from clases.gestor_notas import GestorNotas


def comparar_tamanos(ruta_texto: str, ruta_binario: str) -> None:
    """Compara el tamaño en bytes de los archivos de texto y binario."""
    existe_txt = os.path.isfile(ruta_texto)
    existe_bin = os.path.isfile(ruta_binario)

    if not existe_txt and not existe_bin:
        print("\nNinguno de los dos archivos existe todavía. Guarda las notas primero.")
        return

    print("\n--- Comparación de tamaños de archivos ---")
    tam_txt = os.path.getsize(ruta_texto) if existe_txt else None
    tam_bin = os.path.getsize(ruta_binario) if existe_bin else None

    if tam_txt is not None:
        print(f"Archivo de texto  ('{ruta_texto}'):  {tam_txt} bytes")
    else:
        print(f"Archivo de texto  ('{ruta_texto}'):  No existe")

    if tam_bin is not None:
        print(f"Archivo binario ('{ruta_binario}'): {tam_bin} bytes")
    else:
        print(f"Archivo binario ('{ruta_binario}'): No existe")

    if tam_txt is not None and tam_bin is not None:
        diferencia = abs(tam_txt - tam_bin)
        if tam_txt > tam_bin:
            print(f"Resultado: El archivo de texto es más grande por {diferencia} bytes.")
        elif tam_bin > tam_txt:
            print(
                f"Resultado: El archivo binario es más grande por {diferencia} bytes "
                f"(debido a su cabecera fija y los 12 bytes de longitud por nota para lectura segura con struct)."
            )
        else:
            print("Resultado: Ambos archivos tienen exactamente el mismo tamaño en bytes.")


def solicitar_texto_no_vacio(mensaje: str) -> str:
    """Solicita una cadena no vacía al usuario."""
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("Este campo no puede quedar vacío. Inténtalo de nuevo.")


def solicitar_fecha() -> str:
    """Solicita una fecha válida (AAAA-MM-DD) o asigna la fecha actual si se deja en blanco."""
    hoy = datetime.now().strftime("%Y-%m-%d")
    while True:
        entrada = input(f"Fecha (AAAA-MM-DD) [Enter para usar {hoy}]: ").strip()
        if not entrada:
            return hoy
        try:
            datetime.strptime(entrada, "%Y-%m-%d")
            return entrada
        except ValueError:
            print("Formato de fecha inválido. Usa AAAA-MM-DD (ejemplo: 2026-12-05).")


def mostrar_menu() -> None:
    """Imprime el menú interactivo del sistema de notas."""
    print("\n========================================")
    print("  SISTEMA DE NOTAS")
    print("========================================")
    print("1. Crear nueva nota")
    print("2. Listar todas las notas")
    print("3. Buscar nota por título")
    print("4. Guardar en archivo de texto")
    print("5. Guardar en archivo binario")
    print("6. Cargar desde archivo de texto")
    print("7. Cargar desde archivo binario")
    print("8. Comparar tamaños de archivos")
    print("9. Salir")
    print("========================================")


def main() -> None:
    gestor = GestorNotas()
    ruta_texto = "notas.txt"
    ruta_binario = "notas.bin"

    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            titulo = solicitar_texto_no_vacio("Título de la nota: ")
            contenido = solicitar_texto_no_vacio("Contenido de la nota: ")
            fecha = solicitar_fecha()
            nota = gestor.agregar_nota(titulo, contenido, fecha)
            print(f"\nNota agregada correctamente: [{nota.fecha}] {nota.titulo}")

        elif opcion == "2":
            gestor.listar_notas()

        elif opcion == "3":
            if not gestor._notas:
                print("\nNo hay notas en memoria para buscar. Crea o carga notas primero.")
                continue
            titulo_busqueda = solicitar_texto_no_vacio("Ingresa el título a buscar: ")
            coincidencias = gestor.buscar_por_titulo(titulo_busqueda)
            if coincidencias:
                print(f"\nSe encontraron {len(coincidencias)} coincidencia(s):")
                for nota in coincidencias:
                    print(nota)
                    print("-" * 40)
            else:
                print(f"\nNo se encontró ninguna nota con el título '{titulo_busqueda}'.")

        elif opcion == "4":
            entrada_ruta = input(f"Ruta del archivo de texto [Enter para '{ruta_texto}']: ").strip()
            if entrada_ruta:
                ruta_texto = entrada_ruta
            if gestor.guardar_texto(ruta_texto):
                print(f"\nNotas guardadas en archivo de texto '{ruta_texto}' (UTF-8).")

        elif opcion == "5":
            entrada_ruta = input(f"Ruta del archivo binario [Enter para '{ruta_binario}']: ").strip()
            if entrada_ruta:
                ruta_binario = entrada_ruta
            if gestor.guardar_binario(ruta_binario):
                print(f"\nNotas guardadas en archivo binario '{ruta_binario}'.")

        elif opcion == "6":
            entrada_ruta = input(f"Ruta del archivo de texto a cargar [Enter para '{ruta_texto}']: ").strip()
            if entrada_ruta:
                ruta_texto = entrada_ruta
            if gestor.cargar_texto(ruta_texto):
                print(f"\nSe cargaron {len(gestor._notas)} nota(s) desde '{ruta_texto}'.")

        elif opcion == "7":
            entrada_ruta = input(f"Ruta del archivo binario a cargar [Enter para '{ruta_binario}']: ").strip()
            if entrada_ruta:
                ruta_binario = entrada_ruta
            if gestor.cargar_binario(ruta_binario):
                print(f"\nSe cargaron {len(gestor._notas)} nota(s) desde '{ruta_binario}'.")

        elif opcion == "8":
            comparar_tamanos(ruta_texto, ruta_binario)

        elif opcion == "9":
            print("\nSaliendo del Sistema de Notas. ¡Hasta luego!")
            break

        else:
            print("\nOpción no válida. Selecciona un número del 1 al 9.")


if __name__ == "__main__":
    main()
