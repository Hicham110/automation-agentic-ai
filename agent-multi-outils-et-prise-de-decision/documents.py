"""Extraction de texte en mémoire. Aucun nom de fichier n'est utilisé comme chemin."""
from io import BytesIO
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).with_name("pdf_lib.zip")))


def paragraphes(archive, nom):
    racine = ET.fromstring(archive.read(nom))
    for p in racine.iter():
        if p.tag.endswith("}p"):
            texte = "".join(t.text or "" for t in p.iter() if t.tag.endswith("}t"))
            if texte.strip():
                yield texte


def pages(donnees, extension):
    if extension == "pdf":
        from pypdf import PdfReader
        pdf = PdfReader(BytesIO(donnees))
        if pdf.is_encrypted and not pdf.decrypt(""):
            raise ValueError("PDF protégé par mot de passe.")
        for i, page in enumerate(pdf.pages, 1):
            yield f"Page {i}", page.extract_text() or ""
    elif extension in ("docx", "pptx"):
        with ZipFile(BytesIO(donnees)) as z:
            if sum(f.file_size for f in z.infolist()) > 100_000_000:
                raise ValueError("Document décompressé trop volumineux.")
            if extension == "docx":
                for i, texte in enumerate(paragraphes(z, "word/document.xml"), 1):
                    yield f"Paragraphe {i}", texte
            else:
                noms = [n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml",n)]
                for n in sorted(noms,key=lambda s:int(re.search(r"\d+",s)[0])):
                    numero = re.search(r"\d+",n)[0]
                    yield f"Diapositive {numero}", "\n".join(paragraphes(z,n))
    elif extension in ("txt","md","csv"):
        try:
            texte = donnees.decode("utf-8-sig")
        except UnicodeDecodeError:
            texte = donnees.decode("cp1252")
        if "\x00" in texte:
            raise ValueError("Enregistrez le texte en UTF-8.")
        for i, ligne in enumerate(texte.splitlines(),1):
            yield f"Ligne {i}", ligne
    else:
        raise ValueError("Format non pris en charge.")


def extraire(donnees, extension):
    blocs, taille = [], 0
    for source, texte in pages(donnees,extension):
        texte = " ".join(texte.split())
        taille += len(texte)
        if taille > 2_000_000 or len(blocs) > 15000:
            raise ValueError("Texte trop long. Importez le document en plusieurs parties.")
        while texte:
            fin = len(texte)
            if fin > 620:
                fin = max(texte.rfind(". ",270,620)+1,texte.rfind(" ",270,510))
                if fin < 270:
                    fin = 510
            blocs.append({"source":source,"texte":texte[:fin]})
            texte = texte[fin:].strip()
    if not blocs:
        raise ValueError("Aucun texte lisible. Pour un scan, appliquez une reconnaissance de texte (OCR).")
    return blocs
