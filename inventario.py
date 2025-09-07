import csv
import os
from datetime import datetime

def cargar_inventario(nombre_archivo="inventario.csv"):
    inventario = []
    if os.path.exists(nombre_archivo):
        with open(nombre_archivo, mode="r", newline='', encoding='utf-8') as archivo:
            lector = csv.reader(archivo)
            for fila in lector:
                inventario.append(fila)
    return inventario

def guardar_inventario(inventario, nombre_archivo="inventario.csv"):
    with open(nombre_archivo, mode="w", newline='', encoding='utf-8') as archivo:
        escritor = csv.writer(archivo)
        for fila in inventario:
            escritor.writerow(fila)

def cargar_facturas_procesadas(nombre="facturas_procesadas.csv"):
    certificados = set()
    if os.path.exists(nombre):
        with open(nombre, mode="r", newline='', encoding='utf-8') as archivo:
            lector = csv.reader(archivo)
            for fila in lector:
                certificados.add(fila[0])
    return certificados

def guardar_factura_procesada(certificado, nombre="facturas_procesadas.csv"):
    with open(nombre, mode="a", newline='', encoding='utf-8') as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow([certificado])

def actualizar_inventario(productos, tipo="entrada", certificado=None,
                          nombre_archivo="inventario.csv", archivo_log="movimientos.csv"):

    # Evitar duplicados
    if certificado:
        certificados = cargar_facturas_procesadas()
        if certificado in certificados:
            print(f"⚠️ Factura ya procesada (Certificado {certificado})")
            return
        else:
            guardar_factura_procesada(certificado)

    inventario = cargar_inventario(nombre_archivo)

    with open(archivo_log, mode="a", newline='', encoding='utf-8') as log:
        log_writer = csv.writer(log)
        for prod in productos:
            no_id, descripcion, cantidad, unidad, precio_unitario, importe = prod
            fila = [no_id, descripcion, cantidad, unidad, precio_unitario, importe]
            inventario.append(fila)
            log_writer.writerow([
                datetime.now().isoformat(timespec='seconds'),
                tipo,
                no_id,
                descripcion,
                cantidad,
                unidad,
                precio_unitario,
                importe
            ])

    guardar_inventario(inventario, nombre_archivo)

def mostrar_inventario(nombre_archivo="inventario.csv"):
    inventario = cargar_inventario(nombre_archivo)
    print("📦 Inventario actual:")
    for fila in inventario:
        print(f"- {fila[1]} ({fila[0]}): {fila[2]} {fila[3]}")
