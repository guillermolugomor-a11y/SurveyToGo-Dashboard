import http.server
import socketserver
import webbrowser
import os
import sys

PORT = 8000
Handler = http.server.SimpleHTTPRequestHandler

def main():
    # Verify required files exist
    required_files = ["index.html", "index.css", "dashboard.js"]
    missing = [f for f in required_files if not os.path.exists(f)]
    if missing:
        print(f"Error: Faltan archivos en el directorio actual: {missing}")
        sys.exit(1)
        
    print("=" * 60)
    print(" SERVIDOR LOCAL DEL DASHBOARD ".center(60, "="))
    print("=" * 60)
    print(f"Iniciando el servidor web en: http://localhost:{PORT}")
    print("Abriendo navegador web automáticamente...")
    
    # Auto-open browser in a new tab
    webbrowser.open(f"http://localhost:{PORT}")
    
    # Run server
    try:
        with socketserver.TCPServer(("", PORT), Handler) as httpd:
            print("Servidor activo. Presione Ctrl+C para cerrarlo.\n")
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido por el usuario.")
    except Exception as e:
        print(f"Error al iniciar el servidor: {e}")

if __name__ == "__main__":
    main()
