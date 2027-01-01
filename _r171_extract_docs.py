import os, zipfile, xml.etree.ElementTree as ET

NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

def para_text(p):
    parts = []
    for node in p.iter():
        tag = node.tag.split('}')[-1]
        if tag == 't' and node.text:
            parts.append(node.text)
        elif tag == 'tab':
            parts.append('\t')
        elif tag == 'br':
            parts.append('\n')
    return ''.join(parts)

def extract(path, out):
    with zipfile.ZipFile(path) as z:
        xml = z.read('word/document.xml')
    root = ET.fromstring(xml)
    body = root.find('w:body', NS)
    lines = []
    for child in body:
        tag = child.tag.split('}')[-1]
        if tag == 'p':
            t = para_text(child)
            lines.append(t)
        elif tag == 'tbl':
            lines.append('[TABLE]')
            for tr in child.findall('w:tr', NS):
                cells = []
                for tc in tr.findall('w:tc', NS):
                    cells.append(' / '.join(para_text(p) for p in tc.findall('w:p', NS)))
                lines.append(' | '.join(cells))
            lines.append('[/TABLE]')
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines))
    print(path, '->', out, len(lines), 'lines')

extract(r'C:/Users/edwar/Downloads/社会主义日本军事架构.docx',
        r'C:/Users/edwar/Documents/GitHub/Across-Limbo/dev_file/_r171_military_arch.txt')
extract(r'C:/Users/edwar/Downloads/事件文本(1) (3).docx',
        r'C:/Users/edwar/Documents/GitHub/Across-Limbo/dev_file/_r171_event_texts.txt')
