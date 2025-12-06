package com.ucc.curso.service;

import com.ucc.curso.model.Curso;
import com.ucc.curso.repository.CursoRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

@Service
public class CursoService {

    @Autowired
    private CursoRepository cursoRepository;

    public Curso registrarCurso(Curso curso) {
        return cursoRepository.save(curso);
    }

    public List<Curso> obtenerTodosLosCursos() {
        return cursoRepository.findAll();
    }

    public List<Curso> buscarCursosPorNombre(String nombre) {
        return cursoRepository.findByNombreContainingIgnoreCase(nombre);
    }

    public List<Curso> buscarCursosPorFechaInicio(LocalDate fechaInicio) {
        return cursoRepository.findByFechaInicio(fechaInicio);
    }

    public Optional<Curso> editarCurso(Long id, Curso cursoDetalles) {
        return cursoRepository.findById(id).map(curso -> {
            curso.setNombre(cursoDetalles.getNombre());
            curso.setDescripcion(cursoDetalles.getDescripcion());
            curso.setFechaInicio(cursoDetalles.getFechaInicio());
            curso.setFechaFin(cursoDetalles.getFechaFin());
            curso.setProfesor(cursoDetalles.getProfesor());
            curso.setCreditos(cursoDetalles.getCreditos());
            return cursoRepository.save(curso);
        });
    }

    public Optional<Curso> obtenerCursoPorId(Long id) {
        return cursoRepository.findById(id);
    }
}
