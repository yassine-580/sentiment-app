import importlib.util
import sys
from pathlib import Path
r=Path(__file__).resolve().parents[1]
print('Python',sys.version.split()[0]);issues=[]
if sys.version_info[:2]!=(3,11):print('AVERTISSEMENT : Python 3.11 recommandé par le guide')
for d in ['src','api','ui','tests','models','data','docs']:
    if not (r/d).exists():issues.append(f'Dossier absent : {d}')
for module in ['sklearn','pandas','joblib','fastapi','httpx','pydantic']:
    if importlib.util.find_spec(module) is None:issues.append(f'Paquet absent : {module}')
for msg in issues:print('ERREUR',msg)
print(f'{len(issues)} erreur(s)')
raise SystemExit(bool(issues))
