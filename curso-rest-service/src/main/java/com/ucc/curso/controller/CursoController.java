package com.ucc.curso.controller;

import com.ucc.curso.model.Curso;
import com.ucc.curso.service.CursoService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

@RestController
@RequestMapping("/api/cursos")
@CrossOrigin("*")
public class CursoController {

    @Autowired
    private CursoService cursoService;

    @PostMapping("/")
    public ResponseEntity<Map<String, Object>> registrarCurso(@RequestBody Curso curso) {
        Map<String, Object> response = new HashMap<>();
        try {
            Curso nuevoCurso = cursoService.registrarCurso(curso);
            response.put("success", true);
            response.put("message", "Curso registrado exitosamente");
            response.put("curso", nuevoCurso);
            return new ResponseEntity<>(response, HttpStatus.CREATED);
        } catch (Exception e) {
            response.put("success", false);
            response.put("message", "Error al registrar el curso: " + e.getMessage());
            return new ResponseEntity<>(response, HttpStatus.INTERNAL_SERVER_ERROR);
        }
    }

    @GetMapping("/")
    public ResponseEntity<Map<String, Object>> obtenerTodosLosCursos() {
        Map<String, Object> response = new HashMap<>();
        try {
            List<Curso> cursos = cursoService.obtenerTodosLosCursos();
            response.put("success", true);
            response.put("cursos", cursos);
            return new ResponseEntity<>(response, HttpStatus.OK);
        } catch (Exception e) {
            response.put("success", false);
            response.put("message", "Error al obtener los cursos: " + e.getMessage());
            return new ResponseEntity<>(response, HttpStatus.INTERNAL_SERVER_ERROR);
        }
    }

    @GetMapping("/buscar/nombre/{nombre}")
    public ResponseEntity<Map<String, Object>> buscarCursosPorNombre(@PathVariable String nombre) {
        Map<String, Object> response = new HashMap<>();
        try {
            List<Curso> cursos = cursoService.buscarCursosPorNombre(nombre);
            response.put("success", true);
            response.put("cursos", cursos);
            return new ResponseEntity<>(response, HttpStatus.OK);
        } catch (Exception e) {
            response.put("success", false);
            response.put("message", "Error al buscar cursos por nombre: " + e.getMessage());
            return new ResponseEntity<>(response, HttpStatus.INTERNAL_SERVER_ERROR);
        }
    }

    @GetMapping("/buscar/fecha/{fecha}")
    public ResponseEntity<Map<String, Object>> buscarCursosPorFechaInicio(@PathVariable @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate fecha) {
        Map<String, Object> response = new HashMap<>();
        try {
            List<Curso> cursos = cursoService.buscarCursosPorFechaInicio(fecha);
            response.put("success", true);
            response.put("cursos", cursos);
            return new ResponseEntity<>(response, HttpStatus.OK);
        } catch (Exception e) {
            response.put("success", false);
            response.put("message", "Error al buscar cursos por fecha: " + e.getMessage());
            return new ResponseEntity<>(response, HttpStatus.INTERNAL_SERVER_ERROR);
        }
    }

    @PutMapping("/{id}")
    public ResponseEntity<Map<String, Object>> editarCurso(@PathVariable Long id, @RequestBody Curso curso) {
        Map<String, Object> response = new HashMap<>();
        Optional<Curso> cursoActualizado = cursoService.editarCurso(id, curso);
        if (cursoActualizado.isPresent()) {
            response.put("success", true);
            response.put("message", "Curso actualizado exitosamente");
            response.put("curso", cursoActualizado.get());
            return new ResponseEntity<>(response, HttpStatus.OK);
        } else {
            response.put("success", false);
            response.put("message", "Curso no encontrado con id: " + id);
            return new ResponseEntity<>(response, HttpStatus.NOT_FOUND);
        }
    }

    @GetMapping("/{id}")
    public ResponseEntity<Map<String, Object>> obtenerCursoPorId(@PathVariable Long id) {
        Map<String, Object> response = new HashMap<>();
        Optional<Curso> curso = cursoService.obtenerCursoPorId(id);
        if (curso.isPresent()) {
            response.put("success", true);
            response.put("curso", curso.get());
            return new ResponseEntity<>(response, HttpStatus.OK);
        } else {
            response.put("success", false);
            response.put("message", "Curso no encontrado con id: " + id);
            return new ResponseEntity<>(response, HttpStatus.NOT_FOUND);
        }
    }
}
