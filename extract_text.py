import xml.etree.ElementTree as ET
import os

namespaces = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'pkg': 'http://schemas.microsoft.com/office/2006/xmlPackage'
}

def extract_text(xml_file, output_file):
    if not os.path.exists(xml_file):
        print(f"El archivo {xml_file} no existe.")
        return
        
    print(f"Leyendo {xml_file}...")
    tree = ET.parse(xml_file)
    root = tree.getroot()
    
    paragraphs = []
    # Find all paragraph (w:p) elements
    for p in root.findall('.//w:p', namespaces):
        p_text = []
        for t in p.findall('.//w:t', namespaces):
            if t.text:
                p_text.append(t.text)
        text = "".join(p_text).strip()
        if text:
            paragraphs.append(text)
            
    print(f"Se encontraron {len(paragraphs)} párrafos de texto.")
    with open(output_file, 'w', encoding='utf-8') as f:
        for p in paragraphs:
            f.write(p + '\n')
    print(f"Texto extraído guardado en {output_file}")

if __name__ == "__main__":
    extract_file = "cuestionario.xml"
    out_file = "cuestionario_texto.txt"
    extract_text(extract_file, out_file)
