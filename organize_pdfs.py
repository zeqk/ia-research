import os
import shutil
import fitz  # PyMuPDF para leer PDFs
from openai import OpenAI

# Configuración
INPUT_FOLDER = "/home/zeqk/MyProjects/Metrogas"          # carpeta de entrada con PDFs
OUTPUT_FOLDER = "organizados"  # carpeta de salida

# Cliente OpenAI pero apuntando al servidor local de LM Studio
client = OpenAI(
    base_url="http://localhost:1234/v1",  # API de LM Studio
    api_key="not-needed"                  # no hace falta, pero se requiere un string
)

def extract_text_from_pdf(pdf_path):
    """Extrae texto del PDF usando PyMuPDF"""
    text = ""
    with fitz.open(pdf_path) as doc:
        for page in doc:
            text += page.get_text()
    return text.strip()

def classify_document(filename,text):
    """Usa IA local para decidir categoría del documento"""
    prompt = f"""
    Tenés el siguiente texto extraído de un PDF. 
    Según el texto clasificalo en una sola categoría: Factura, Comprobante de pago
    Las facturas contienen fecha de vencimiento (FECHA DE VTO), en el formato DD/MM/YYYY
    En cambio los comprobantes de pago suelen tener la fecha de vencimiento en el nombre del archivo en el formato YYYY.MM.DD
    Devolver un json que tenga este contenido: category, filename,vencimiento
    Texto: {text[:1500]}
    Nombre del archivo: {filename}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",  # ejemplo: "TheBloke/Mistral-7B-Instruct-GGUF"
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    json = response.choices[0].message.content.strip()
    return json

def organize_pdfs():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    for filename in os.listdir(INPUT_FOLDER):
        if not filename.lower().endswith(".pdf"):
            continue

        pdf_path = os.path.join(INPUT_FOLDER, filename)
        print(f"Procesando {filename}...")

        text = extract_text_from_pdf(pdf_path)
        json = classify_document(filename,text)
        print(f"respuesta {json}")

        # break

        # Crear carpeta destino
        category_folder = os.path.join(OUTPUT_FOLDER, category)
        os.makedirs(category_folder, exist_ok=True)

        # Mover archivo
        shutil.move(pdf_path, os.path.join(category_folder, filename))
        print(f" → Movido a {category_folder}")

if __name__ == "__main__":
    organize_pdfs()
