$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
python -m PyInstaller --clean --noconfirm --onefile --windowed --name Hotfix --paths ../save-library/engine --icon hotfix/Hotfix.ico --add-data 'hotfix/Hotfix.ico:.' --add-data 'card_hotfix_data/cards.json:card_hotfix_data' --add-data '../save-library/engine/NOTICE:.' --add-data '../save-library/engine/LICENSE:.' --distpath work/cards-dist --workpath work/cards-build --specpath . card_hotfix.py
exit $LASTEXITCODE
