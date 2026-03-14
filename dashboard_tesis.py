import pandas as pd
from collections import Counter

df = pd.read_csv("dataset_consolidado.csv", encoding="utf-8-sig")
ds = pd.read_csv("dataset_con_sentimientos.csv", encoding="utf-8-sig")

total = len(df)
empresa = len(df[df["tipo_remitente"]=="empresa"])
cliente = len(df[df["tipo_remitente"]=="cliente"])
chats = df["archivo_origen"].nunique()
texto = len(df[df["tipo_contenido"]=="texto"])
multimedia = len(df[df["tipo_contenido"]=="multimedia"])

positivo = len(ds[ds["sentimiento"]=="positivo"])
negativo = len(ds[ds["sentimiento"]=="negativo"])
neutro = len(ds[ds["sentimiento"]=="neutro"])
total_nlp = len(ds)

intenciones = df[df["tipo_remitente"]=="cliente"]["intencion"].value_counts().to_dict()
por_chat = df["archivo_origen"].value_counts().to_dict()

print("\n" + "="*55)
print("   REPORTE FINAL — MODELO ANALITICA CONVERSACIONAL")
print("   Bioletta Cosmetica Viva | Tesis Maestria UD")
print("="*55)
print(f"\n  MODULO 1 — DATASET ETL")
print(f"  Total mensajes procesados : {total}")
print(f"  Conversaciones analizadas : {chats}")
print(f"  Mensajes empresa          : {empresa} ({round(empresa/total*100,1)}%)")
print(f"  Mensajes clientes         : {cliente} ({round(cliente/total*100,1)}%)")
print(f"  Mensajes de texto         : {texto} ({round(texto/total*100,1)}%)")
print(f"  Mensajes multimedia       : {multimedia} ({round(multimedia/total*100,1)}%)")

print(f"\n  MODULO 2 — ANALISIS DE SENTIMIENTOS (NLP)")
print(f"  Mensajes analizados       : {total_nlp}")
print(f"  Positivos                 : {positivo} ({round(positivo/total_nlp*100,1)}%)")
print(f"  Negativos                 : {negativo} ({round(negativo/total_nlp*100,1)}%)")
print(f"  Neutros                   : {neutro} ({round(neutro/total_nlp*100,1)}%)")

print(f"\n  MODULO 3 — INTENCIONES DETECTADAS (clientes)")
for intent, cnt in sorted(intenciones.items(), key=lambda x: -x[1]):
    pct = round(cnt/cliente*100,1)
    print(f"  {intent:<22} {cnt:>4} ({pct}%)")

print(f"\n  TOP 5 CONVERSACIONES MAS ACTIVAS")
for i, (chat, cnt) in enumerate(list(por_chat.items())[:5], 1):
    nombre = chat.replace("Chat de WhatsApp con ","").replace(".txt","")
    print(f"  {i}. {nombre:<35} {cnt} mensajes")

print("\n" + "="*55)
print("  Reporte generado exitosamente.")
print("="*55 + "\n")
