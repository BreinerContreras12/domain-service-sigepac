# -*- coding: utf-8 -*-
"""
Script maestro final: ensambla todas las secciones y guarda el documento
'Desglose_Arquitectura_Archivos_SIGEPAC.docx'
"""
import os
import sys
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from data_helpers import (
    set_cell_background, set_cell_margins, add_header_styled,
    add_paragraph_styled, add_callout_box
)
from data_part1 import build_section_root_and_docs, build_section_docs_entregas, build_section_resources_and_entry
from data_part2 import build_section_domain
from data_part3 import build_section_application
from data_part4 import build_section_infrastructure, build_section_tests

def build_document():
    doc = Document()
    
    # 1 inch margins all around
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)

    # ----------------- PORTADA / ENCABEZADO FORMAL -----------------
    p_inst = doc.add_paragraph()
    p_inst.paragraph_format.space_before = Pt(0)
    p_inst.paragraph_format.space_after = Pt(2)
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_inst = p_inst.add_run("UNIVERSIDAD DE PAMPLONA · INGENIERÍA DEL SOFTWARE III")
    r_inst.font.name = 'Calibri'
    r_inst.font.size = Pt(11)
    r_inst.bold = True
    r_inst.font.color.rgb = RGBColor(100, 100, 100)
    
    p_subinst = doc.add_paragraph()
    p_subinst.paragraph_format.space_before = Pt(0)
    p_subinst.paragraph_format.space_after = Pt(12)
    p_subinst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = p_subinst.add_run("Prof. Carlos Arturo Barrientos Suárez · Octubre - Noviembre 2026")
    r_sub.font.name = 'Calibri'
    r_sub.font.size = Pt(9.5)
    r_sub.italic = True
    r_sub.font.color.rgb = RGBColor(120, 120, 120)
    
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(8)
    p_title.paragraph_format.space_after = Pt(4)
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run("CATÁLOGO MAESTRO DE ARCHIVOS Y GUÍA ARQUITECTÓNICA COMPLETA")
    r_title.font.name = 'Calibri'
    r_title.font.size = Pt(20)
    r_title.bold = True
    r_title.font.color.rgb = RGBColor(27, 54, 93)
    
    p_subtitle = doc.add_paragraph()
    p_subtitle.paragraph_format.space_before = Pt(0)
    p_subtitle.paragraph_format.space_after = Pt(16)
    p_subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_subt = p_subtitle.add_run("Desglose Exhaustivo de los 146 Archivos · Arquitectura Hexagonal · Domain-Driven Design (DDD)")
    r_subt.font.name = 'Calibri'
    r_subt.font.size = Pt(12)
    r_subt.font.color.rgb = RGBColor(41, 128, 185)
    
    # Divider line
    p_div = doc.add_paragraph()
    p_div.paragraph_format.space_before = Pt(0)
    p_div.paragraph_format.space_after = Pt(14)
    p_div.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_div = p_div.add_run("Proyecto: SIGEPAC (Domain Service) · Grupo 4 · Historias de Usuario HU-8 a HU-12")
    r_div.font.name = 'Calibri'
    r_div.font.size = Pt(10)
    r_div.bold = True
    r_div.font.color.rgb = RGBColor(52, 73, 94)

    # ----------------- RESUMEN GLOBAL Y TABLA -----------------
    add_header_styled(doc, "Resumen Global y Clasificación de Archivos", level=1)
    add_paragraph_styled(doc, "El backend `domain-service-sigepac` se encuentra organizado de forma estricta según los principios de la **Arquitectura Hexagonal (Puertos y Adaptadores)** y **Domain-Driven Design (DDD)**. Contiene un total exacto de **146 archivos** clasificados como se detalla a continuación:")
    
    table = doc.add_table(rows=1, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    headers = ["Capa / Carpeta", "N.° Archivos", "Naturaleza Tecnológica", "Responsabilidad Principal"]
    col_widths = [Inches(1.8), Inches(0.9), Inches(1.8), Inches(2.0)]
    
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].width = col_widths[i]
        set_cell_background(hdr_cells[i], "1B365D")
        set_cell_margins(hdr_cells[i], top=100, bottom=100, left=140, right=140)
        p = hdr_cells[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        run = p.add_run(title)
        run.bold = True
        run.font.name = 'Calibri'
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(255, 255, 255)
        
    data_rows = [
        ("Raíz del Proyecto", "6", "Maven, git, http, html", "Configuración de entorno, descriptor pom.xml y cliente HTTP."),
        ("docs/entregas/", "10", "Word (.docx), Markdown, PDF, Python", "Entregables oficiales Semanas 9 y 10 (Fichas RUP/Cascada y Deuda)."),
        ("src/main/resources/", "2", "YAML", "Perfiles de Spring Boot para desarrollo (H2) y producción (Postgres)."),
        ("Punto de Entrada", "1", "Java (Spring Boot)", "Clase principal bootstrap con @SpringBootApplication."),
        ("domain/ (Núcleo Puro)", "30", "Java Puro (0 Frameworks)", "Entidades (7), Value Objects (6), Servicios de Dominio (3) y Excepciones (14)."),
        ("application/ (Orquestación)", "30", "Java Puro (0 Frameworks)", "Puertos In (11), Comandos (6), Resultados (3), Puertos Out (5) y Servicios (5)."),
        ("infrastructure/ (Borde)", "36", "Spring Boot, JPA, JJWT, Web", "Controladores REST (4), DTOs (12), Adaptadores JPA (4), Entidades JPA (4), Mappers (3), Repositorios (3), Config (1) y Seguridad (5)."),
        ("src/test/java/ (Suite Pruebas)", "31", "JUnit 5, MockMvc, ArchUnit", "Reglas de arquitectura (1), Dominio (7), Aplicación (5), Contratos LSP (6), Persistencia (4), REST (2), Seguridad (1) y Dobles en Memoria (5)."),
        ("TOTAL EXACTO", "146", "128 Java + 18 Soporte", "Aislamiento total del núcleo con respecto a la infraestructura.")
    ]
    
    for row_idx, data in enumerate(data_rows):
        row_cells = table.add_row().cells
        bg_hex = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        if row_idx == len(data_rows) - 1:
            bg_hex = "EBF5FB" # Highlight total row
            
        for i, val in enumerate(data):
            row_cells[i].width = col_widths[i]
            set_cell_background(row_cells[i], bg_hex)
            set_cell_margins(row_cells[i], top=70, bottom=70, left=140, right=140)
            p = row_cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            run = p.add_run(val)
            run.font.name = 'Calibri'
            run.font.size = Pt(9.0)
            if row_idx == len(data_rows) - 1 or i == 0:
                run.bold = True
            run.font.color.rgb = RGBColor(40, 40, 40)
            
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(6)

    # ----------------- CONSTRUCCIÓN DE CADA CAPA -----------------
    print("Building section: Root & Docs...")
    build_section_root_and_docs(doc)
    build_section_docs_entregas(doc)
    build_section_resources_and_entry(doc)
    
    print("Building section: Domain...")
    build_section_domain(doc)
    
    print("Building section: Application...")
    build_section_application(doc)
    
    print("Building section: Infrastructure...")
    build_section_infrastructure(doc)
    
    print("Building section: Tests...")
    build_section_tests(doc)
    
    output_path = os.path.join(os.getcwd(), "Desglose_Arquitectura_Archivos_SIGEPAC.docx")
    print(f"Saving document to: {output_path}")
    doc.save(output_path)
    print("DOCUMENT CREATED SUCCESSFULLY!")

if __name__ == "__main__":
    build_document()
