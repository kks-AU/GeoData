"""Find the user's Hinge source folder without requiring the repository to live beside it."""
from pathlib import Path
import os

def resolve_site(explicit=None,required=True):
 candidates=[explicit,os.environ.get('GEODATA_HINGE_ROOT')]
 candidates.append(Path.home()/'Library/CloudStorage/OneDrive-AarhusUniversitet 2/AU.ENG. Geotechnical Research Group/Forskningsprojekter/2021 DK test sites/Test site Hinge - high plasticity clay')
 for p in candidates:
  if p and Path(p).is_dir():return Path(p).resolve()
 if required:raise FileNotFoundError('Hinge source folder not found. Pass --site /path/to/Hinge or set GEODATA_HINGE_ROOT. Download required OneDrive files first.')
 return None
