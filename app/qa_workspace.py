"""Private, automatically cleaned work roots for editor tests only."""
from pathlib import Path
from tempfile import TemporaryDirectory
import editor
import server


def disposable(source):
    server.WORK_ROOT.mkdir(exist_ok=True)
    label=editor.create_work_dir(server.WORK_ROOT,source).name
    return TemporaryDirectory(dir=server.WORK_ROOT,prefix=label+"-qa-")


def test_copy(case,source):
    folder=disposable(source)
    case.addCleanup(folder.cleanup)
    return Path(folder.name)/"copy"


if __name__=="__main__":
    import runpy
    import sys
    script=Path(sys.argv[1]).resolve()
    if script.parent!=Path(__file__).resolve().parent or not script.match("check_*.py"):
        raise SystemExit("Pass one demo/check_*.py browser test.")
    with disposable(script) as root:
        server.WORK_ROOT=Path(root)
        server.BACKUP_ROOT=server.WORK_ROOT/"Backups"
        sys.argv=sys.argv[1:]
        runpy.run_path(str(script),run_name="__main__")
