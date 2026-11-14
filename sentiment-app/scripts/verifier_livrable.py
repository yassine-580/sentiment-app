"""Vérifie les distributions et l'installation isolée du paquet TP4."""

import json
import os
import subprocess
import tarfile
import tempfile
import venv
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.0.0"
DIST = ROOT / "dist"
WHEEL = DIST / f"sentiment_app-{VERSION}-py3-none-any.whl"
SDIST = DIST / f"sentiment_app-{VERSION}.tar.gz"
AVIS = "heureux"
rapport: list[str] = []
echecs = 0


def noter(condition: bool, description: str, detail: str = "") -> bool:
    global echecs
    ligne = f"[{'OK' if condition else 'ÉCHEC'}] {description}"
    if detail:
        ligne += f" : {detail}"
    rapport.append(ligne)
    if not condition:
        echecs += 1
    print(ligne)
    return condition


def lancer(
    commande: list[str],
    cwd: Path,
    env: dict[str, str] | None = None,
    timeout: int = 600,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        commande,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        timeout=timeout,
    )


def terminer() -> int:
    if echecs:
        bilan = f"Bilan : NON CONFORME ({echecs} échec(s))"
    else:
        bilan = "Bilan : CONFORME POUR LE PAQUET LOCAL"
    rapport.append(bilan)
    rapport.append("Commit, tag Git et publication GitHub non réalisés.")
    chemin = ROOT / "docs" / "livrable-tp4.txt"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("\n".join(rapport) + "\n", encoding="utf-8")
    print(bilan)
    print(f"Rapport : {chemin.relative_to(ROOT)}")
    return 1 if echecs else 0


def verifier_git() -> None:
    resultat = lancer(["git", "rev-parse", "--is-inside-work-tree"], ROOT)
    if resultat.returncode != 0:
        message = "[INFO] vérification du tag omise : aucun dépôt Git"
    else:
        tags = lancer(["git", "tag", "--points-at", "HEAD"], ROOT)
        if tags.returncode == 0 and f"v{VERSION}" in tags.stdout.splitlines():
            noter(True, f"tag Git sur le commit courant : v{VERSION}")
            return
        message = "[INFO] tag v1.0.0 non vérifié (commit/tag exclus de cette exécution)"
    rapport.append(message)
    print(message)


def main() -> int:
    contenu = sorted(path.name for path in DIST.iterdir()) if DIST.is_dir() else []
    noter(WHEEL.is_file(), "roue présente", WHEEL.name)
    noter(SDIST.is_file(), "distribution source présente", SDIST.name)
    noter(
        set(contenu) == {WHEEL.name, SDIST.name},
        "aucun autre fichier dans dist/",
        ", ".join(contenu) or "dist/ absent",
    )
    if not WHEEL.is_file() or not SDIST.is_file():
        noter(False, "archives inspectées", "lancer python -m build")
        verifier_git()
        return terminer()

    try:
        with zipfile.ZipFile(WHEEL) as archive:
            noms = archive.namelist()
            modele_embarque = any(
                nom.endswith("sentiment_app/modele/sentiment.joblib") for nom in noms
            )
            noter(modele_embarque, "modèle embarqué dans la roue")
            entree = next(
                (nom for nom in noms if nom.endswith(".dist-info/entry_points.txt")),
                None,
            )
            entrees = archive.read(entree).decode("utf-8") if entree else ""
            noter("sentiment = sentiment_app.cli:main" in entrees, "commande « sentiment » déclarée")
            contient_tests = any(
                "/tests/" in f"/{nom}" or nom.startswith("tests/") for nom in noms
            )
            noter(not contient_tests, "pas de tests dans la roue")
    except (OSError, zipfile.BadZipFile) as exc:
        noter(False, "roue inspectée", str(exc))

    try:
        with tarfile.open(SDIST, "r:gz") as archive:
            noms_source = archive.getnames()
            noter(
                any(nom.endswith("/src/sentiment_app/predict.py") for nom in noms_source),
                "paquet inclus dans la distribution source",
            )
    except (OSError, tarfile.TarError) as exc:
        noter(False, "distribution source inspectée", str(exc))

    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    noter(f"## [{VERSION}]" in changelog, f"CHANGELOG.md décrit la version [{VERSION}]")
    verifier_git()

    with tempfile.TemporaryDirectory(prefix="sentiment-livrable-") as temporaire:
        dossier = Path(temporaire)
        venv.create(dossier / "env", with_pip=True)
        binaires = dossier / "env" / ("Scripts" if os.name == "nt" else "bin")
        python = binaires / ("python.exe" if os.name == "nt" else "python")
        environnement = {**os.environ, "PIP_DISABLE_PIP_VERSION_CHECK": "1"}
        installation = lancer(
            [str(python), "-m", "pip", "install", "-q", str(WHEEL), "pytest"],
            dossier,
            env=environnement,
        )
        if not noter(
            installation.returncode == 0,
            "installation de la roue dans un environnement neuf",
            installation.stderr.strip().splitlines()[-1] if installation.returncode else "",
        ):
            return terminer()

        environnement["VERIFICATION_LIVRABLE"] = "1"
        tests = lancer(
            [
                str(python),
                "-m",
                "pytest",
                "-q",
                "-p",
                "no:cacheprovider",
                str(ROOT / "tests" / "test_paquet.py"),
            ],
            dossier,
            env=environnement,
        )
        bilan_tests = (tests.stdout.strip().splitlines() or ["(aucune sortie)"])[-1]
        noter(
            tests.returncode == 0 and "skipped" not in bilan_tests,
            "tests lancés sur le paquet installé",
            bilan_tests,
        )

        commande = binaires / ("sentiment.exe" if os.name == "nt" else "sentiment")
        resultat = lancer([str(commande), "--json", AVIS], dossier, env=environnement)
        try:
            donnees = json.loads(resultat.stdout)
            valide = (
                resultat.returncode == 0
                and donnees.get("label") == "positive"
                and 0 <= donnees.get("score", -1) <= 1
            )
        except (json.JSONDecodeError, AttributeError):
            donnees = resultat.stdout.strip() or resultat.stderr.strip()
            valide = False
        noter(valide, "commande installée", str(donnees))

    return terminer()


if __name__ == "__main__":
    raise SystemExit(main())
