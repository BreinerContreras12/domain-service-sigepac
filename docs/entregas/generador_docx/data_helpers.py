# -*- coding: utf-8 -*-
import os
import re
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=120, bottom=120, left=160, right=160):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def add_header_styled(doc, text, level=1):
    h = doc.add_heading(level=level)
    h.paragraph_format.keep_with_next = True
    run = h.add_run(text)
    run.font.name = 'Calibri'
    
    if level == 1:
        h.paragraph_format.space_before = Pt(22)
        h.paragraph_format.space_after = Pt(6)
        run.font.size = Pt(16.5)
        run.bold = True
        run.font.color.rgb = RGBColor(27, 54, 93) # Navy
    elif level == 2:
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(4)
        run.font.size = Pt(13.0)
        run.bold = True
        run.font.color.rgb = RGBColor(41, 128, 185) # Steel Blue
    elif level == 3:
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(2)
        run.font.size = Pt(11.0)
        run.bold = True
        run.font.color.rgb = RGBColor(52, 73, 94) # Slate Blue
    return h

def add_paragraph_styled(doc, text, space_after=4, space_before=0, bold=False, italic=False, font_size=10.0, color_rgb=(40, 40, 40)):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = 1.15
    
    tokens = re.split(r'(\*\*.*?\*\*|\*.*?\*|`.*?`)', text)
    for token in tokens:
        if not token:
            continue
        if token.startswith('**') and token.endswith('**'):
            run = p.add_run(token[2:-2])
            run.bold = True
            run.font.name = 'Calibri'
            run.font.size = Pt(font_size)
            run.font.color.rgb = RGBColor(*color_rgb)
        elif token.startswith('*') and token.endswith('*'):
            run = p.add_run(token[1:-1])
            run.italic = True
            run.font.name = 'Calibri'
            run.font.size = Pt(font_size)
            run.font.color.rgb = RGBColor(*color_rgb)
        elif token.startswith('`') and token.endswith('`'):
            run = p.add_run(token[1:-1])
            run.font.name = 'Consolas'
            run.font.size = Pt(font_size - 0.5)
            run.font.color.rgb = RGBColor(180, 40, 40)
        else:
            run = p.add_run(token)
            run.font.name = 'Calibri'
            run.font.size = Pt(font_size)
            run.bold = bold
            run.italic = italic
            run.font.color.rgb = RGBColor(*color_rgb)
    return p

def add_callout_box(doc, title, paragraphs, border_color="2980B9", bg_color="F4F7F9"):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    cell = table.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_background(cell, bg_color)
    set_cell_margins(cell, top=140, bottom=140, left=200, right=200)
    
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(f'<w:tcBorders {nsdecls("w")}><w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/><w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/></w:tcBorders>')
    tcPr.append(borders)
    
    p_title = cell.paragraphs[0]
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(4)
    run_t = p_title.add_run(title)
    run_t.font.name = 'Calibri'
    run_t.font.size = Pt(10.5)
    run_t.bold = True
    run_t.font.color.rgb = RGBColor(27, 54, 93)
    
    for text in paragraphs:
        p = cell.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        tokens = re.split(r'(\*\*.*?\*\*|\*.*?\*|`.*?`)', text)
        for token in tokens:
            if not token:
                continue
            if token.startswith('**') and token.endswith('**'):
                run = p.add_run(token[2:-2])
                run.bold = True
                run.font.name = 'Calibri'
                run.font.size = Pt(9.5)
                run.font.color.rgb = RGBColor(30, 30, 30)
            elif token.startswith('*') and token.endswith('*'):
                run = p.add_run(token[1:-1])
                run.italic = True
                run.font.name = 'Calibri'
                run.font.size = Pt(9.5)
                run.font.color.rgb = RGBColor(30, 30, 30)
            elif token.startswith('`') and token.endswith('`'):
                run = p.add_run(token[1:-1])
                run.font.name = 'Consolas'
                run.font.size = Pt(9.0)
                run.font.color.rgb = RGBColor(160, 40, 40)
            else:
                run = p.add_run(token)
                run.font.name = 'Calibri'
                run.font.size = Pt(9.5)
                run.font.color.rgb = RGBColor(40, 40, 40)
                
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_after = Pt(4)

def add_file_card(doc, num, file_name, file_path, category, description, connection_details=""):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    
    r_num = p.add_run(f"[{num:03d}] ")
    r_num.font.name = 'Consolas'
    r_num.font.size = Pt(9.5)
    r_num.bold = True
    r_num.font.color.rgb = RGBColor(41, 128, 185)
    
    r_name = p.add_run(file_name)
    r_name.font.name = 'Calibri'
    r_name.font.size = Pt(10.5)
    r_name.bold = True
    r_name.font.color.rgb = RGBColor(27, 54, 93)
    
    r_cat = p.add_run(f"   ({category})")
    r_cat.font.name = 'Calibri'
    r_cat.font.size = Pt(9.0)
    r_cat.italic = True
    r_cat.font.color.rgb = RGBColor(100, 100, 100)
    
    p_path = doc.add_paragraph()
    p_path.paragraph_format.space_before = Pt(0)
    p_path.paragraph_format.space_after = Pt(2)
    p_path.paragraph_format.left_indent = Inches(0.2)
    r_path = p_path.add_run(f"Ruta: {file_path}")
    r_path.font.name = 'Consolas'
    r_path.font.size = Pt(8.5)
    r_path.font.color.rgb = RGBColor(120, 120, 120)
    
    add_paragraph_styled(doc, f"• **Responsabilidad:** {description}", space_after=2, space_before=0, font_size=9.5)
    
    if connection_details:
        add_paragraph_styled(doc, f"• **Conexión Arquitectónica:** {connection_details}", space_after=4, space_before=0, font_size=9.5)
