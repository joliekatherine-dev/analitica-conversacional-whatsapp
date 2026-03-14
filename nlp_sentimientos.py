import pandas as pd
from transformers import pipeline

ARCHIVO_ENTRADA = "dataset_consolidado.csv"
ARCHIVO_SALIDA = "dataset_con_sentimientos.csv"

print("\nCargando modelo de sentimientos en espanol...")
analizador = pipeline(
    "text-classification",
    model="lxyuan/distilbert-base-multilingual-cased-sentiments-student",
    top_k=1
)
print("Modelo cargado.")

df = pd.read_csv(ARCHIVO_ENTRADA, encoding="utf-8-sig")
solo_texto = df[
    (df["tipo_contenido"] == "texto") &
    (df["tipo_remitente"] == "cliente")
].copy()

print(f"\nAnalizando {len(solo_texto)} mensajes de clientes...")

sentimientos = []
confianzas = []
for i, texto in enumerate(solo_texto["texto"]):
    try:
        resultado = analizador(str(texto)[:512])[0][0]
        etiqueta = resultado["label"].lower()
        if "pos" in etiqueta:
            s = "positivo"
        elif "neg" in etiqueta:
            s = "negativo"
        else:
            s = "neutro"
        c = round(resultado["score"], 3)
    except:
        s = "neutro"
        c = 0.0
    sentimientos.append(s)
    confianzas.append(c)
    if (i+1) % 20 == 0:
        print(f"   Procesados {i+1}/{len(solo_texto)}...")

solo_texto["sentimiento"] = sentimientos
solo_texto["confianza"] = confianzas

conteo = solo_texto["sentimiento"].value_counts()
print("\n" + "="*45)
print("  RESULTADOS ANALISIS DE SENTIMIENTOS")
print("="*45)
for sent, cnt in conteo.items():
    pct = round(cnt / len(solo_texto) * 100, 1)
    print(f"  {sent:<12} {cnt:>4} mensajes  ({pct}%)")
print("="*45)

solo_texto.to_csv(ARCHIVO_SALIDA, index=False, encoding="utf-8-sig")
print(f"\nArchivo guardado: {ARCHIVO_SALIDA}\n")