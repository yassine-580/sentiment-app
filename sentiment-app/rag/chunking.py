"""Découpage Markdown par section, puis en fenêtres de mots."""
import hashlib
import json
import re
from dataclasses import dataclass

MOTS_MAX = 150
CHEVAUCHEMENT = 20
TITRE = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
COMMENTAIRE = re.compile(r"<!--.*?(?:-->|$)", re.DOTALL)
MOT = re.compile(r"\S+")


@dataclass(frozen=True)
class Chunk:
    id: str
    source: str
    section: str
    tp: str
    texte: str


def sections(markdown: str):
    titre = "Introduction"
    lignes: list[str] = []
    marque: str | None = None
    for ligne in markdown.splitlines(keepends=True):
        fence = FENCE.match(ligne.rstrip("\r\n"))
        if fence:
            caracteres, reste = fence.groups()
            if marque is None:
                marque = caracteres
            elif (marque[0] == caracteres[0] and len(caracteres) >= len(marque)
                  and not reste.strip()):
                marque = None
            lignes.append(ligne)
            continue
        entete = TITRE.match(ligne.rstrip("\r\n")) if marque is None else None
        if entete:
            yield titre, "".join(lignes)
            titre = entete[1].strip()
            lignes = []
        else:
            lignes.append(ligne)
    yield titre, "".join(lignes)


def decouper(
    markdown: str,
    source: str,
    *,
    nettoyer: bool = True,
    mots_max: int = MOTS_MAX,
    chevauchement: int = CHEVAUCHEMENT,
) -> list[Chunk]:
    if not 0 <= chevauchement < mots_max:
        raise ValueError("Le chevauchement doit être positif ou nul et inférieur à mots_max.")
    nom = source.rsplit("/", 1)[-1]
    tp_match = re.match(r"(?i)^TP[0-9]+(?![0-9])", nom)
    tp = tp_match.group().upper() if tp_match else "AUTRE"
    if nettoyer:
        markdown = COMMENTAIRE.sub(" ", markdown)

    chunks: list[Chunk] = []
    for section, contenu in sections(markdown):
        mots = list(MOT.finditer(contenu))
        for debut in range(0, len(mots), mots_max - chevauchement):
            fin = min(debut + mots_max, len(mots))
            texte = contenu[mots[debut].start():mots[fin - 1].end()]
            cle = json.dumps([source, section, len(chunks), texte], ensure_ascii=False)
            identifiant = hashlib.sha256(cle.encode("utf-8")).hexdigest()
            chunks.append(Chunk(identifiant, source, section, tp, texte))
            if fin == len(mots):
                break
    return chunks
