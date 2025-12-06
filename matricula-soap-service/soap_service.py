from flask import Flask, request, Response
from flask_cors import CORS
from lxml import etree
from database_config import DatabaseConfig

# Inicializar la aplicación Flask
app = Flask(__name__)
CORS(app)

# --- Funciones de Lógica de Negocio ---

def registrar_alumno(data):
    """Registra un nuevo alumno en la base de datos."""
    try:
        conn = DatabaseConfig.get_connection()
        if not conn:
            return _create_soap_fault("Error de Base de Datos", "No se pudo conectar a la base de datos.")

        cursor = conn.cursor()
        
        # Extraer datos del XML, ajustado al formato del frontend
        matricula = data.findtext('.//matricula')
        nombre = data.findtext('.//nombre')
        apellido = data.findtext('.//apellido')  # El frontend envía 'apellido'

        # Validar los datos mínimos requeridos
        if not all([matricula, nombre, apellido]):
            return _create_soap_fault("Datos Incompletos", "Los campos matricula, nombre y apellido son obligatorios.")

        # Adaptar 'apellido' a la estructura de la BD (apellido_paterno, apellido_materno)
        apellido_paterno = apellido
        apellido_materno = ''  # Se envía cadena vacía porque la BD no permite NULL

        # Leer otros campos que podrían ser opcionales
        # Se asignan valores por defecto si no existen para cumplir con las restricciones NOT NULL de la BD
        email = data.findtext('.//email') or ''
        telefono = data.findtext('.//telefono') or ''
        carrera = data.findtext('.//carrera') or ''
        semestre_str = data.findtext('.//semestre')
        semestre = int(semestre_str) if semestre_str and semestre_str.isdigit() else 0  # Asumimos 0 como default

        query = """
            INSERT INTO alumnos (matricula, nombre, apellido_paterno, apellido_materno, email, telefono, carrera, semestre)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (matricula, nombre, apellido_paterno, apellido_materno, email, telefono, carrera, semestre))
        conn.commit()

        # Crear la respuesta SOAP con el namespace correcto para que el frontend la valide
        NS_SCH = "http://www.example.com/alumnos/schema"
        response_xml = etree.Element(f"{{{NS_SCH}}}RegistrarAlumnoResponse", nsmap={'sch': NS_SCH})
        etree.SubElement(response_xml, f"{{{NS_SCH}}}mensaje").text = "Alumno registrado exitosamente."
        etree.SubElement(response_xml, f"{{{NS_SCH}}}matricula").text = matricula
        return _create_soap_response(response_xml)

    except Exception as e:
        # Si algo falla, devolvemos un SOAP Fault
        return _create_soap_fault("Error Interno", f"Ocurrió un error: {str(e)}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

def consultar_alumno(data):
    """Consulta un alumno por su matrícula."""
    try:
        matricula = data.findtext('.//matricula')
        if not matricula:
            return _create_soap_fault("Dato Requerido", "La matrícula es necesaria para la consulta.")

        conn = DatabaseConfig.get_connection()
        if not conn:
            return _create_soap_fault("Error de Base de Datos", "No se pudo conectar a la base de datos.")

        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM alumnos WHERE matricula = %s", (matricula,))
        alumno = cursor.fetchone()

        response_xml = etree.Element("ConsultarAlumnoResponse")
        if alumno:
            alumno_element = etree.SubElement(response_xml, "alumno")
            for key, value in alumno.items():
                etree.SubElement(alumno_element, str(key)).text = str(value)
        else:
            etree.SubElement(response_xml, "mensaje").text = "Alumno no encontrado."
        
        return _create_soap_response(response_xml)

    except Exception as e:
        return _create_soap_fault("Error Interno", f"Ocurrió un error: {str(e)}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

def eliminar_alumnos(data):
    """Elimina una lista de alumnos por sus matrículas."""
    try:
        matriculas = [m.text for m in data.findall('.//matricula')]
        if not matriculas:
            return _create_soap_fault("Datos Requeridos", "Se necesita al menos una matrícula para eliminar.")

        conn = DatabaseConfig.get_connection()
        if not conn:
            return _create_soap_fault("Error de Base de Datos", "No se pudo conectar a la base de datos.")

        cursor = conn.cursor()
        
        # Prepara la consulta para eliminar múltiples registros
        format_strings = ','.join(['%s'] * len(matriculas))
        query = f"DELETE FROM alumnos WHERE matricula IN ({format_strings})"
        
        cursor.execute(query, tuple(matriculas))
        conn.commit()

        response_xml = etree.Element("EliminarListaAlumnosResponse")
        etree.SubElement(response_xml, "mensaje").text = f"{cursor.rowcount} alumno(s) eliminado(s)."
        return _create_soap_response(response_xml)

    except Exception as e:
        return _create_soap_fault("Error Interno", f"Ocurrió un error: {str(e)}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

def obtener_todos_los_alumnos():
    """Obtiene la lista de todos los alumnos registrados."""
    try:
        conn = DatabaseConfig.get_connection()
        if not conn:
            return _create_soap_fault("Error de Base de Datos", "No se pudo conectar a la base de datos.")

        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM alumnos")
        alumnos = cursor.fetchall()

        response_xml = etree.Element("ObtenerTodosLosAlumnosResponse")
        lista_alumnos = etree.SubElement(response_xml, "lista_alumnos")
        
        for alumno in alumnos:
            alumno_element = etree.SubElement(lista_alumnos, "alumno")
            for key, value in alumno.items():
                etree.SubElement(alumno_element, str(key)).text = str(value)
        
        return _create_soap_response(response_xml)

    except Exception as e:
        return _create_soap_fault("Error Interno", f"Ocurrió un error: {str(e)}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# --- Funciones Auxiliares SOAP ---

def _create_soap_response(body_element):
    """Crea una respuesta SOAP estándar envolviendo el contenido del body."""
    envelope = etree.Element("{http://schemas.xmlsoap.org/soap/envelope/}Envelope")
    body = etree.SubElement(envelope, "{http://schemas.xmlsoap.org/soap/envelope/}Body")
    body.append(body_element)
    
    xml_str = etree.tostring(envelope, pretty_print=True, xml_declaration=True, encoding='UTF-8')
    return Response(xml_str, mimetype='application/soap+xml; charset=utf-8')

def _create_soap_fault(fault_code, fault_string):
    """Crea una respuesta de error SOAP (SOAP Fault)."""
    envelope = etree.Element("{http://schemas.xmlsoap.org/soap/envelope/}Envelope")
    body = etree.SubElement(envelope, "{http://schemas.xmlsoap.org/soap/envelope/}Body")
    fault = etree.SubElement(body, "{http://schemas.xmlsoap.org/soap/envelope/}Fault")
    
    etree.SubElement(fault, "faultcode").text = fault_code
    etree.SubElement(fault, "faultstring").text = fault_string
    
    xml_str = etree.tostring(envelope, pretty_print=True, xml_declaration=True, encoding='UTF-8')
    return Response(xml_str, status=500, mimetype='application/soap+xml; charset=utf-8')

# --- Endpoint Principal ---

@app.route("/soap", methods=["POST"])
def soap_endpoint():
    """
    Endpoint principal que recibe las peticiones SOAP, identifica la operación
    y la delega a la función correspondiente.
    """
    try:
        # Obtener el cuerpo del request XML
        xml_data = request.get_data()
        if not xml_data:
            return _create_soap_fault("Petición Vacía", "No se recibió contenido XML.")

        # Parsear el XML y eliminar namespaces para facilitar la búsqueda
        root = etree.fromstring(xml_data)
        # El siguiente bucle elimina los namespaces de las etiquetas del XML.
        # Esto simplifica las búsquedas posteriores (ej. root.find('Body')),
        # ya que no es necesario especificar el namespace completo.
        for elem in root.getiterator():
            if not isinstance(elem, etree._Element):
                continue
            elem.tag = etree.QName(elem).localname
        
        # Identificar la operación solicitada en el cuerpo del SOAP
        body = root.find("Body")
        if body is None or len(body) == 0:
            return _create_soap_fault("Cuerpo SOAP Inválido", "El cuerpo de la petición SOAP está vacío o mal formado.")
            
        operation_element = body[0]
        operation_name = operation_element.tag

        # Mapeo de operaciones a funciones
        operations = {
            "RegistrarAlumnoRequest": registrar_alumno,
            "ConsultarAlumnoPorMatricula": consultar_alumno,
            "EliminarListaAlumnos": eliminar_alumnos,
            "ObtenerTodosLosAlumnos": obtener_todos_los_alumnos,
        }

        # Ejecutar la operación correspondiente
        if operation_name in operations:
            if operation_name == "ObtenerTodosLosAlumnos":
                return operations[operation_name]() # No requiere datos del cuerpo
            return operations[operation_name](operation_element)
        else:
            return _create_soap_fault("Operación Desconocida", f"La operación '{operation_name}' no es soportada.")

    except etree.XMLSyntaxError:
        return _create_soap_fault("XML Mal Formado", "La petición contiene XML inválido.")
    except Exception as e:
        return _create_soap_fault("Error Inesperado", f"Ha ocurrido un error inesperado en el servidor: {str(e)}")


if __name__ == "__main__":
    # Inicializar la base de datos al arrancar la aplicación
    print("Inicializando la base de datos...")
    DatabaseConfig.init_database()
    
    # Iniciar el servidor de Flask
    print("Iniciando servidor Flask en el puerto 5000...")
    app.run(host="0.0.0.0", port=5001, debug=True)