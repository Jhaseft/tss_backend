package com.jhaseft.tss.controller;

import com.jhaseft.tss.service.ExportService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.nio.charset.StandardCharsets;
import java.util.NoSuchElementException;

@RestController
@RequestMapping("/api")
public class ExportController {

    private static final Logger log = LoggerFactory.getLogger(ExportController.class);

    private final ExportService exportService;

    public ExportController(ExportService exportService) {
        this.exportService = exportService;
    }

    @GetMapping("/surveys/{id}/export/excel")
    public ResponseEntity<byte[]> excel(@PathVariable Long id) {
        try {
            byte[] data = exportService.generateExcel(id);
            return ResponseEntity.ok()
                    .header(HttpHeaders.CONTENT_DISPOSITION,
                            "attachment; filename=\"encuesta_" + id + ".xlsx\"")
                    .contentType(MediaType.parseMediaType(
                            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"))
                    .body(data);
        } catch (NoSuchElementException e) {
            return ResponseEntity.notFound().build();
        } catch (Exception e) {
            // Devuelve el motivo en texto (en vez de un 500 opaco) para poder diagnosticar
            // por qué falla la descarga: era el caso de I4.11 (0/4 libros entregados).
            String msg = "No se pudo generar el Excel: " + e.getClass().getSimpleName()
                    + (e.getMessage() != null ? " · " + e.getMessage() : "");
            log.error("Fallo al exportar Excel de la encuesta {}", id, e);
            return ResponseEntity.internalServerError()
                    .contentType(MediaType.TEXT_PLAIN)
                    .body(msg.getBytes(StandardCharsets.UTF_8));
        }
    }
}
