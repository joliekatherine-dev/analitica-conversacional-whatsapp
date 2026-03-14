import re
import csv
import os
from collections import Counter

NOMBRE_PYME = "Bioletta cosmética viva"

PATRON_MENSAJE = re.compile(
    r'^(\d{1,2}/\d{1,2}/\d{4}),\s(\d{1,2}:\d{2})\s-\s([^:]+):\s(.+)$'
)

def limpiar_texto(texto):
    return texto.strip().replace('\n', ' ')

def clasificar_remitente(nombre, pyme):
    return "empresa" if pyme.lower() in nombre.lower() else "cliente"

def detectar_tipo_contenido(texto):
    if "<Multimedia omitido>" in texto:
        return "multimedia"
    elif "http://" in texto or "https://" in texto:
        return "enlace"
    elif "cifrados de extremo a extremo" in texto:
        return "sistema"
    else:
        return "texto"

def convertir_fecha(fecha_str):
    partes = fecha_str.split('/')
    return f"{partes[2]}-{partes[1].zfill(2)}-{partes[0].zfill(2)}"

def detectar_intencion(texto):
    t = texto.lower()
    if any(p in t for p in ["hola", "buenos dias", "buenas tardes", "buenas noches"]):
        return "saludo"
    elif any(p in t for p in ["cuanto", "precio", "costo", "valor"]):
        return "precio"
    elif any(p in t for p in ["envio", "domicilio", "entrega", "despacho"]):
        return "envio"
    elif any(p in t for p in ["quiero", "pedido", "comprar", "solicito"]):
        return "pedido"
    elif any(p in t for p in ["mal", "problema", "reclamo", "queja"]):
        return "reclamo"
    elif any(p in t for p in ["descuento", "oferta", "promocion", "gratis"]):
        return "promocion"
    elif any(p in t for p in ["tienen", "hay", "manejan", "disponible", "catalogo"]):
        return "consulta_producto"
    else:
        return "otro"

def parsear_chat(ruta_archivo):
    mensajes = []
    mensaje_actual = None
    nombre_chat = os.path.basename(ruta_archivo)
    with open(ruta_archivo, encoding='utf-8') as f:
        for linea in f:
            linea = linea.strip()
            match = PATRON_MENSAJE.match(linea)
            if match:
                if mensaje_actual:
                    mensajes.append(mensaje_actual)
                fecha_raw, hora, remitente, texto = match.groups()
                mensaje_actual = {
                    "archivo_origen" : nombre_chat,
                    "fecha"          : convertir_fecha(fecha_raw),
                    "hora"           : hora,
                    "remitente_raw"  : remitente.strip(),
                    "tipo_remitente" : clasificar_remitente(remitente.strip(), NOMBRE_PYME),
                    "texto"          : limpiar_texto(texto),
                    "tipo_contenido" : detectar_tipo_contenido(texto),
                    "intencion"      : detectar_intencion(texto),
                    "largo_mensaje"  : len(texto.strip()),
                }
            else:
                if mensaje_actual:
                    mensaje_actual["texto"] += " " + linea
                    mensaje_actual["largo_mensaje"] = len(mensaje_actual["texto"])
    if mensaje_actual:
        mensajes.append(mensaje_actual)
    return mensajes

def guardar_csv(mensajes, ruta_salida):
    columnas = ["archivo_origen","fecha","hora","remitente_raw",
                "tipo_remitente","texto","tipo_contenido","intencion","largo_mensaje"]
    with open(ruta_salida, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=columnas)
        writer.writeheader()
        writer.writerows(mensajes)
    print(f"Dataset guardado: {ruta_salida}")
    print(f"Total mensajes: {len(mensajes)}")

def imprimir_resumen(mensajes):
    print("\n" + "="*50)
    print("  RESUMEN DEL DATASET CONSOLIDADO")
    print("="*50)
    print(f"  Total mensajes     : {len(mensajes)}")
    print(f"  De la empresa      : {sum(1 for m in mensajes if m['tipo_remitente']=='empresa')}")
    print(f"  De clientes        : {sum(1 for m in mensajes if m['tipo_remitente']=='cliente')}")
    print("-"*50)
    archivos = Counter(m["archivo_origen"] for m in mensajes)
    print("  Mensajes por chat:")
    for arch, cnt in archivos.items():
        print(f"    {arch[:45]:<45} {cnt}")
    print("-"*50)
    intenciones = Counter(m["intencion"] for m in mensajes if m["tipo_remitente"]=="cliente")
    print("  Intenciones detectadas (clientes):")
    for intent, cnt in intenciones.most_common():
        print(f"    {intent:<25} {cnt}")
    print("="*50 + "\n")

if __name__ == "__main__":
    print("\nProcesando todos los chats de WhatsApp...")
    todos_mensajes = []
    for archivo in os.listdir('.'):
        if archivo.endswith('.txt'):
            print(f"   Leyendo: {archivo}")
            mensajes = parsear_chat(archivo)
            todos_mensajes.extend(mensajes)
    if not todos_mensajes:
        print("No se encontraron archivos .txt en esta carpeta.")
    else:
        imprimir_resumen(todos_mensajes)
        guardar_csv(todos_mensajes, "dataset_consolidado.csv")
        print("Listo. Abre dataset_consolidado.csv en Excel.\n")
