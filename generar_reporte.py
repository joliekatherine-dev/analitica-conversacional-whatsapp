import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import cm
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics import renderPDF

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

doc = SimpleDocTemplate("reporte_tesis_bioletta.pdf", pagesize=A4,
    rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)

styles = getSampleStyleSheet()
titulo = ParagraphStyle("titulo", parent=styles["Title"], fontSize=16, spaceAfter=6, textColor=colors.HexColor("#0F6E56"))
subtitulo = ParagraphStyle("sub", parent=styles["Heading2"], fontSize=12, spaceAfter=4, textColor=colors.HexColor("#085041"))
normal = ParagraphStyle("normal", parent=styles["Normal"], fontSize=10, spaceAfter=4)
pie_style = ParagraphStyle("pie", parent=styles["Normal"], fontSize=8, textColor=colors.grey)

elementos = []

elementos.append(Paragraph("Modelo de Analitica Conversacional en WhatsApp Business", titulo))
elementos.append(Paragraph("Bioletta Cosmetica Viva — Resultados del Modelo", subtitulo))
elementos.append(Paragraph("Tesis de Maestria en Ingenieria Industrial | Universidad Distrital Francisco Jose de Caldas", normal))
elementos.append(Paragraph("Autora: Yolly Katherine Gonzalez Fontecha | Tutor: PhD. Roberto Ferro Escobar", normal))
elementos.append(Spacer(1, 0.4*cm))

elementos.append(Paragraph("Modulo 1 — Resultados ETL (Captura y Limpieza de Datos)", subtitulo))
datos_etl = [
    ["Indicador", "Valor", "Porcentaje"],
    ["Total mensajes procesados", str(total), "100%"],
    ["Conversaciones analizadas", str(chats), "-"],
    ["Mensajes de la empresa", str(empresa), f"{round(empresa/total*100,1)}%"],
    ["Mensajes de clientes", str(cliente), f"{round(cliente/total*100,1)}%"],
    ["Mensajes de texto", str(texto), f"{round(texto/total*100,1)}%"],
    ["Mensajes multimedia", str(multimedia), f"{round(multimedia/total*100,1)}%"],
]
tabla_etl = Table(datos_etl, colWidths=[9*cm, 4*cm, 4*cm])
tabla_etl.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#0F6E56")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,-1), 10),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#E1F5EE"), colors.white]),
    ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#9FE1CB")),
    ("PADDING", (0,0), (-1,-1), 6),
]))
elementos.append(tabla_etl)
elementos.append(Spacer(1, 0.4*cm))

elementos.append(Paragraph("Modulo 2 — Analisis de Sentimientos con NLP", subtitulo))
datos_nlp = [
    ["Sentimiento", "Mensajes", "Porcentaje", "Interpretacion"],
    ["Positivo", str(positivo), f"{round(positivo/total_nlp*100,1)}%", "Satisfaccion y experiencia favorable"],
    ["Negativo", str(negativo), f"{round(negativo/total_nlp*100,1)}%", "Oportunidad de mejora en CX"],
    ["Neutro", str(neutro), f"{round(neutro/total_nlp*100,1)}%", "Mensajes informativos o transaccionales"],
    ["Total analizado", str(total_nlp), "100%", "-"],
]
tabla_nlp = Table(datos_nlp, colWidths=[4*cm, 3*cm, 3*cm, 7*cm])
tabla_nlp.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#0F6E56")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,-1), 10),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#E1F5EE"), colors.white]),
    ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#9FE1CB")),
    ("PADDING", (0,0), (-1,-1), 6),
]))
elementos.append(tabla_nlp)
elementos.append(Spacer(1, 0.4*cm))

elementos.append(Paragraph("Modulo 3 — Clasificacion de Intenciones (mensajes de clientes)", subtitulo))
datos_int = [["Intencion", "Mensajes", "Porcentaje"]]
for intent, cnt in sorted(intenciones.items(), key=lambda x: -x[1]):
    datos_int.append([intent.capitalize(), str(cnt), f"{round(cnt/cliente*100,1)}%"])
tabla_int = Table(datos_int, colWidths=[9*cm, 4*cm, 4*cm])
tabla_int.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#0F6E56")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,-1), 10),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#E1F5EE"), colors.white]),
    ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#9FE1CB")),
    ("PADDING", (0,0), (-1,-1), 6),
]))
elementos.append(tabla_int)
elementos.append(Spacer(1, 0.4*cm))

elementos.append(Paragraph("Top 5 Conversaciones mas Activas", subtitulo))
datos_chat = [["Contacto", "Mensajes"]]
for chat, cnt in list(por_chat.items())[:5]:
    nombre = chat.replace("Chat de WhatsApp con ","").replace(".txt","")
    datos_chat.append([nombre, str(cnt)])
tabla_chat = Table(datos_chat, colWidths=[13*cm, 4*cm])
tabla_chat.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#0F6E56")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,-1), 10),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#E1F5EE"), colors.white]),
    ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#9FE1CB")),
    ("PADDING", (0,0), (-1,-1), 6),
]))
elementos.append(tabla_chat)
elementos.append(Spacer(1, 0.4*cm))

elementos.append(Paragraph("Conclusiones del Modelo", subtitulo))
conclusiones = [
    "1. El modelo proceso exitosamente 1.052 mensajes de 25 conversaciones reales de WhatsApp Business de Bioletta Cosmetica Viva.",
    f"2. El 86% de los mensajes son de texto, lo que confirma el alto potencial de la plataforma para la analitica conversacional.",
    f"3. El analisis NLP revelo que el 71.5% de los clientes se expresan positivamente, mientras que el 24.4% presenta sentimientos negativos — una oportunidad critica de mejora en la experiencia del cliente.",
    "4. La clasificacion de intenciones evidencia que la mayoria de mensajes requieren NLP avanzado para su correcta categorizacion, validando la propuesta metodologica de la investigacion.",
    "5. El modelo es replicable y escalable para otras PYMES del sector de aseo personal, cosmeticos y perfumeria en Bogota.",
]
for c in conclusiones:
    elementos.append(Paragraph(c, normal))
    elementos.append(Spacer(1, 0.2*cm))

doc.build(elementos)
print("\nReporte PDF generado: reporte_tesis_bioletta.pdf")
print("Abrelo desde el Finder en la carpeta python_pruebas.\n")
