"""
conexion_s2t.py
Script interactivo para conectar e interactuar con la API REST de SurveyToGo (Dooblo).
"""

import os
import sys
import json
import requests
from dotenv import load_dotenv

# Base URL oficial de SurveyToGo
BASE_URL = "https://api.dooblo.net/newapi"

def main():
    # Cargar variables desde el archivo .env si existe
    load_dotenv()

    print("=" * 60)
    print(" CONEXIÓN A LA API DE SURVEYTOGO ".center(60, "="))
    print("=" * 60)

    # 1. Intentar obtener credenciales del archivo .env o del entorno
    api_key = os.environ.get("S2T_API_KEY")
    username = os.environ.get("S2T_USERNAME")
    password = os.environ.get("S2T_PASSWORD")

    # Si faltan credenciales, solicitarlas de forma interactiva
    if not (api_key and username and password):
        print("No se encontraron credenciales en el archivo .env.")
        print("Por favor, ingrese sus credenciales de SurveyToGo:\n")
        
        if not api_key:
            api_key = input("1. API Key de la Organización (ej. ed43de5c-d58f-40a6-840a-bae44dbb476f): ").strip()
        else:
            print(f"1. API Key de la Organización: {api_key}")
            
        if not username:
            username = input("2. Nombre de usuario (ej. Daniel Sotelo): ").strip()
        else:
            print(f"2. Nombre de usuario: {username}")
            
        password = input("3. Contraseña de su cuenta de SurveyToGo: ").strip()
        
        # Preguntar si desea guardar las credenciales en .env
        guardar = input("\n¿Desea guardar estas credenciales en un archivo '.env' para no volver a escribirlas? (s/n): ").strip().lower()
        if guardar == 's':
            try:
                with open(".env", "w", encoding="utf-8") as f:
                    f.write(f"S2T_API_KEY={api_key}\n")
                    f.write(f"S2T_USERNAME={username}\n")
                    f.write(f"S2T_PASSWORD={password}\n")
                print("[+] Credenciales guardadas en el archivo '.env' con éxito.\n")
            except Exception as e:
                print(f"[!] Error al crear el archivo .env: {e}\n")

    # Formato de usuario requerido por Dooblo Basic Auth: API_KEY/Username
    user_id = f"{api_key}/{username}"
    auth = (user_id, password)

    print("\n[ Paso 1 ] Probando conectividad básica con el servidor...")
    try:
        # Probamos el endpoint /Version que no requiere credenciales
        r_version = requests.get(f"{BASE_URL}/Version", timeout=10)
        if r_version.status_code == 200:
            print(f" -> Conexión física establecida. Versión del servidor API: {r_version.text}")
        else:
            print(f" -> Error inesperado del servidor: {r_version.status_code}")
    except requests.exceptions.Timeout:
        print("\n[!] Error: Tiempo de espera agotado al conectar a api.dooblo.net.")
        print("Compruebe su conexión a Internet o si hay un Firewall/Proxy bloqueando el tráfico.")
        return
    except Exception as e:
        print(f"\n[!] Error de conexión: {e}")
        return

    print("\n[ Paso 2 ] Autenticando con sus credenciales...")
    # Probamos obtener el saldo de créditos (Account/GetCreditBalance) que sí requiere autenticación
    url_balance = f"{BASE_URL}/Account/GetCreditBalance"
    try:
        response = requests.get(url_balance, auth=auth, timeout=10)
        
        if response.status_code == 200:
            print(" -> ¡AUTENTICACIÓN EXITOSA!")
            print(f" -> Saldo de créditos obtenido: {response.text}\n")
        elif response.status_code == 401:
            print("\n[!] Error de Autenticación (401): Credenciales incorrectas.")
            print("Verifique que la API Key, el Usuario y la Contraseña sean correctos.")
            print("Nota: La contraseña debe ser la que usa para ingresar a su cuenta de SurveyToGo.")
            return
        elif response.status_code == 404:
            print("\n[!] Error 404: Ruta no encontrada. Verifique la dirección base de la API.")
            return
        else:
            print(f"\n[!] Error del servidor ({response.status_code}): {response.text}")
            return
    except Exception as e:
        print(f"\n[!] Error al autenticar: {e}")
        return

    # Menú interactivo de opciones
    while True:
        print("=" * 50)
        print(" MENÚ DE OPCIONES ")
        print("=" * 50)
        print("1. Ver Saldo de Créditos")
        print("2. Ver Estado del Almacenamiento")
        print("3. Listar Encuestas Activas (últimos 30 días)")
        print("4. Obtener IDs de Entrevistas de una encuesta")
        print("5. Salir")
        print("=" * 50)
        
        opcion = input("Seleccione una opción (1-5): ").strip()
        
        if opcion == "1":
            try:
                r = requests.get(f"{BASE_URL}/Account/GetCreditBalance", auth=auth)
                print("\n--- SALDO DE CRÉDITOS ---")
                print(r.text)
                print()
            except Exception as e:
                print(f"Error: {e}")
                
        elif opcion == "2":
            try:
                r = requests.get(f"{BASE_URL}/Account/GetStorageStatus", auth=auth)
                print("\n--- ESTADO DE ALMACENAMIENTO ---")
                try:
                    print(json.dumps(r.json(), indent=4, ensure_ascii=False))
                except Exception:
                    print(r.text)
                print()
            except Exception as e:
                print(f"Error: {e}")
                
        elif opcion == "3":
            try:
                print("\nConsultando encuestas activas...")
                params = {"daysBack": 30, "byColumn": "LastModified"}
                r = requests.get(f"{BASE_URL}/Surveys/GetActiveSurveys", auth=auth, params=params)
                if r.status_code == 200:
                    print("\n--- ENCUESTAS ACTIVAS ---")
                    try:
                        print(json.dumps(r.json(), indent=4, ensure_ascii=False))
                    except Exception:
                        print(r.text)
                else:
                    print(f"Error ({r.status_code}): {r.text}")
                print()
            except Exception as e:
                print(f"Error: {e}")
                
        elif opcion == "4":
            survey_id = input("\nIngrese el ID de la encuesta (Survey ID): ").strip()
            if not survey_id:
                print("ID vacío.")
                continue
            try:
                print(f"Consultando IDs de entrevistas para encuesta {survey_id}...")
                params = {"surveyID": survey_id}
                r = requests.get(f"{BASE_URL}/SurveyInterviewIDs", auth=auth, params=params)
                if r.status_code == 200:
                    print("\n--- IDS DE ENTREVISTAS ENCONTRADOS ---")
                    try:
                        ids = r.json()
                        print(f"Total encontrados: {len(ids)}")
                        print(ids)
                    except Exception:
                        print(r.text)
                else:
                    print(f"Error ({r.status_code}): {r.text}")
                print()
            except Exception as e:
                print(f"Error: {e}")
                
        elif opcion == "5":
            print("\n¡Hasta luego!")
            break
        else:
            print("\nOpción no válida. Intente de nuevo.\n")

if __name__ == "__main__":
    main()