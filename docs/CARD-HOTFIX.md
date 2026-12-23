# Card pickup hotfix 1.0.0

Choose a decrypted GTA VI story save, then select **Apply and save a copy**. Use a fresh filename and keep the original as your backup. Test the copy in a spare slot. To undo, return to the original.

This tool marks physical pickups without adding cards to either inventory. Using it before finishing your collection can hide cards you still want to collect. It works offline and needs no console credentials.

The patch checks 467 world records and their linked positions. It retains matching entries, adds missing ones and corrects incompatible target records. For the other 13 editions it raises zero found counts to one and preserves higher counts. Twelve of these fallbacks still need in-game confirmation. See the [evidence table](../save-library/sections/cards/fixed-card-audit.tsv).

The app reopens the result, checks the linked data and requires a second application to produce identical bytes. It refuses to overwrite an existing file. Unsupported or malformed saves may fail validation.

## Build from this checkout

Use Windows x64, Python 3.12 with Tk and PyInstaller 6.16.0. Run ./app/build_card_hotfix.ps1 in PowerShell. The executable is written to app/work/cards-dist/Hotfix.exe. For a scripted copy use Hotfix.exe --copy INPUT OUTPUT. Exit code zero means the copy was written.

Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)

This is an unofficial modified version of Save Garage. NotHGM does not make, check or support this tool. See [license](../save-library/engine/LICENSE) and [notices](../save-library/engine/NOTICE).

![Card pickup hotfix](Card-Hotfix-1.0.0.png)
