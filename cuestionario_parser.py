import re
import json

def parse_cuestionario(input_path, output_path):
    with open(input_path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f.readlines()]

    questions = []
    current_q = None
    i = 0
    total_lines = len(lines)

    while i < total_lines:
        line = lines[i]
        
        # Check if line marks a new question (e.g. F1. ..., 1. ..., 12. ...)
        match = re.match(r'^([Ff]\d+|\d+)\.\s*(.*)', line)
        if match:
            # Save the previous question if any
            if current_q:
                questions.append(current_q)
            
            q_code = match.group(1).upper()
            q_text = match.group(2)
            current_q = {
                "code": q_code,
                "text": q_text,
                "options": []
            }
            i += 1
            continue
            
        if current_q:
            # Check for table-like structures starting with "Código"
            if line.lower() in ["código", "codigo"]:
                i += 1
                # Skip header titles like "Opción", "Partido", "Problema"
                if i < total_lines and lines[i].lower() in ["opción", "opcion", "partido", "problema", "ingreso", "plataforma"]:
                    i += 1
                
                # Parse numeric/text code and options
                while i < total_lines:
                    # If we hit a new question or section, stop parsing this table
                    if re.match(r'^([Ff]\d+|\d+)\.\s*', lines[i]) or re.match(r'^[IVX]+\.\s*', lines[i]):
                        break
                    
                    code_line = lines[i]
                    if i + 1 < total_lines:
                        val_line = lines[i+1]
                        # A valid row is usually a code followed by a description
                        # Code can be digits or digit followed by close parenthesis/dot
                        clean_code = re.sub(r'[^\d]', '', code_line)
                        if clean_code and not re.match(r'^([Ff]\d+|\d+)\.\s*', val_line):
                            current_q["options"].append({
                                "code": clean_code,
                                "text": val_line
                            })
                            i += 2
                            continue
                    
                    i += 1
                continue
            
            # Simple text options (not inside a table)
            # Exclude metadata like "(ENCUESTADOR..." or sub-headers
            if line and not line.startswith("(") and not re.match(r'^[IVX]+\.\s*', line):
                # Try to extract code if it starts with digit like "1 Sí", "99) NS/NR"
                opt_match = re.match(r'^(\d+)[)\.\s]*\s*(.*)', line)
                if opt_match:
                    current_q["options"].append({
                        "code": opt_match.group(1),
                        "text": opt_match.group(2)
                    })
                else:
                    current_q["options"].append({
                        "code": str(len(current_q["options"]) + 1),
                        "text": line
                    })
        
        i += 1

    # Add the last question
    if current_q:
        questions.append(current_q)

    # Clean up option list formatting or duplicates
    for q in questions:
        seen = set()
        clean_opts = []
        for opt in q["options"]:
            opt_key = (opt["code"], opt["text"])
            if opt_key not in seen and opt["text"]:
                seen.add(opt_key)
                clean_opts.append(opt)
        q["options"] = clean_opts

    # Write output to JSON
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({"survey_structure": questions}, f, indent=4, ensure_ascii=False)
        
    print(f"Estructura del cuestionario parseada con éxito: {len(questions)} preguntas identificadas.")
    print(f"Archivo guardado en: {output_path}")

if __name__ == "__main__":
    parse_cuestionario("cuestionario_texto.txt", "cuestionario.json")
