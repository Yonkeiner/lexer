import re

# --- DEFINICIÓN DE TOKENS PARA DOCKER ---

tokens = [
    ('COMMENT',     r'#.*'),                  # Comentarios (ignorar contenido)
    ('FROM',        r'\bFROM\b'),             # Instrucción de imagen base
    ('RUN',         r'\bRUN\b'),              # Ejecución de comandos
    ('CMD',         r'\bCMD\b'),              # Comando por defecto
    ('COPY',        r'\bCOPY\b'),             # Copiar archivos
    ('ADD',         r'\bADD\b'),              # Añadir archivos
    ('WORKDIR',     r'\bWORKDIR\b'),          # Directorio de trabajo
    ('EXPOSE',      r'\bEXPOSE\b'),           # Exponer puertos
    ('ENV',         r'\bENV\b'),              # Variables de entorno
    ('ENTRYPOINT',  r'\bENTRYPOINT\b'),       # Punto de entrada
    ('MAINTAINER',  r'\bMAINTAINER\b'),       # Mantenedor (deprecated pero común)
    ('USER',        r'\bUSER\b'),             # Usuario
    ('VOLUME',      r'\bVOLUME\b'),           # Volúmenes
    ('ARG',         r'\bARG\b'),              # Argumentos de construcción
    # Argumentos: Cualquier cadena que no sea palabra reservada (rutas, nombres, etc.)
    # Se permite alfanuméricos, puntos, guiones, barras, dos puntos, comillas.
    ('ARGUMENT',    r'[a-zA-Z0-9_./:\-\"\'\[\],]+'), 
    ('NEWLINE',     r'\n'),                   # Salto de línea
    ('SKIP',        r'[ \t]+'),               # Espacios y tabuladores
    ('MISMATCH',    r'.'),                    # Carácter no reconocido
]

# --- MOTOR DEL LEXER ---
# Adaptado de la función lexer 
def docker_lexer(input_text):
    # Compilar la expresión regular combinada
    token_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in tokens)
    line_num = 1
    line_start = 0
    
    # Iterar sobre las coincidencias encontradas
    for mo in re.finditer(token_regex, input_text):
        kind = mo.lastgroup
        value = mo.group()
        
        if kind == 'NEWLINE':
            line_start = mo.end()
            line_num += 1
            continue
        elif kind == 'SKIP':
            continue  # Ignorar espacios en blanco 
        elif kind == 'MISMATCH':
            # Manejo de error léxico 
            print(f"Error Léxico: '{value}' inesperado en línea {line_num}")
            continue
        
        # Calcular la columna (posición en la línea)
        column = mo.start() - line_start
        yield kind, value, line_num, column

# --- FUNCIÓN PRINCIPAL PARA PROBAR LOS EJEMPLOS ---
def run_test(test_name, docker_content):
    print(f"\n--- EJECUCIÓN: {test_name} ---")
    print(f"Contenido del Archivo:\n{docker_content}\n")
    print("-" * 40)
    print(f"{'TOKEN':<15} | {'LEXEMA':<20} | {'LÍNEA':<5} | {'COL'}")
    print("-" * 40)
    
    for token in docker_lexer(docker_content):
        # token es una tupla: (TIPO, VALOR, LINEA, COLUMNA)
        print(f"{token[0]:<15} | {token[1]:<20} | {token[2]:<5} | {token[3]}")

# ==========================================
#  3 EJEMPLOS DE EJECUCIÓN 
# ==========================================

if __name__ == '__main__':
    
    # EJEMPLO 1: Un Dockerfile básico de Python
    ejemplo_1 = """FROM python:3.9
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "app.py"]"""

    # EJEMPLO 2: Un servidor web Nginx con exposición de puertos
    ejemplo_2 = """FROM nginx:alpine
# Copiar configuración
COPY ./nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]"""

    # EJEMPLO 3: Configuración de base de datos con variables de entorno
    ejemplo_3 = """FROM postgres:13
ENV POSTGRES_USER admin
ENV POSTGRES_PASSWORD secret
VOLUME /var/lib/postgresql/data
# Fin del archivo"""

    # Ejecutar las pruebas
    run_test("Ejemplo 1: Aplicación Python", ejemplo_1)
    run_test("Ejemplo 2: Servidor Web", ejemplo_2)
    run_test("Ejemplo 3: Base de Datos", ejemplo_3)