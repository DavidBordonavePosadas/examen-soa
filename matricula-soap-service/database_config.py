import mysql.connector
from mysql.connector import Error

class DatabaseConfig:
    HOST = "ballast.proxy.rlwy.net"
    PORT = 12011
    DATABASE = "railway"
    USER = "root"
    PASSWORD = "TUXmAIPSbZZSTHHwRxFSfVNUVRvzyHdj"

    @staticmethod
    def get_connection():
        """
        Obtiene una conexión a la base de datos MySQL.
        """
        try:
            connection = mysql.connector.connect(
                host=DatabaseConfig.HOST,
                port=DatabaseConfig.PORT,
                database=DatabaseConfig.DATABASE,
                user=DatabaseConfig.USER,
                password=DatabaseConfig.PASSWORD
            )
            if connection.is_connected():
                return connection
        except Error as e:
            print(f"Error al conectar a MySQL: {e}")
            return None

    @staticmethod
    def init_database():
        """
        Inicializa la base de datos y crea la tabla 'alumnos' si no existe.
        """
        connection = DatabaseConfig.get_connection()
        if connection is None:
            print("No se pudo establecer la conexión con la base de datos para la inicialización.")
            return

        try:
            cursor = connection.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS alumnos (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    matricula VARCHAR(255) UNIQUE NOT NULL,
                    nombre VARCHAR(255) NOT NULL,
                    apellido_paterno VARCHAR(255) NOT NULL,
                    apellido_materno VARCHAR(255) NOT NULL,
                    email VARCHAR(255) NOT NULL,
                    telefono VARCHAR(20),
                    carrera VARCHAR(255),
                    semestre INT,
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            print("Tabla 'alumnos' creada o ya existente.")
        except Error as e:
            print(f"Error al crear la tabla 'alumnos': {e}")
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()

if __name__ == '__main__':
    DatabaseConfig.init_database()