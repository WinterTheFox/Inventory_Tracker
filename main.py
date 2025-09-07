import os
import shutil
from lector_cfdi import leer_cfdi_xml
from inventario import actualizar_inventario, mostrar_inventario
from datetime import datetime

def mover_a_respaldo(ruta_archivo, tipo, log_path="movimientos.csv"):
    carpeta_origen = os.path.dirname(ruta_archivo)
    carpeta_destino = os.path.join(carpeta_origen, "procesadas")

    if not os.path.exists(carpeta_destino):
        os.makedirs(carpeta_destino)

    destino = os.path.join(carpeta_destino, os.path.basename(ruta_archivo))

    try:
        shutil.move(ruta_archivo, destino)
        # print(f"📁 Movido a respaldo: {destino}")

        # Registrar en el log
        with open(log_path, mode="a", newline='', encoding='utf-8') as archivo:
            from csv import writer
            w = writer(archivo)
            w.writerow([
                datetime.now().isoformat(timespec='seconds'),
                tipo,
                f"FACTURA RESPALDADA: {os.path.basename(ruta_archivo)}",
                "", "", "", "", ""
            ])
    except Exception as e:
        print(f"❌ Error al mover archivo {ruta_archivo}: {e}")

def procesar_facturas_en_carpeta(carpeta, tipo):
    for archivo in os.listdir(carpeta):
        if archivo.lower().endswith(".xml"):
            ruta_xml = os.path.join(carpeta, archivo)
            print(f"\n📄 Procesando {tipo.upper()}: {archivo}")
            productos, certificado = leer_cfdi_xml(ruta_xml)

            if not productos:
                print("⚠️ No se encontraron productos en el XML. Se omite.")
                continue

            actualizar_inventario(productos, tipo=tipo, certificado=certificado)
            mover_a_respaldo(ruta_xml, tipo)

def main():
    print("🔄 Procesando facturas de entrada...")
    procesar_facturas_en_carpeta("facturas_entrada", "entrada")

    print("\n🔄 Procesando facturas de salida...")
    procesar_facturas_en_carpeta("facturas_salida", "salida")

    # print("\n📦 Inventario final:")
    mostrar_inventario()

if __name__ == "__main__":
    main()
