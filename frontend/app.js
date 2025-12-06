document.addEventListener('DOMContentLoaded', () => {
    // URLs de los servicios
    const SOAP_ENDPOINT = 'http://localhost:5001/soap';
    const REST_ENDPOINT = 'http://localhost:8080/api/cursos';

    // --- ELEMENTOS DEL DOM ---
    // Formularios SOAP
    const formSoapRegistrar = document.getElementById('form-soap-registrar');
    const formSoapEliminar = document.getElementById('form-soap-eliminar');
    // Formularios REST
    const formRestRegistrar = document.getElementById('form-rest-registrar');
    const formRestBuscar = document.getElementById('form-rest-buscar');
    const formRestEditar = document.getElementById('form-rest-editar');
    // Contenedor de tarjeta de edición
    const editCard = document.getElementById('edit-card');
    const searchResultsDiv = document.getElementById('search-results');
    // Contenedor de mensajes
    const messagesDiv = document.getElementById('messages');

    // --- FUNCIÓN PARA MOSTRAR MENSAJES ---
    const mostrarMensaje = (mensaje, esError = false) => {
        const alertType = esError ? 'alert-danger' : 'alert-success';
        const messageElement = document.createElement('div');
        messageElement.className = `alert ${alertType} alert-dismissible fade show`;
        messageElement.role = 'alert';
        messageElement.innerHTML = `
            ${mensaje}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        `;
        messagesDiv.appendChild(messageElement);

        // El mensaje se elimina automáticamente después de 5 segundos
        setTimeout(() => {
            messageElement.classList.remove('show');
            setTimeout(() => messageElement.remove(), 150);
        }, 5000);
    };

    // --- LÓGICA SOAP ---

    /**
     * Registra un nuevo alumno consumiendo el servicio SOAP.
     */
    const registrarAlumno = async (event) => {
        event.preventDefault();
        const nombre = document.getElementById('soap-nombre').value;
        const apellido = document.getElementById('soap-apellido').value;
        const matricula = document.getElementById('soap-matricula').value;

        // Construcción del cuerpo de la petición SOAP
        const soapRequestBody = `
            <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:sch="http://www.example.com/alumnos/schema">
               <soapenv:Header/>
               <soapenv:Body>
                  <sch:RegistrarAlumnoRequest>
                     <sch:nombre>${nombre}</sch:nombre>
                     <sch:apellido>${apellido}</sch:apellido>
                     <sch:matricula>${matricula}</sch:matricula>
                  </sch:RegistrarAlumnoRequest>
               </soapenv:Body>
            </soapenv:Envelope>`;

        try {
            const response = await fetch(SOAP_ENDPOINT, {
                method: 'POST',
                headers: { 'Content-Type': 'text/xml; charset=utf-8' },
                body: soapRequestBody,
                mode: 'cors' // Habilitar CORS
            });

            const responseText = await response.text();

            // Simulación de análisis de respuesta XML
            if (responseText.includes('RegistrarAlumnoResponse')) {
                mostrarMensaje('Alumno registrado con éxito (SOAP).');
                formSoapRegistrar.reset();
            } else {
                throw new Error('La respuesta SOAP no confirmó el registro.');
            }
        } catch (error) {
            console.error('Error en registrarAlumno (SOAP):', error);
            mostrarMensaje(`Error al registrar alumno: ${error.message}`, true);
        }
    };

    /**
     * Elimina una lista de alumnos por su matrícula consumiendo el servicio SOAP.
     */
    const eliminarListaAlumnos = async (event) => {
        event.preventDefault();
        const matriculasInput = document.getElementById('soap-matriculas-eliminar').value;
        const matriculas = matriculasInput.split(',').map(m => m.trim()).filter(m => m);

        if (matriculas.length < 2) {
            mostrarMensaje('Debe ingresar al menos 2 matrículas.', true);
            return;
        }

        const matriculasXml = matriculas.map(m => `<sch:matricula>${m}</sch:matricula>`).join('');

        const soapRequestBody = `
            <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:sch="http://www.example.com/alumnos/schema">
               <soapenv:Header/>
               <soapenv:Body>
                  <sch:EliminarAlumnosRequest>
                     ${matriculasXml}
                  </sch:EliminarAlumnosRequest>
               </soapenv:Body>
            </soapenv:Envelope>`;

        try {
            const response = await fetch(SOAP_ENDPOINT, {
                method: 'POST',
                headers: { 'Content-Type': 'text/xml; charset=utf-8' },
                body: soapRequestBody,
                mode: 'cors'
            });

            const responseText = await response.text();

            if (responseText.includes('AlumnosEliminadosCorrectamente')) {
                mostrarMensaje(`${matriculas.length} alumnos eliminados con éxito (SOAP).`);
                formSoapEliminar.reset();
            } else {
                throw new Error('La respuesta SOAP no confirmó la eliminación.');
            }
        } catch (error) {
            console.error('Error en eliminarListaAlumnos (SOAP):', error);
            mostrarMensaje(`Error al eliminar alumnos: ${error.message}`, true);
        }
    };

    // --- LÓGICA REST ---

    /**
     * Registra un nuevo curso consumiendo la API REST.
     */
    const registrarCurso = async (event) => {
        event.preventDefault();
        const curso = {
            nombre: document.getElementById('rest-nombre-curso').value,
            descripcion: document.getElementById('rest-descripcion').value,
            fechaInicio: document.getElementById('rest-fecha-inicio').value
        };

        try {
            const response = await fetch(REST_ENDPOINT, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(curso),
                mode: 'cors'
            });

            if (!response.ok) throw new Error(`Error en el servidor: ${response.status}`);
            
            const data = await response.json();
            mostrarMensaje(`Curso "${data.nombre}" registrado con ID: ${data.id} (REST).`);
            formRestRegistrar.reset();
        } catch (error) {
            console.error('Error en registrarCurso (REST):', error);
            mostrarMensaje(`Error al registrar curso: ${error.message}`, true);
        }
    };

    /**
     * Busca un curso por nombre o fecha.
     */
    const buscarCurso = async (event) => {
        event.preventDefault();
        const nombre = document.getElementById('rest-buscar-nombre').value;
        const fecha = document.getElementById('rest-buscar-fecha').value;

        if (!nombre && !fecha) {
            mostrarMensaje('Ingrese un nombre o una fecha para buscar.', true);
            return;
        }

        const queryParams = new URLSearchParams();
        if (nombre) queryParams.append('nombre', nombre);
        if (fecha) queryParams.append('fecha', fecha);

        try {
            const response = await fetch(`${REST_ENDPOINT}/buscar?${queryParams.toString()}`, {
                method: 'GET',
                mode: 'cors'
            });

            if (!response.ok) throw new Error(`Error en el servidor: ${response.status}`);

            const cursos = await response.json();

            if (cursos.length > 0) {
                // Tomamos el primer resultado para la edición
                const curso = cursos[0];
                searchResultsDiv.innerHTML = `Curso encontrado: <strong>${curso.nombre}</strong>. Puede editarlo a continuación.`;
                
                // Rellenar formulario de edición
                document.getElementById('rest-edit-id').value = curso.id;
                document.getElementById('rest-edit-nombre').value = curso.nombre;
                document.getElementById('rest-edit-descripcion').value = curso.descripcion;
                // El formato de fecha debe ser YYYY-MM-DD para el input type="date"
                document.getElementById('rest-edit-fecha').value = curso.fechaInicio.split('T')[0];

                // Mostrar la tarjeta de edición
                editCard.classList.remove('d-none');
            } else {
                mostrarMensaje('No se encontraron cursos con esos criterios.', true);
                editCard.classList.add('d-none'); // Ocultar si no hay resultados
            }
        } catch (error) {
            console.error('Error en buscarCurso (REST):', error);
            mostrarMensaje(`Error al buscar curso: ${error.message}`, true);
            editCard.classList.add('d-none');
        }
    };

    /**
     * Edita un curso existente.
     */
    const editarCurso = async (event) => {
        event.preventDefault();
        const cursoId = document.getElementById('rest-edit-id').value;
        const curso = {
            id: cursoId,
            nombre: document.getElementById('rest-edit-nombre').value,
            descripcion: document.getElementById('rest-edit-descripcion').value,
            fechaInicio: document.getElementById('rest-edit-fecha').value
        };

        try {
            const response = await fetch(`${REST_ENDPOINT}/${cursoId}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(curso),
                mode: 'cors'
            });

            if (!response.ok) throw new Error(`Error en el servidor: ${response.status}`);
            
            const data = await response.json();
            mostrarMensaje(`Curso "${data.nombre}" actualizado correctamente (REST).`);
            editCard.classList.add('d-none'); // Ocultar después de editar
            formRestBuscar.reset(); // Limpiar formulario de búsqueda
        } catch (error) {
            console.error('Error en editarCurso (REST):', error);
            mostrarMensaje(`Error al editar curso: ${error.message}`, true);
        }
    };

    // --- ASIGNACIÓN DE EVENT LISTENERS ---
    formSoapRegistrar.addEventListener('submit', registrarAlumno);
    formSoapEliminar.addEventListener('submit', eliminarListaAlumnos);
    formRestRegistrar.addEventListener('submit', registrarCurso);
    formRestBuscar.addEventListener('submit', buscarCurso);
    formRestEditar.addEventListener('submit', editarCurso);
});
