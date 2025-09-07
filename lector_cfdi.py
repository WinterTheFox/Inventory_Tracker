import xml.etree.ElementTree as ET

def leer_cfdi_xml(path_xml):
    productos = []
    try:
        ns = {"cfdi": "http://www.sat.gob.mx/cfd/4"}  # o cfd/3 según tu versión
        tree = ET.parse(path_xml)
        root = tree.getroot()

        # Obtener NoCertificadoSAT (único por factura)
        tfd = root.find(".//{http://www.sat.gob.mx/TimbreFiscalDigital}TimbreFiscalDigital")
        no_certificado_sat = tfd.attrib["NoCertificadoSAT"] if tfd is not None else None

        conceptos = root.find("cfdi:Conceptos", ns)
        if conceptos is None:
            return []

        for concepto in conceptos.findall("cfdi:Concepto", ns):
            try:
                no_identificacion = concepto.attrib.get("NoIdentificacion", "").strip()
                descripcion = concepto.attrib["Descripcion"].strip()
                cantidad = float(concepto.attrib["Cantidad"])
                unidad = concepto.attrib.get("Unidad", "").strip()
                precio_unitario = float(concepto.attrib["ValorUnitario"])
                importe = float(concepto.attrib["Importe"])
                productos.append((
                    no_identificacion, descripcion, cantidad, unidad, precio_unitario, importe
                ))
            except Exception as e:
                print(f"❌ Error procesando concepto: {e}")
                continue

    except Exception as e:
        print(f"❌ Error al leer XML {path_xml}: {e}")
        return []

    return productos, no_certificado_sat
