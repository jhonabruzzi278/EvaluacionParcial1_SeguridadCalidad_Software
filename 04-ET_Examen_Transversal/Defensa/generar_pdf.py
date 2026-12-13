#!/usr/bin/env python3
"""Convierte documento_presentacion.md (entrega) en ET_Defensa_Plan_de_Pruebas.pdf (Arial 11, interlineado 1,5, títulos Arial 14)."""
import html
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = os.environ.get('CHROME_EXE', r'C:\Program Files\Google\Chrome\Application\chrome.exe')
CSS = """@page{size:A4;margin:2.54cm;@bottom-center{content:counter(page);font:10pt Arial}}
body{margin:0;font:11pt/1.5 Arial,sans-serif;text-align:justify}h1,h2,h3{font:bold 14pt Arial;text-align:left;margin:16pt 0 6pt}
h1{font-size:14pt}table{border-collapse:collapse;width:100%;font-size:10pt;line-height:1.25;margin:6pt 0 12pt;text-align:left}
th,td{border:.6pt solid #555;padding:3pt 4pt;vertical-align:top;overflow-wrap:break-word}th{background:#dbeee9}tr{page-break-inside:avoid}
code{font:9pt Consolas,monospace}li{margin-bottom:3pt}p{margin:0 0 7pt}img{display:block;max-width:100%;margin:6pt auto}
.portada{text-align:center;page-break-after:always;padding-top:60pt}.portada p,.portada h1{text-align:center}.portada table{margin-top:30pt;font-size:11pt}"""


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)', r'<i>\1</i>', s)
    return re.sub(r'`(.+?)`', r'<code>\1</code>', s)


def convert(md):
    out, lines, i = [], md.split('\n'), 0
    while i < len(lines):
        l = lines[i]
        if l in (':::portada', ':::'):
            out.append('<div class="portada">' if l == ':::portada' else '</div>')
            i += 1
            continue
        img = re.fullmatch(r'!\[(.*?)\]\((.+?)\)', l)
        if img:
            out.append(f'<img src="{img.group(2)}" alt="{html.escape(img.group(1))}">')
            i += 1
            continue
        if l.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')])
                i += 1
            rows = [r for r in rows if not all(re.fullmatch(r':?-+:?', c) for c in r)]
            h = ''.join(f'<th>{inline(c)}</th>' for c in rows[0])
            b = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in rows[1:])
            out.append(f'<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>')
            continue
        m = re.match(r'(#{1,3}) (.+)', l)
        if m:
            out.append(f'<h{len(m.group(1))}>{inline(m.group(2))}</h{len(m.group(1))}>')
        elif re.match(r'\s*- ', l) or re.match(r'\d+\. ', l):
            tag = 'ul' if l.lstrip().startswith('- ') else 'ol'
            inicio = re.match(r'(\d+)\. ', l)
            attr = f' start="{inicio.group(1)}"' if inicio else ''
            items = []
            while i < len(lines) and (re.match(r'\s*- ', lines[i]) or re.match(r'\d+\. ', lines[i])):
                t = re.sub(r'^\s*(- |\d+\. )', '', lines[i])
                items.append('<li>' + inline(re.sub(r'^\[( |x)\] ', lambda mm: '☐ ' if mm.group(1) == ' ' else '☑ ', t)) + '</li>')
                i += 1
            out.append(f'<{tag}{attr}>' + ''.join(items) + f'</{tag}>')
            continue
        elif l.strip():
            out.append(f'<p>{inline(l)}</p>')
        i += 1
    return '\n'.join(out)


# Uso opcional: python generar_pdf.py entrada.md salida.pdf
entrada = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / 'documento_presentacion.md'
md = entrada.read_text(encoding='utf-8')
src = HERE / '_defensa.html'
src.write_text(f'<!DOCTYPE html><html lang="es"><meta charset="utf-8"><style>{CSS}</style><body>{convert(md)}</body></html>', encoding='utf-8')
out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE / 'ET_Defensa_Plan_de_Pruebas.pdf'
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={out}', src.as_uri()], capture_output=True)
print('Generado:', out, out.stat().st_size // 1024, 'KB')
