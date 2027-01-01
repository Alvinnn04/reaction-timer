"""Penulis .docx minimal (tanpa pustaka luar) sesuai format laporan tugas besar:
Times New Roman 12, spasi 1,5, margin 4-3-3-3 cm, kode Courier New 10."""
import re
import zipfile
from xml.sax.saxutils import escape
from PIL import Image

CM = 567          # twip per cm
EMU = 360000      # emu per cm
NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" '
      'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"')


def run(text, props=""):
    return f'<w:r><w:rPr>{props}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def field(code, shown="1", props=""):
    p = f"<w:rPr>{props}</w:rPr>"
    return (f'<w:r>{p}<w:fldChar w:fldCharType="begin"/></w:r><w:r>{p}<w:instrText xml:space="preserve"> {code} </w:instrText></w:r>'
            f'<w:r>{p}<w:fldChar w:fldCharType="separate"/></w:r><w:r>{p}<w:t>{shown}</w:t></w:r><w:r>{p}<w:fldChar w:fldCharType="end"/></w:r>')


class Doc:
    def __init__(self):
        self.body, self.media, self.labels = [], [], {}
        self.chapter, self.count, self.nums = 0, {}, []

    # ---------- teks ----------
    def inline(self, text, base=""):
        """**tebal**, *miring*, `kode`, [[isian]], {label} = rujukan gambar/tabel."""
        out = []
        for part in re.split(r"(\*\*.+?\*\*|\*[^*\s][^*]*?\*|`[^`]+`|\[\[.+?\]\]|\^\{[^}]+\}|\{[a-z]+:[a-z0-9-]+\})", text):
            if not part:
                continue
            if part.startswith("**"):
                out.append(run(part[2:-2], base + "<w:b/>"))
            elif part.startswith("[["):
                out.append(run("[" + part[2:-2] + "]", base + '<w:highlight w:val="yellow"/>'))
            elif part.startswith("`"):
                out.append(run(part[1:-1], '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:noProof/><w:sz w:val="20"/>'))
            elif part.startswith("^{"):
                out.append(run(part[2:-1], base + '<w:vertAlign w:val="superscript"/>'))
            elif part.startswith("{"):
                out.append(f"@@{part[1:-1]}@@")
            elif part.startswith("*") and len(part) > 2:
                out.append(run(part[1:-1], base + "<w:i/>"))
            else:
                out.append(run(part, base))
        return "".join(out)

    def para(self, xml, style=None, extra=""):
        s = f'<w:pStyle w:val="{style}"/>' if style else ""
        self.body.append(f"<w:p><w:pPr>{s}{extra}</w:pPr>{xml}</w:p>")

    def p(self, *texts):
        for t in texts:
            self.para(self.inline(t), "BodyText")

    def center(self, text, size=24, bold=False, before=0, after=0):
        b = f'<w:sz w:val="{size}"/>'
        self.para(self.inline(text, ("<w:b/>" if bold else "") + b), None,
                  f'<w:spacing w:before="{before}" w:after="{after}" w:line="360" w:lineRule="auto"/><w:jc w:val="center"/>')

    def h1(self, text):
        self.chapter += 1
        self.count = {}
        self.para(run(text.upper()), "Heading1")

    def h0(self, text):
        self.para(run(text.upper()), "JudulDepan")

    def h2(self, text):
        self.para(run(text), "Heading2")

    def h3(self, text):
        self.para(run(text), "Heading3")

    def bullets(self, items):
        for t in items:
            self.para(self.inline(t), "Butir", '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="2"/></w:numPr>')

    def numbered(self, items):
        nid = 10 + len(self.nums)
        self.nums.append(nid)
        for t in items:
            self.para(self.inline(t), "Butir", f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{nid}"/></w:numPr>')

    def eq(self, left, num, den, tail=""):
        def r(t):
            return f'<m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t xml:space="preserve">{escape(t)}</m:t></m:r>'
        self.para(f'<m:oMathPara><m:oMath>{r(left + " = ")}<m:f><m:num>{r(num)}</m:num><m:den>{r(den)}</m:den></m:f>{r(tail)}</m:oMath></m:oMathPara>', "BodyText")

    def code(self, text):
        lines = text.rstrip("\n").split("\n")
        x = "<w:r><w:br/></w:r>".join(run(l) if l else "" for l in lines)
        self.para(x, "Kode")

    def listing(self, text):
        """Kode panjang: satu paragraf per baris supaya halaman terpotong rapi."""
        for l in text.rstrip("\n").split("\n"):
            self.para(run(l.expandtabs(4)) if l else "", "KodePanjang")

    # ---------- gambar dan tabel ----------
    def caption(self, kind, label, text, keep=False):
        self.count[kind] = self.count.get(kind, 0) + 1
        prefix = str(self.chapter) if self.chapter else "0"
        n = self.count[kind]
        self.labels[label] = f"{kind} {prefix}.{n}"
        x = run(f"{kind} {prefix}.") + field(f"SEQ {kind} \\* ARABIC \\s 1", str(n)) + run(" ") + self.inline(text)
        self.para(x, "Caption", "<w:keepNext/>" if keep else "")

    def fig(self, label, path, text, width=14.0):
        self.image(path, text, width)
        self.caption("Gambar", label, text)

    def image(self, path, text, width):
        im = Image.open(path)
        h = width * im.height / im.width
        i = len(self.media) + 1
        self.media.append((f"image{i}.png", path))
        cx, cy = int(width * EMU), int(h * EMU)
        alt = escape(re.sub(r"[*`]", "", text), {'"': "&quot;"})
        self.para(f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
                  f'<wp:docPr id="{i}" name="Gambar{i}" descr="{alt}"/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
                  f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{i}" name="image{i}.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rImg{i}"/>'
                  f'<a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
                  f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>', "GambarTengah")

    def raw_table(self, header, rows, widths, center=()):
        w = [int(x * CM) for x in widths]
        cell = lambda t, i, hd: (
            f'<w:tc><w:tcPr><w:tcW w:w="{w[i]}" w:type="dxa"/>' + ('<w:shd w:val="clear" w:color="auto" w:fill="D9E2F3"/>' if hd else "") +
            f'<w:vAlign w:val="center"/></w:tcPr><w:p><w:pPr><w:pStyle w:val="IsiTabel"/>' + ("<w:keepNext/>" if hd else "") +
            ('<w:jc w:val="center"/>' if hd or i in center else "") + f'</w:pPr>{self.inline(str(t), "<w:b/>" if hd else "")}</w:p></w:tc>')
        x = (f'<w:tbl><w:tblPr><w:tblW w:w="{sum(w)}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>' +
             "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="7F7F7F"/>' for s in ("top", "left", "bottom", "right", "insideH", "insideV")) +
             '</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>' +
             "".join(f'<w:gridCol w:w="{v}"/>' for v in w) + "</w:tblGrid>")
        x += '<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>' + "".join(cell(t, i, True) for i, t in enumerate(header)) + "</w:tr>"
        for r in rows:
            assert len(r) == len(w), r
            x += '<w:tr><w:trPr><w:cantSplit/></w:trPr>' + "".join(cell(t, i, False) for i, t in enumerate(r)) + "</w:tr>"
        self.body.append(x + "</w:tbl>")
        self.para("", "JarakTabel")

    def tab(self, label, text, header, rows, widths, center=()):
        self.caption("Tabel", label, text, keep=True)
        self.raw_table(header, rows, widths, center)

    # ---------- struktur ----------
    def toc(self, code):
        self.para(field(code, "Perbarui daftar ini: klik kanan, Update Field."), "TableofFigures")

    def page_break(self):
        self.para('<w:r><w:br w:type="page"/></w:r>')

    def section(self, footer=True, fmt=None, start=None, landscape=False, last=False):
        """Menutup section yang sedang berjalan."""
        W, H = (16838, 11906) if landscape else (11906, 16838)
        pg = f'<w:pgSz w:w="{W}" w:h="{H}"' + (' w:orient="landscape"' if landscape else "") + "/>"
        num = "<w:pgNumType" + (f' w:fmt="{fmt}"' if fmt else "") + (f' w:start="{start}"' if start else "") + "/>"
        x = ("<w:sectPr>" + f'<w:footerReference w:type="default" r:id="{"rFoot" if footer else "rFoot0"}"/>' + '<w:type w:val="nextPage"/>' + pg +
             f'<w:pgMar w:top="{3*CM}" w:right="{3*CM}" w:bottom="{3*CM}" w:left="{4*CM}" w:header="709" w:footer="850" w:gutter="0"/>' + num + "</w:sectPr>")
        self.body.append(x if last else f'<w:p><w:pPr><w:pStyle w:val="JarakTabel"/>{x}</w:pPr></w:p>')

    def save(self, path, title, author):
        body = "".join(self.body)
        missing = set(re.findall(r"@@(.+?)@@", body)) - set(self.labels)
        assert not missing, missing
        used = set(re.findall(r"@@(.+?)@@", body))
        assert set(self.labels) <= used, f"tidak dirujuk di teks: {set(self.labels) - used}"
        body = re.sub(r"@@(.+?)@@", lambda m: run(self.labels[m[1]].replace(" ", "\u00a0")), body)
        X = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
        ct = "application/vnd.openxmlformats-officedocument.wordprocessingml"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("[Content_Types].xml", X + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
                       f'<Override PartName="/word/document.xml" ContentType="{ct}.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="{ct}.styles+xml"/><Override PartName="/word/numbering.xml" ContentType="{ct}.numbering+xml"/><Override PartName="/word/settings.xml" ContentType="{ct}.settings+xml"/>'
                       f'<Override PartName="/word/footer1.xml" ContentType="{ct}.footer+xml"/><Override PartName="/word/footer0.xml" ContentType="{ct}.footer+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>')
            z.writestr("_rels/.rels", X + f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" Type="{rel}/officeDocument" Target="word/document.xml"/><Relationship Id="r2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>')
            z.writestr("docProps/core.xml", X + f'<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{escape(title)}</dc:title><dc:creator>{escape(author)}</dc:creator><dc:language>id-ID</dc:language></cp:coreProperties>')
            z.writestr("word/_rels/document.xml.rels", X + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
                       "".join(f'<Relationship Id="{i}" Type="{rel}/{t}" Target="{f}"/>' for i, t, f in [("rSty", "styles", "styles.xml"), ("rNum", "numbering", "numbering.xml"), ("rSet", "settings", "settings.xml"), ("rFoot", "footer", "footer1.xml"), ("rFoot0", "footer", "footer0.xml")]) +
                       "".join(f'<Relationship Id="rImg{i+1}" Type="{rel}/image" Target="media/{n}"/>' for i, (n, _) in enumerate(self.media)) + "</Relationships>")
            z.writestr("word/document.xml", X + f"<w:document {NS}><w:body>{body}</w:body></w:document>")
            z.writestr("word/footer1.xml", X + f'<w:ftr {NS}><w:p><w:pPr><w:jc w:val="center"/></w:pPr>{field("PAGE")}</w:p></w:ftr>')
            z.writestr("word/footer0.xml", X + f"<w:ftr {NS}><w:p/></w:ftr>")
            z.writestr("word/settings.xml", X + f'<w:settings {NS}><w:defaultTabStop w:val="720"/><w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>')
            z.writestr("word/numbering.xml", X + self._numbering())
            z.writestr("word/styles.xml", X + self._styles())
            for n, f in self.media:
                z.write(f, f"word/media/{n}")

    def _numbering(self):
        lvl = lambda i, fmt, txt, ind, hang, extra="": (f'<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="{fmt}"/>{extra}<w:lvlText w:val="{txt}"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="{ind}" w:hanging="{hang}"/></w:pPr></w:lvl>')
        x = f"<w:numbering {NS}>"
        x += ('<w:abstractNum w:abstractNumId="1"><w:multiLevelType w:val="multilevel"/>' +
              lvl(0, "upperRoman", "BAB %1", 0, 0, '<w:pStyle w:val="Heading1"/><w:suff w:val="space"/>') +
              lvl(1, "decimal", "%1.%2", 567, 567, '<w:pStyle w:val="Heading2"/><w:isLgl/>') +
              lvl(2, "decimal", "%1.%2.%3", 709, 709, '<w:pStyle w:val="Heading3"/><w:isLgl/>') + "</w:abstractNum>")
        x += '<w:abstractNum w:abstractNumId="2"><w:multiLevelType w:val="hybridMultilevel"/>' + lvl(0, "bullet", "\u2022", 567, 283) + "</w:abstractNum>"
        x += '<w:abstractNum w:abstractNumId="3"><w:multiLevelType w:val="hybridMultilevel"/>' + lvl(0, "decimal", "%1.", 567, 397) + "</w:abstractNum>"
        x += '<w:num w:numId="1"><w:abstractNumId w:val="1"/></w:num><w:num w:numId="2"><w:abstractNumId w:val="2"/></w:num>'
        for n in self.nums:
            x += f'<w:num w:numId="{n}"><w:abstractNumId w:val="3"/><w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride></w:num>'
        return x + "</w:numbering>"

    def _styles(self):
        def st(sid, name, ppr="", rpr="", based="Normal", nxt=None, default=False, ui=None):
            return (f'<w:style w:type="paragraph" {"w:default=" + chr(34) + "1" + chr(34) if default else ""} w:styleId="{sid}"><w:name w:val="{name}"/>' +
                    (f'<w:basedOn w:val="{based}"/>' if not default else "") + (f'<w:next w:val="{nxt}"/>' if nxt else "") +
                    f"<w:qFormat/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>")
        sp = lambda b, a, l=360: f'<w:spacing w:before="{b}" w:after="{a}" w:line="{l}" w:lineRule="auto"/>'
        cour = '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:noProof/>'
        box = "<w:pBdr>" + "".join(f'<w:{s} w:val="single" w:sz="4" w:space="4" w:color="BFBFBF"/>' for s in ("top", "left", "bottom", "right")) + "</w:pBdr>"
        x = (f'<w:styles {NS}><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="24"/><w:szCs w:val="24"/><w:lang w:val="id-ID"/></w:rPr></w:rPrDefault><w:pPrDefault/></w:docDefaults>')
        x += st("Normal", "Normal", default=True)
        x += st("BodyText", "Body Text", "<w:widowControl/>" + sp(0, 80) + '<w:ind w:firstLine="567"/><w:jc w:val="both"/>')
        x += st("Heading1", "heading 1", '<w:keepNext/><w:pageBreakBefore/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>' + sp(0, 360) + '<w:jc w:val="center"/><w:outlineLvl w:val="0"/>', '<w:b/><w:sz w:val="28"/>', nxt="BodyText")
        x += st("Heading2", "heading 2", '<w:keepNext/><w:numPr><w:ilvl w:val="1"/><w:numId w:val="1"/></w:numPr>' + sp(240, 80) + '<w:outlineLvl w:val="1"/>', "<w:b/>", nxt="BodyText")
        x += st("Heading3", "heading 3", '<w:keepNext/><w:numPr><w:ilvl w:val="2"/><w:numId w:val="1"/></w:numPr>' + sp(160, 60) + '<w:outlineLvl w:val="2"/>', "<w:b/>", nxt="BodyText")
        x += st("JudulDepan", "Judul Depan", "<w:keepNext/><w:pageBreakBefore/>" + sp(0, 300) + '<w:jc w:val="center"/><w:outlineLvl w:val="0"/>', '<w:b/><w:sz w:val="28"/>', nxt="BodyText")
        x += st("SubLampiran", "Sub Lampiran", "<w:keepNext/>" + sp(200, 100) + '<w:outlineLvl w:val="1"/>', "<w:b/>")
        x += st("Butir", "Butir", sp(0, 40) + '<w:jc w:val="both"/>')
        x += st("Caption", "caption", "<w:keepLines/>" + sp(80, 160, 264) + '<w:jc w:val="center"/>', '<w:sz w:val="22"/>')
        x += st("GambarTengah", "Gambar Tengah", "<w:keepNext/>" + sp(160, 0, 240) + '<w:jc w:val="center"/>')
        x += st("IsiTabel", "Isi Tabel", sp(30, 30, 240), '<w:sz w:val="20"/>')
        x += st("JarakTabel", "Jarak Tabel", sp(0, 60, 240), '<w:sz w:val="12"/>')
        x += st("Kode", "Kode", "<w:keepLines/>" + box + '<w:shd w:val="clear" w:color="auto" w:fill="F7F7F7"/>' + sp(120, 200, 240) + '<w:ind w:left="113" w:right="113"/>', cour + '<w:sz w:val="20"/>')
        x += st("KodePanjang", "Kode Panjang", sp(0, 0, 240), cour + '<w:sz w:val="20"/>')
        x += st("Pustaka", "Pustaka", sp(0, 120, 276) + '<w:ind w:left="567" w:hanging="567"/>')
        tab = lambda n: f'<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{int(14*CM)}"/></w:tabs>'
        x += st("TOC1", "toc 1", tab(1) + sp(60, 0, 276) + '<w:ind w:right="567"/>', "<w:b/>")
        x += st("TOC2", "toc 2", '<w:tabs><w:tab w:val="left" w:pos="850"/><w:tab w:val="right" w:leader="dot" w:pos="7938"/></w:tabs>' + sp(0, 0, 276) + '<w:ind w:left="283" w:right="567"/>')
        x += st("TOC3", "toc 3", '<w:tabs><w:tab w:val="left" w:pos="1417"/><w:tab w:val="right" w:leader="dot" w:pos="7938"/></w:tabs>' + sp(0, 0, 276) + '<w:ind w:left="680" w:right="567"/>')
        x += st("TableofFigures", "table of figures", tab(1) + sp(0, 40, 276) + '<w:ind w:left="1134" w:right="567" w:hanging="1134"/>')
        return x + "</w:styles>"
