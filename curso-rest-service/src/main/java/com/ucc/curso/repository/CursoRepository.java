package com.ucc.curso.repository;

import com.ucc.curso.model.Curso;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

@Repository
public interface CursoRepository extends JpaRepository<Curso, Long> {
    Optional<Curso> findByNombre(String nombre);
    List<Curso> findByNombreContainingIgnoreCase(String nombre);
    List<Curso> findByFechaInicio(LocalDate fechaInicio);
}
