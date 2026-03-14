
# ============================================================
#  MODELO DE ANALÍTICA CONVERSACIONAL — MÓDULO 4: ANALÍTICA AVANZADA
#  Tesis: Yolly Katherine González Fontecha
#  Universidad Distrital Francisco José de Caldas
#
#  Calcula, basado en la encuesta y las conversaciones reales:
#    - Clientes frecuentes (P17 encuesta: 39%)
#    - Horarios de mayor volumen de consultas
#    - Día de la semana más activo
#    - Productos más consultados
#    - Productos más vendidos (pedidos confirmados)
#    - Venta más efectiva por producto
#    - Tiempos de respuesta de la empresa (P17: 19.5%)
#    - Satisfacción del cliente (P22 encuesta)
#    - Frecuencia de compra por cliente (P17: 29.3%)
# ============================================================

import pandas as pd
import csv
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta

# ── ARCHIVOS ─────────────────────────────────────────────────
DATASET_ETL  = "dataset_consolidado.csv"
DATASET_NLP  = "dataset_con_sentimientos.csv"
ARCHIVO_SALIDA = "analitica_avanzada.csv"

# ── PRODUCTOS DEL CATÁLOGO DE BIOLETTA ───────────────────────
# Ajusta esta lista con los productos reales de tu PYME
CATALOGO_PRODUCTOS = [
    "perejil", "jabón", "jabon", "sérum", "serum", "óleo", "oleo",
    "contorno", "bálsamo", "balsamo", "kit", "set", "exfoliante",
    "lavanda", "manzanilla", "café", "cafe", "pepita", "uva",
    "facial", "nocturno", "hidratante", "labios", "cuidado",
    "perfume", "colonia", "crema", "tónico", "tonico", "mascarilla"
]

# Palabras que indican compra confirmada / pedido
PALABRAS_PEDIDO = [
    "quiero", "pido", "pedido", "llevo", "compro", "comprar",
    "me lo manda", "me lo envía", "me lo envia", "apartame",
    "apartarlo", "lo quiero", "cuánto vale", "cuanto vale",
    "cómo pago", "como pago", "transferencia", "nequi", "daviplata",
    "lo separo", "lo reservo"
]

# Palabras que indican consulta (interés, no compra)
PALABRAS_CONSULTA = [
    "tienen", "hay", "manejan", "disponible", "precio",
    "cuánto cuesta", "cuanto cuesta", "información", "informacion",
    "para qué sirve", "para que sirve", "ingredientes", "contiene"
]


# ════════════════════════════════════════════════════════════
# FUNCIÓN 1 — CLIENTES FRECUENTES
# Responde: ¿quiénes son mis clientes más activos?
# Fuente encuesta P17: 39% quiere identificar clientes frecuentes
# ════════════════════════════════════════════════════════════
def analizar_clientes_frecuentes(df):
    clientes = df[df['tipo_remitente'] == 'cliente']
    conteo = clientes.groupby('remitente_raw').agg(
        total_mensajes=('texto', 'count'),
        primer_mensaje=('fecha', 'min'),
        ultimo_mensaje=('fecha', 'max'),
        chats_distintos=('archivo_origen', 'nunique')
    ).sort_values('total_mensajes', ascending=False)

    conteo['clasificacion'] = pd.cut(
        conteo['total_mensajes'],
        bins=[0, 5, 15, 30, 999],
        labels=['Ocasional (1-5)', 'Regular (6-15)', 'Frecuente (16-30)', 'VIP (+30)']
    )
    return conteo.reset_index()


# ════════════════════════════════════════════════════════════
# FUNCIÓN 2 — HORARIOS DE MAYOR CONSULTA
# Responde: ¿a qué hora me escriben más?
# ════════════════════════════════════════════════════════════
def analizar_horarios(df):
    clientes = df[df['tipo_remitente'] == 'cliente'].copy()
    clientes['hora_int'] = clientes['hora'].str.split(':').str[0].astype(int)

    horarios = clientes.groupby('hora_int').size().reset_index(name='mensajes')
    horarios = horarios.sort_values('mensajes', ascending=False)

    # Clasificar franjas
    def franja(h):
        if 6 <= h <= 9:   return 'Mañana temprana (6-9h)'
        elif 10 <= h <= 12: return 'Media mañana (10-12h)'
        elif 13 <= h <= 15: return 'Hora del almuerzo (13-15h)'
        elif 16 <= h <= 18: return 'Tarde (16-18h)'
        elif 19 <= h <= 21: return 'Noche (19-21h)'
        else:               return 'Madrugada/fuera de horario'

    horarios['franja'] = horarios['hora_int'].apply(franja)
    horarios['hora_formato'] = horarios['hora_int'].apply(lambda h: f"{h:02d}:00")
    return horarios[['hora_formato', 'franja', 'mensajes']].sort_values('mensajes', ascending=False)


# ════════════════════════════════════════════════════════════
# FUNCIÓN 3 — DÍA DE LA SEMANA MÁS ACTIVO
# Responde: ¿qué días de la semana tengo más actividad?
# ════════════════════════════════════════════════════════════
def analizar_dias_semana(df):
    clientes = df[df['tipo_remitente'] == 'cliente'].copy()
    dias_nombres = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']

    def obtener_dia(fecha_str):
        try:
            return dias_nombres[datetime.strptime(fecha_str, '%Y-%m-%d').weekday()]
        except:
            return 'Desconocido'

    clientes['dia_semana'] = clientes['fecha'].apply(obtener_dia)
    conteo = clientes.groupby('dia_semana').size().reset_index(name='mensajes')

    # Ordenar por día de la semana
    orden = {d: i for i, d in enumerate(dias_nombres)}
    conteo['orden'] = conteo['dia_semana'].map(orden)
    return conteo.sort_values('orden')[['dia_semana', 'mensajes']]


# ════════════════════════════════════════════════════════════
# FUNCIÓN 4 — PRODUCTOS MÁS CONSULTADOS
# Responde: ¿qué productos preguntan más los clientes?
# Fuente encuesta P17: 31.7% quiere saber productos más solicitados
# ════════════════════════════════════════════════════════════
def analizar_productos_consultados(df):
    clientes = df[
        (df['tipo_remitente'] == 'cliente') &
        (df['tipo_contenido'] == 'texto')
    ].copy()

    conteo_productos = Counter()
    for texto in clientes['texto']:
        texto_lower = str(texto).lower()
        for producto in CATALOGO_PRODUCTOS:
            if producto in texto_lower:
                conteo_productos[producto] += 1

    resultado = pd.DataFrame(
        conteo_productos.most_common(),
        columns=['producto', 'veces_consultado']
    )
    resultado['tipo'] = 'consulta'
    return resultado


# ════════════════════════════════════════════════════════════
# FUNCIÓN 5 — PRODUCTOS MÁS PEDIDOS / VENDIDOS
# Responde: ¿qué productos generan más pedidos confirmados?
# ════════════════════════════════════════════════════════════
def analizar_productos_vendidos(df):
    clientes = df[
        (df['tipo_remitente'] == 'cliente') &
        (df['tipo_contenido'] == 'texto')
    ].copy()

    # Filtrar solo mensajes que contienen palabras de pedido
    def es_pedido(texto):
        t = str(texto).lower()
        return any(p in t for p in PALABRAS_PEDIDO)

    pedidos = clientes[clientes['texto'].apply(es_pedido)]

    conteo_vendidos = Counter()
    for texto in pedidos['texto']:
        texto_lower = str(texto).lower()
        for producto in CATALOGO_PRODUCTOS:
            if producto in texto_lower:
                conteo_vendidos[producto] += 1

    resultado = pd.DataFrame(
        conteo_vendidos.most_common(),
        columns=['producto', 'pedidos_detectados']
    )
    return resultado


# ════════════════════════════════════════════════════════════
# FUNCIÓN 6 — EFECTIVIDAD DE CONVERSIÓN POR PRODUCTO
# Responde: ¿qué producto convierte más (consulta → pedido)?
# Cuántas veces se consulta un producto vs cuántas se pide
# ════════════════════════════════════════════════════════════
def analizar_efectividad_conversion(consultados, vendidos):
    if consultados.empty or vendidos.empty:
        return pd.DataFrame()

    merged = consultados.merge(vendidos, on='producto', how='left').fillna(0)
    merged['pedidos_detectados'] = merged['pedidos_detectados'].astype(int)
    merged['tasa_conversion'] = (
        merged['pedidos_detectados'] / merged['veces_consultado'] * 100
    ).round(1)
    merged = merged[merged['veces_consultado'] > 0].sort_values(
        'tasa_conversion', ascending=False
    )
    merged['interpretacion'] = merged['tasa_conversion'].apply(
        lambda x: 'Alta conversión' if x >= 50
        else 'Conversión media' if x >= 20
        else 'Baja conversión — requiere seguimiento'
    )
    return merged[['producto', 'veces_consultado', 'pedidos_detectados',
                   'tasa_conversion', 'interpretacion']]


# ════════════════════════════════════════════════════════════
# FUNCIÓN 7 — TIEMPOS DE RESPUESTA DE LA EMPRESA
# Responde: ¿cuánto tarda la empresa en responder?
# Fuente encuesta P17: 19.5% quiere medir tiempos de respuesta
# ════════════════════════════════════════════════════════════
def analizar_tiempos_respuesta(df):
    resultados = []

    for chat in df['archivo_origen'].unique():
        mensajes_chat = df[df['archivo_origen'] == chat].copy()
        mensajes_chat = mensajes_chat[
            mensajes_chat['tipo_contenido'] == 'texto'
        ].reset_index(drop=True)

        tiempos = []
        for i in range(len(mensajes_chat) - 1):
            actual   = mensajes_chat.iloc[i]
            siguiente = mensajes_chat.iloc[i + 1]

            # Cuando el cliente escribe y la empresa responde
            if (actual['tipo_remitente'] == 'cliente' and
                    siguiente['tipo_remitente'] == 'empresa'):
                try:
                    t_cliente  = datetime.strptime(
                        f"{actual['fecha']} {actual['hora']}", '%Y-%m-%d %H:%M')
                    t_empresa  = datetime.strptime(
                        f"{siguiente['fecha']} {siguiente['hora']}", '%Y-%m-%d %H:%M')
                    diferencia = (t_empresa - t_cliente).total_seconds() / 60
                    if 0 < diferencia < 1440:  # menos de 24 horas
                        tiempos.append(diferencia)
                except:
                    pass

        if tiempos:
            resultados.append({
                'chat': chat.replace('Chat de WhatsApp con ', '').replace('.txt', ''),
                'intercambios_medidos': len(tiempos),
                'tiempo_respuesta_promedio_min': round(sum(tiempos) / len(tiempos), 1),
                'tiempo_respuesta_minimo_min': round(min(tiempos), 1),
                'tiempo_respuesta_maximo_min': round(max(tiempos), 1),
                'clasificacion': (
                    'Excelente (< 15 min)' if sum(tiempos)/len(tiempos) < 15
                    else 'Bueno (15-60 min)' if sum(tiempos)/len(tiempos) < 60
                    else 'Mejorable (1-4 horas)' if sum(tiempos)/len(tiempos) < 240
                    else 'Crítico (> 4 horas)'
                )
            })

    return pd.DataFrame(resultados).sort_values(
        'tiempo_respuesta_promedio_min') if resultados else pd.DataFrame()


# ════════════════════════════════════════════════════════════
# FUNCIÓN 8 — FRECUENCIA DE COMPRA POR CLIENTE
# Responde: ¿cada cuánto me compra cada cliente?
# Fuente encuesta P17: 29.3% quiere medir frecuencia de compra
# ════════════════════════════════════════════════════════════
def analizar_frecuencia_compra(df):
    clientes = df[
        (df['tipo_remitente'] == 'cliente') &
        (df['tipo_contenido'] == 'texto')
    ].copy()

    def es_pedido(texto):
        t = str(texto).lower()
        return any(p in t for p in PALABRAS_PEDIDO)

    pedidos = clientes[clientes['texto'].apply(es_pedido)].copy()

    if pedidos.empty:
        return pd.DataFrame()

    pedidos['fecha_dt'] = pd.to_datetime(pedidos['fecha'], errors='coerce')
    pedidos = pedidos.dropna(subset=['fecha_dt'])

    resultado = pedidos.groupby('remitente_raw').agg(
        pedidos_detectados=('texto', 'count'),
        primer_pedido=('fecha_dt', 'min'),
        ultimo_pedido=('fecha_dt', 'max')
    ).reset_index()

    resultado['dias_entre_pedidos'] = resultado.apply(
        lambda r: round((r['ultimo_pedido'] - r['primer_pedido']).days /
                        max(r['pedidos_detectados'] - 1, 1), 0)
        if r['pedidos_detectados'] > 1 else None, axis=1
    )

    resultado['perfil_compra'] = resultado['pedidos_detectados'].apply(
        lambda x: 'Comprador recurrente' if x >= 5
        else 'Comprador frecuente' if x >= 3
        else 'Comprador esporádico' if x == 2
        else 'Compra única detectada'
    )

    return resultado.sort_values('pedidos_detectados', ascending=False)


# ════════════════════════════════════════════════════════════
# RESUMEN EJECUTIVO EN CONSOLA
# ════════════════════════════════════════════════════════════
def imprimir_resumen_ejecutivo(
        clientes_freq, horarios, dias, consultados,
        vendidos, efectividad, tiempos, frecuencia):

    print("\n" + "="*60)
    print("  ANALÍTICA AVANZADA — BIOLETTA COSMÉTICA VIVA")
    print("  Basado en encuesta sectorial (n=41) + corpus WhatsApp")
    print("="*60)

    # 1. Clientes frecuentes
    print("\n► CLIENTES FRECUENTES (P17 encuesta: 39% lo necesita)")
    if not clientes_freq.empty:
        for _, row in clientes_freq.head(5).iterrows():
            nombre = str(row['remitente_raw'])[:35]
            print(f"   {nombre:<35} {row['total_mensajes']:3d} mensajes  [{row['clasificacion']}]")

    # 2. Horario pico
    print("\n► HORARIO DE MAYOR VOLUMEN DE CONSULTAS")
    if not horarios.empty:
        for _, row in horarios.head(5).iterrows():
            barra = '▓' * (row['mensajes'] // 5)
            print(f"   {row['hora_formato']}  {row['mensajes']:3d} mensajes  {barra}  {row['franja']}")

    # 3. Día más activo
    print("\n► DÍA DE LA SEMANA MÁS ACTIVO")
    if not dias.empty:
        for _, row in dias.iterrows():
            barra = '▓' * (row['mensajes'] // 5)
            print(f"   {row['dia_semana']:<12} {row['mensajes']:3d}  {barra}")

    # 4. Productos consultados
    print("\n► PRODUCTOS MÁS CONSULTADOS (P17 encuesta: 31.7%)")
    if not consultados.empty:
        for _, row in consultados.head(8).iterrows():
            print(f"   {row['producto']:<20} {row['veces_consultado']:3d} menciones")

    # 5. Productos vendidos
    print("\n► PRODUCTOS CON MÁS PEDIDOS DETECTADOS")
    if not vendidos.empty:
        for _, row in vendidos.head(8).iterrows():
            print(f"   {row['producto']:<20} {row['pedidos_detectados']:3d} pedidos")
    else:
        print("   Sin pedidos con productos específicos detectados.")

    # 6. Efectividad conversión
    print("\n► EFECTIVIDAD DE CONVERSIÓN CONSULTA → PEDIDO")
    if not efectividad.empty:
        for _, row in efectividad.head(6).iterrows():
            print(f"   {row['producto']:<15} "
                  f"consultado:{row['veces_consultado']:3d}  "
                  f"pedido:{row['pedidos_detectados']:3d}  "
                  f"conversión:{row['tasa_conversion']:5.1f}%  "
                  f"[{row['interpretacion']}]")
    else:
        print("   Datos insuficientes para calcular conversión.")

    # 7. Tiempos de respuesta
    print("\n► TIEMPOS DE RESPUESTA DE LA EMPRESA (P17 encuesta: 19.5%)")
    if not tiempos.empty:
        promedio_general = tiempos['tiempo_respuesta_promedio_min'].mean()
        print(f"   Promedio general: {promedio_general:.1f} minutos")
        for _, row in tiempos.head(5).iterrows():
            print(f"   {str(row['chat'])[:30]:<30} "
                  f"{row['tiempo_respuesta_promedio_min']:5.1f} min  "
                  f"[{row['clasificacion']}]")

    # 8. Frecuencia de compra
    print("\n► FRECUENCIA DE COMPRA POR CLIENTE (P17 encuesta: 29.3%)")
    if not frecuencia.empty:
        for _, row in frecuencia.head(5).iterrows():
            nombre = str(row['remitente_raw'])[:30]
            dias_entre = f"{int(row['dias_entre_pedidos'])} días entre pedidos" \
                if pd.notna(row['dias_entre_pedidos']) else "un solo pedido"
            print(f"   {nombre:<30} {row['pedidos_detectados']} pedidos — {dias_entre}  [{row['perfil_compra']}]")

    print("\n" + "="*60)
    print("  Análisis completado. Revisa los archivos CSV generados.")
    print("="*60 + "\n")


# ════════════════════════════════════════════════════════════
# EJECUCIÓN PRINCIPAL
# ════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("\n Cargando datasets...")

    df = pd.read_csv(DATASET_ETL, encoding='utf-8-sig')
    print(f"   Dataset ETL: {len(df)} mensajes cargados.")

    print(" Calculando indicadores avanzados...\n")

    clientes_freq = analizar_clientes_frecuentes(df)
    horarios      = analizar_horarios(df)
    dias          = analizar_dias_semana(df)
    consultados   = analizar_productos_consultados(df)
    vendidos      = analizar_productos_vendidos(df)
    efectividad   = analizar_efectividad_conversion(consultados, vendidos)
    tiempos       = analizar_tiempos_respuesta(df)
    frecuencia    = analizar_frecuencia_compra(df)

    imprimir_resumen_ejecutivo(
        clientes_freq, horarios, dias, consultados,
        vendidos, efectividad, tiempos, frecuencia
    )

    # Guardar resultados en CSV individuales
    clientes_freq.to_csv('analitica_clientes_frecuentes.csv',  index=False, encoding='utf-8-sig')
    horarios.to_csv(     'analitica_horarios.csv',              index=False, encoding='utf-8-sig')
    dias.to_csv(         'analitica_dias_semana.csv',           index=False, encoding='utf-8-sig')
    consultados.to_csv(  'analitica_productos_consultados.csv', index=False, encoding='utf-8-sig')
    if not vendidos.empty:
        vendidos.to_csv( 'analitica_productos_vendidos.csv',    index=False, encoding='utf-8-sig')
    if not efectividad.empty:
        efectividad.to_csv('analitica_conversion.csv',          index=False, encoding='utf-8-sig')
    if not tiempos.empty:
        tiempos.to_csv(  'analitica_tiempos_respuesta.csv',     index=False, encoding='utf-8-sig')
    if not frecuencia.empty:
        frecuencia.to_csv('analitica_frecuencia_compra.csv',    index=False, encoding='utf-8-sig')

    print(" Archivos CSV generados en la carpeta python_pruebas.")
    print(" Abre cada archivo en Excel para explorar los resultados.\n")
