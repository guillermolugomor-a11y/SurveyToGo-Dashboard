"""
descargar_y_tabular.py
Script para descargar todas las entrevistas de una encuesta desde la API de SurveyToGo
y tabular sus respuestas en un archivo de Excel y CSV ordenado.
"""

import os
import re
import sys
import json
import logging
import requests
import xml.etree.ElementTree as ET
import pandas as pd
from dotenv import load_dotenv

# Configuración de Logs / Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("DescargaTabular")

# Cargar variables de entorno del archivo .env
load_dotenv()

BASE_URL = "https://api.dooblo.net/newapi"

def parse_interview_xml(xml_text):
    """
    Parsea el XML de respuestas de una o más entrevistas y extrae las variables estructuradas.
    """
    if not xml_text or not xml_text.strip():
        return []
        
    try:
        root = ET.fromstring(xml_text)
    except Exception as e:
        logger.error(f"Error parseando el texto XML de entrevistas: {e}")
        return []

    interviews_data = []

    # Cada nodo <Subject> es una entrevista individual
    subjects = root.findall('.//Subject')
    for subject in subjects:
        inner_id = subject.get("InnerID")
        
        # Datos meta/cabecera de la entrevista
        data = {
            "InterviewID": inner_id,
            "Date": getattr(subject.find('./Date'), 'text', ''),
            "SurveyorName": getattr(subject.find('./SurveyorName'), 'text', ''),
            "Duration": getattr(subject.find('./Duration'), 'text', ''),
            "Completed": getattr(subject.find('./Completed'), 'text', ''),
            "StopQuestion": getattr(subject.find('./StopQuestion'), 'text', ''),
            "SurveyVersion": getattr(subject.find('./SurveyVersion'), 'text', ''),
            "QualityControlFlag": getattr(subject.find('./QualityControlFlag'), 'text', ''),
            "DeviceModel": getattr(subject.find('./DeviceModel'), 'text', ''),
            "LastModifiedTime": getattr(subject.find('./LastModifiedTime'), 'text', ''),
        }

        # Iterar sobre las preguntas del cuestionario
        questions = subject.findall('.//Question')
        for q in questions:
            var_name = getattr(q.find('./Variable'), 'text', None)
            if not var_name:
                continue
                
            q_type = getattr(q.find('./QType'), 'text', '')
            
            if q_type == 'eqtNumeric':
                val = getattr(q.find('./QuestionAnswer'), 'text', None)
                data[var_name] = float(val) if val and val.replace('.', '', 1).isdigit() else val
                
            elif q_type == 'eqtFreeText':
                data[var_name] = getattr(q.find('./QuestionAnswer'), 'text', '')
                
            elif q_type == 'eqtAmerican':
                # Pregunta de opción múltiple simple (ej. F2, F3, F4, P1, P2...)
                ans_node = q.find('.//Answers/Answer')
                if ans_node is not None:
                    code = getattr(ans_node.find('./Code'), 'text', '')
                    text = getattr(ans_node.find('./Text'), 'text', '')
                    # Limpiamos prefijos de texto como "1 Televisión" -> "Televisión"
                    clean_text = re.sub(r'^\d+[)\.\s-]*\s*', '', text) if text else ''
                    data[f"{var_name}_Code"] = code
                    data[f"{var_name}_Text"] = clean_text
                else:
                    data[f"{var_name}_Code"] = ''
                    data[f"{var_name}_Text"] = ''
                    
            elif q_type == 'eqtMultiTopics':
                # Pregunta de matriz / múltiples temas (ej. P7, P8, P9, etc.)
                topics = q.find('./Topics')
                if topics is not None:
                    for topic in topics.findall('./Topic'):
                        topic_var = getattr(topic.find('./TopicVariable'), 'text', None)
                        if not topic_var:
                            continue
                            
                        topic_ans = getattr(topic.find('./TopicAnswer'), 'text', '')
                        
                        # Intentar leer respuesta estructurada
                        ans_node = topic.find('.//Answers/Answer')
                        if ans_node is not None:
                            code = getattr(ans_node.find('./Code'), 'text', '')
                            text = getattr(ans_node.find('./Text'), 'text', '')
                            clean_text = re.sub(r'^\d+[)\.\s-]*\s*', '', text) if text else ''
                            data[f"{topic_var}_Code"] = code
                            data[f"{topic_var}_Text"] = clean_text
                        else:
                            # Fallback con el texto crudo del TopicAnswer
                            if topic_ans and topic_ans != "-1":
                                clean_ans = re.sub(r'^\d+[)\.\s-]*\s*', '', topic_ans)
                                data[f"{topic_var}_Text"] = clean_ans
                                m_code = re.match(r'^(\d+)', topic_ans)
                                data[f"{topic_var}_Code"] = m_code.group(1) if m_code else ''
                            else:
                                data[f"{topic_var}_Code"] = ''
                                data[f"{topic_var}_Text"] = ''
            else:
                data[var_name] = getattr(q.find('./QuestionAnswer'), 'text', '')

        interviews_data.append(data)
        
    return interviews_data

def main():
    # Cargar credenciales
    api_key = os.environ.get("S2T_API_KEY")
    username = os.environ.get("S2T_USERNAME")
    password = os.environ.get("S2T_PASSWORD")
    
    if not (api_key and username and password):
        logger.error("No se encontraron credenciales. Por favor configure su archivo .env primero.")
        sys.exit(1)
        
    auth = (f"{api_key.strip()}/{username.strip()}", password.strip())
    headers = {"Accept": "text/xml"}
    
    # ID de tu encuesta activa
    survey_id = "630f286d-fd40-4b9f-af0b-085df6066286"
    logger.info(f"Iniciando descarga para la encuesta ID: {survey_id}")
    
    # 1. Descargar todos los IDs de entrevistas
    logger.info("Obteniendo la lista completa de IDs de entrevistas...")
    r_ids = requests.get(f"{BASE_URL}/SurveyInterviewIDs", auth=auth, params={"surveyID": survey_id})
    if r_ids.status_code != 200:
        logger.error(f"Error al consultar IDs de entrevistas: {r_ids.status_code} - {r_ids.text}")
        sys.exit(1)
        
    interview_ids = r_ids.json()
    total_interviews = len(interview_ids)
    logger.info(f"Se encontraron un total de {total_interviews} entrevistas en el servidor.")
    
    if total_interviews == 0:
        logger.info("No hay datos que descargar.")
        return

    # 2. Descargar datos en lotes de 99 (límite oficial de la API de Dooblo)
    batch_size = 99
    all_parsed_interviews = []
    
    for i in range(0, total_interviews, batch_size):
        batch = interview_ids[i:i + batch_size]
        batch_num = i // batch_size + 1
        logger.info(f"Descargando lote {batch_num} ({len(batch)} entrevistas)...")
        
        params = {
            "subjectIDs": ",".join(map(str, batch)),
            "surveyID": survey_id,
            "onlyHeaders": "false",
            "includeNulls": "true"
        }
        
        try:
            r_data = requests.get(f"{BASE_URL}/SurveyInterviewData", auth=auth, params=params, headers=headers)
            if r_data.status_code == 200:
                parsed_batch = parse_interview_xml(r_data.text)
                all_parsed_interviews.extend(parsed_batch)
                logger.info(f"Lote {batch_num} descargado y procesado con éxito.")
            else:
                logger.error(f"Error en lote {batch_num}: código {r_data.status_code} - {r_data.text}")
        except Exception as e:
            logger.error(f"Excepción al descargar el lote {batch_num}: {e}")

    # 3. Guardar y exportar los resultados a Excel y CSV
    if all_parsed_interviews:
        df = pd.DataFrame(all_parsed_interviews)
        
        # Reordenar las columnas meta al principio si existen
        meta_cols = ["InterviewID", "Date", "SurveyorName", "Duration", "Completed", "StopQuestion", "SurveyVersion", "QualityControlFlag"]
        cols = [c for c in meta_cols if c in df.columns] + [c for c in df.columns if c not in meta_cols]
        df = df[cols]
        
        # Exportar a Excel
        excel_file = "encuestas_tabuladas.xlsx"
        df.to_excel(excel_file, index=False)
        logger.info(f"¡Datos tabulados exportados exitosamente a {excel_file}!")
        
        # Exportar a CSV
        csv_file = "encuestas_tabuladas.csv"
        df.to_csv(csv_file, index=False, encoding="utf-8-sig")
        logger.info(f"¡Datos tabulados exportados exitosamente a {csv_file}!")
    else:
        logger.warning("No se pudo extraer ninguna información de entrevistas.")

if __name__ == "__main__":
    main()
