from __future__ import annotations

import base64
import json
import mimetypes
import struct
import re
import urllib.parse
from datetime import datetime
from uuid import uuid4
import os, sys
import socket
import io
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer as BaseHTTPServer
from pathlib import Path
from typing import Any

from editor import EditorError, SaveEditor, create_work_dir
import money

import studio
import card_world_transfer
import threading
from functools import wraps

_session_lock = threading.RLock()
_export_lock = threading.Lock()

class ThreadingHTTPServer(BaseHTTPServer):
    """Keep two Windows editor instances from answering on the same address."""
    def server_bind(self):
        if hasattr(socket,"SO_EXCLUSIVEADDRUSE"):
            self.allow_reuse_address=False
            self.allow_reuse_port=False
            self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        super().server_bind()

def serialized(method):
    @wraps(method)
    def run(self):
        if self.path.startswith('/api/'):
            # A half-sent file must never hold the editor session lock.
            if urllib.parse.urlsplit(self.path).path in ("/api/open-upload", "/api/studio/card-world-capture") and method.__name__ == "do_POST":
                try:
                    size=int(self.headers.get("Content-Length","0"))
                    if not 0 < size <= 10*1024*1024:
                        raise ValueError
                    body=self.rfile.read(size)
                    if len(body)!=size:
                        raise ValueError
                except (ValueError,TimeoutError):
                    json_response(self,400,{"error":"bad_request","detail":"Incomplete or oversized upload. Choose the save again."})
                    return
                self._upload_body=io.BytesIO(body)
            exporting=urllib.parse.urlsplit(self.path).path=="/api/release-export"
            if exporting and not _export_lock.acquire(blocking=False):
                json_response(self,409,{"error":"export_busy","detail":"A release export is already in progress."})
                return
            try:
                with _session_lock:
                    token=self.headers.get("X-Editor-Session")
                    if token and (EDITOR is None or token!=EDITOR.snapshot_id("")):
                        json_response(self,409,{"error":"session_changed",
                            "detail":"Another tab or server session opened a different save. Reload this tab to see the active save."})
                        return
                    return method(self)
            finally:
                if exporting:
                    _export_lock.release()
        return method(self)
    return run



DEMO_ROOT = Path(__file__).resolve().parent
STATIC_ROOT = DEMO_ROOT / "static"
WORK_ROOT = Path(os.environ["LOCALAPPDATA"]) / "Whiteshark GTA VI Editor" / "work"
BACKUP_ROOT = WORK_ROOT.parent / "Backups"
HOST = "127.0.0.1"

EDITOR: SaveEditor | None = None


def browser_values(value: Any) -> Any:
    """Keep integers outside JavaScript's safe range exact across JSON round trips."""
    if type(value) is int and abs(value) >= 2**53:
        return str(value)
    if isinstance(value, dict):
        return {key: browser_values(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [browser_values(item) for item in value]
    return value


def json_response(handler: BaseHTTPRequestHandler, status: int, payload: Any) -> None:
    body = json.dumps(browser_values(payload), ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def read_json(handler: BaseHTTPRequestHandler) -> dict[str, Any]:
    length = int(handler.headers.get("Content-Length", "0"))
    if length <= 0 or length > 10 * 1024 * 1024:
        raise EditorError("bad_request")
    try:
        value = json.loads(getattr(handler,"_upload_body",handler.rfile).read(length))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise EditorError("bad_request", str(exc)) from exc
    if not isinstance(value, dict):
        raise EditorError("bad_request")
    return value


def download_name(name: str) -> str:
    slot = re.fullmatch(r"(SARC[0-9]{4})(?: ?\([0-9]+\))?(?:\.sarc)?", name, re.ASCII | re.I)
    return slot.group(1).upper() if slot else "working.sarc"


def standalone_save(data: bytes) -> bytes:
    """Keep the original working file intact. Use game alignment for a loose JSAV."""
    try:
        result = money.repad(data)
        if result.rstrip(b"\0") != data.rstrip(b"\0"):
            raise EditorError("write_failed", "The export would change the save payload.")
        entries, sections, _, _, tail = money._load(result)
        if not entries or not tail or len(result) % 16:
            raise ValueError("Invalid save layout")
        for section in sections:
            json.loads(section)
    except (ValueError, IndexError, money.SaveError) as exc:
        raise EditorError("write_failed", "The exported save did not pass verification.") from exc
    return result


def export_copy(session: SaveEditor) -> bytes:
    """Verify every download. Preserve the source framing on an untouched or undone save."""
    data = session.working_path.read_bytes()
    return studio.download_bytes(session,data,standalone_save)


def wallet_deltas(original: bytes, output: bytes):
    """Compare personal cash and account balances in the download with the loaded copy."""
    if original == output:
        return []
    try:
        scans = [money.scan(blob)["items"] for blob in (original, output)]
    except money.SaveError:
        return None
    result = []
    for inv, name in enumerate(("Lucia", "Jason")):
        old, new = [[i["value"] for i in rows if i["kind"] == "cash" and i["inv"] == inv]
                    for rows in scans]
        if old != new:
            if not old and len(new) == 1:
                # Only a verified empty wallet can contribute a zero opening balance.
                import character_fields
                if any(owner == name.lower() and amount == 0 and limit is not None
                       for owner, amount, limit, _, _ in character_fields.wallets(original)):
                    old = [0]
            if len(old) != 1 or len(new) != 1:
                return None
            result.append(dict(name=name, before=old[0], after=new[0]))
    for kind, name in (("bank", "BuckMe checking"), ("savings", "Family Savings"),
                       ("pending", "Pending deposits"), ("stash", "Safehouse stash")):
        old, new = [[(i["inv"], i["value"]) for i in rows if i["kind"] == kind] for rows in scans]
        if old != new:
            if len(old) != 1 or len(new) != 1 or old[0][0] != new[0][0]:
                return None
            result.append(dict(name=name, accountKind=kind, before=old[0][1], after=new[0][1]))
    return result


def checked_snapshot(session: SaveEditor, snapshot: str) -> bytes:
    data=session.working_path.read_bytes()
    if snapshot!=session.snapshot_id(studio.digest(data)):
        raise EditorError("stale_field","The save or its contents changed. Reload the editor before continuing.")
    return data


def comparison_report(session: SaveEditor, body: dict) -> dict:
    """Keep only the latest original-to-working report on this editor instance."""
    import progress_compare
    import robbery_fields

    after=checked_snapshot(session,body.get("snapshot"))
    before=studio.baseline(session,body,BACKUP_ROOT)
    original="data" not in body and "id" not in body
    report=None
    if original:
        key=(studio.digest(before),studio.digest(after))
        cached=getattr(session,"_original_comparison",None)
        if cached and cached[0]==key:
            report=cached[1]
    if report is None:
        report=studio.compare(session,before,after)
        report["progress"]=progress_compare.compare(session,before,after)
        if original and not report["progress"]["issues"]:
            session._original_comparison=(key,report)
    if original:
        progress=robbery_fields.with_revert_metadata(session,before,after,report["progress"])
        if progress is not report["progress"]:
            return dict(report,progress=progress)
    return report


def backed_up(candidate: SaveEditor) -> SaveEditor:
    """Activate a save only after a byte-identical recovery file is available."""
    data = candidate.original_path.read_bytes()
    if data != candidate.working_path.read_bytes():
        raise EditorError("backup_failed", "The source changed during loading. Open it again.")
    now = datetime.now()
    root = BACKUP_ROOT
    folder = root / now.date().isoformat() / (now.strftime("%H-%M-%S-%f") + "-" + uuid4().hex[:8])
    name = download_name(getattr(candidate, "source_name", candidate.source.name))
    dest = folder / (name if name != "working.sarc" else "original.sarc")
    temp = folder / "backup.part"
    try:
        folder.mkdir(parents=True, exist_ok=False)
        with temp.open("xb") as f:
            f.write(data)
        if temp.read_bytes() != data:
            raise OSError("Backup verification failed")
        temp.rename(dest)
    except OSError as exc:
        raise EditorError("backup_failed","Could not verify a backup. Check free space and write access to "+str(root)) from exc
    candidate.backup_path = dest
    return candidate


class Handler(BaseHTTPRequestHandler):
    server_version = "GTAVisaveDemo/1"
    timeout = 20

    def allow_request(self):
        host = f"{HOST}:{self.server.server_port}"
        if (self.headers.get("Host") != host or self.headers.get("Origin", "http://" + host) != "http://" + host
                or self.headers.get("Sec-Fetch-Site", "none") not in ("none","same-origin")
                or (self.command=="POST" and self.headers.get("X-Editor") != "local")):
            self.send_error(403)
            return False
        return True

    def end_headers(self):
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'")
        super().end_headers()

    def log_message(self, fmt: str, *args: Any) -> None:
        return

    @serialized
    def do_GET(self) -> None:
        if not self.allow_request(): return
        parsed = urllib.parse.urlsplit(self.path)
        query = urllib.parse.parse_qs(parsed.query)
        try:
            if parsed.path.startswith('/api/studio/'):
                self.require_editor()
                if parsed.path.startswith("/api/studio/search") and "snapshot" in query:
                    versions=query["snapshot"]
                    checked_snapshot(EDITOR,versions[0] if len(versions)==1 else "")
                if parsed.path == "/api/studio/export-review":
                    current = EDITOR
                    working = current.working_path.read_bytes()
                    original = current.original_path.read_bytes()
                    output = studio.download_bytes(current,working,standalone_save)
                    json_response(self,200,dict(snapshot=current.snapshot_id(studio.digest(working)),
                        filename=download_name(getattr(current,"source_name",current.source.name)),
                        original=studio.digest(original),working=studio.digest(working),
                        wallets=wallet_deltas(original,output),download=studio.digest(output),
                        size=len(output),undo=len(current._undo_stack)))
                    return
                json_response(self,200,studio.read(EDITOR,parsed.path.split('/')[-1],BACKUP_ROOT))
                return
            if parsed.path == "/api/status":
                if query.get("brief")==["1"]:
                    current=EDITOR
                    status=None
                    if current:
                        revision=studio.digest(current.working_path.read_bytes())
                        status=dict(session=current.snapshot_id(""),snapshot=current.snapshot_id(revision))
                    json_response(self,200,{"editor":status})
                    return
                status=EDITOR.status() if EDITOR else None
                if status:
                    status["downloadName"]=download_name(status["sourceName"])
                json_response(self, 200, {"editor": status})
                return
            if parsed.path == "/api/sections":
                self.require_editor()
                sections = EDITOR.sections()
                json_response(
                    self,
                    200,
                    {
                        "sections": [
                            {
                                "index": item.index,
                                "hash": item.hash,
                                "name": item.name,
                                "textLength": item.text_length,
                                "fieldCount": item.field_count,
                            }
                            for item in sections
                        ]
                    },
                )
                return
            if parsed.path == "/api/domains":
                self.require_editor()
                json_response(self, 200, {"domains": EDITOR.domains()})
                return
            if parsed.path == "/api/progression":
                self.require_editor()
                import progression_catalog
                current = EDITOR
                raw = current.working_path.read_bytes()
                report = progression_catalog.read(raw, current._stat_value_path)
                report["revision"] = studio.digest(raw)
                json_response(self, 200, report)
                return
            if parsed.path == "/api/outfit-catalogue":
                self.require_editor()
                import outfit_browser
                who = query.get("who", [""])[0]
                if who not in ("lucia", "jason"):
                    raise EditorError("bad_value","Choose a character.")
                json_response(self,200,outfit_browser.browse(EDITOR.working_path.read_bytes(),who))
                return
            if parsed.path == "/api/fields":
                self.require_editor()
                hash_value = query.get("section", [""])[0]
                fields = EDITOR.fields(
                    hash_value,
                    query.get("q", [""])[0],
                    int(query.get("offset", ["0"])[0]),
                    int(query.get("limit", ["100"])[0]),
                    query.get("raw", ["false"])[0].lower() == "true",
                    query.get("domain", [""])[0],
                    query.get("subnav", [""])[0],
                    query.get("choice", [""])[0],
                    query.get("stuntFilter", [""])[0],
                    query.get("vehicleFamily", [""])[0],
                    query.get("weaponShop", [""])[0],
                )
                json_response(self, 200, fields)
                return
            if parsed.path == "/api/download":
                self.require_editor()
                current = EDITOR
                versions=query.get("snapshot",[])
                raw=checked_snapshot(current,versions[0] if len(versions)==1 else "")
                data=studio.download_bytes(current,raw,standalone_save)
                filename = download_name(getattr(current, "source_name", current.source.name))
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            self.serve_static(parsed.path)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            # The browser cancelled a read. Sending a second response fails on the same socket.
            self.close_connection = True
        except (money.SaveError, struct.error) as exc:
            detail = ("Choose a decrypted GTA VI story save (JSAV). Encrypted saves and archives cannot be opened here."
                      if str(exc) == "not_jsav" else "The save layout is incomplete or unsupported. Check the original file.")
            json_response(self, 400, {"error": "invalid_save", "detail": detail})
        except EditorError as exc:
            json_response(self, 400, {"error": exc.code, "detail": exc.detail, **({"inventoryCapacity":exc.inventory_capacity} if hasattr(exc,"inventory_capacity") else {})})
        except (ValueError, KeyError, OSError, TypeError, IndexError, studio.featurelib.FeatureError) as exc:
            json_response(self, 400, {"error": "bad_request", "detail": str(exc)})

    @serialized
    def do_POST(self) -> None:
        global EDITOR
        if not self.allow_request(): return
        parsed = urllib.parse.urlsplit(self.path)
        try:
            if parsed.path == "/api/pick":
                paths = self.server.window.create_file_dialog()
                if not paths:
                    json_response(self, 200, {"cancelled": True})
                    return
                source = Path(paths[0])
                candidate = backed_up(SaveEditor(source, create_work_dir(WORK_ROOT, source)))
                status = candidate.status()
                EDITOR = candidate
                json_response(self, 200, {"editor": status})
                return
            if parsed.path == "/api/open-upload":
                body = read_json(self)
                name = str(body.get("name", "save.sarc"))
                encoded = body.get("data")
                if not isinstance(encoded, str):
                    raise EditorError("bad_request", "Missing file data")
                try:
                    data = base64.b64decode(encoded, validate=True)
                except (ValueError, base64.binascii.Error) as exc:
                    raise EditorError("bad_request", "Invalid file data") from exc
                if body.get("snapshot"):
                    self.require_editor()
                    checked_snapshot(EDITOR,body["snapshot"])
                work_dir = create_work_dir(WORK_ROOT, Path(name))
                EDITOR = backed_up(SaveEditor.from_bytes(data, name, work_dir))
                json_response(self, 200, {"editor": EDITOR.status()})
                return
            if parsed.path == "/api/update":
                self.require_editor()
                body = read_json(self)
                result = EDITOR.update(
                    str(body.get("section", "")),
                    str(body.get("path", "")),
                    body.get("value"),
                    body.get("expected"),
                    body.get("mode"),
                    expected_map_best=body.get("expectedMapBest"),
                )
                json_response(self, 200, result)
                return
            if parsed.path.startswith('/api/studio/'):
                if self.headers.get('Content-Type','').split(';')[0] != 'application/json':
                    raise EditorError('bad_request')
                action = parsed.path.split('/')[-1]
                body = read_json(self)
                if action=='inspect':
                    json_response(self,200,studio.inspect(body))
                    return
                self.require_editor()
                if action=='card-world-capture':
                    raw = checked_snapshot(EDITOR, body.get("snapshot"))
                    encoded = body.get("data")
                    if not isinstance(encoded, str):
                        raise EditorError("bad_request", "Choose the after-pickup save.")
                    try:
                        capture = base64.b64decode(encoded, validate=True)
                    except (ValueError, base64.binascii.Error) as exc:
                        raise EditorError("bad_request", "Could not read the capture file.") from exc
                    report=card_world_transfer.prepare(EDITOR,raw,capture,EditorError)
                elif action=='apply':
                    changes=body.get("changes")
                    if not isinstance(changes,list) or not all(isinstance(c,dict) for c in changes):
                        raise EditorError("bad_request")
                    if any(c.get("mode")=="studio" and c.get("path")=="preset"
                           for c in changes) and not body.get("previewSha256"):
                        raise EditorError("stale_field","Preview and stage the preset before applying it.")
                    report=studio.batch(EDITOR,body,standalone_save)
                elif action=='preview':
                    report=studio.batch(EDITOR,body,standalone_save,preview=True)
                elif action=='redo':
                    checked_snapshot(EDITOR,body.get("snapshot"))
                    report=EDITOR.redo()
                elif action=='compare':
                    report=comparison_report(EDITOR,body)
                elif action=='restore':
                    checked_snapshot(EDITOR,body.get("snapshot"))
                    source=studio.backup_file(BACKUP_ROOT,body['id'])
                    EDITOR=backed_up(SaveEditor(source,create_work_dir(WORK_ROOT,source)))
                    report={'restored':True}
                else:
                    raise EditorError('bad_request')
                json_response(self,200,report)
                return
            if parsed.path == "/api/undo":
                self.require_editor()
                checked_snapshot(EDITOR,self.headers.get("X-Editor-Snapshot"))
                json_response(self, 200, EDITOR.undo())
                return
            if parsed.path == "/api/revert":
                self.require_editor()
                checked_snapshot(EDITOR,self.headers.get("X-Editor-Snapshot"))
                EDITOR.revert()
                json_response(self, 200, {"reverted": True})
                return
            json_response(self, 404, {"error": "not_found"})
        except (money.SaveError, struct.error) as exc:
            detail = ("Choose a decrypted GTA VI story save (JSAV). Encrypted saves and archives cannot be opened here."
                      if str(exc) == "not_jsav" else "The save layout is incomplete or unsupported. Check the original file.")
            json_response(self, 400, {"error": "invalid_save", "detail": detail})
        except EditorError as exc:
            json_response(self, 400, {"error": exc.code, "detail": exc.detail, **({"inventoryCapacity":exc.inventory_capacity} if hasattr(exc,"inventory_capacity") else {})})
        except (ValueError, KeyError, OSError, TypeError, IndexError, studio.featurelib.FeatureError) as exc:
            json_response(self, 400, {"error": "bad_request", "detail": str(exc)})

        except Exception as exc:
            json_response(self, 400, {"error":"read_failed", "detail": "Could not read the file (" + type(exc).__name__ + "). Check that it is a decrypted GTA VI save."})

    def require_editor(self) -> None:
        if EDITOR is None:
            raise EditorError("no_save_open")

    def serve_static(self, path: str) -> None:
        requested = "index.html" if path in ("", "/") else path.lstrip("/")
        target = (STATIC_ROOT / requested).resolve()
        if STATIC_ROOT.resolve() not in target.parents and target != STATIC_ROOT.resolve():
            json_response(self, 404, {"error": "not_found"})
            return
        if not target.is_file():
            json_response(self, 404, {"error": "not_found"})
            return
        data = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(target.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        cache = "private, max-age=86400" if target.parent == STATIC_ROOT / "photos" or STATIC_ROOT / "atlas" in target.parents else "no-store"
        self.send_header("Cache-Control", cache)
        self.end_headers()
        self.wfile.write(data)


def main() -> None:
    import threading
    import webview

    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    webview.settings["ALLOW_DOWNLOADS"] = True
    with ThreadingHTTPServer((HOST, 0), Handler) as server:
        url = f"http://{HOST}:{server.server_port}/"
        worker = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": .1},
                                  name="Editor local service", daemon=True)
        worker.start()
        try:
            server.window = webview.create_window("Whiteshark GTA VI Editor", url, width=1280, height=850,
                                  min_size=(820, 560), background_color="#090b12")
            webview.start(gui="edgechromium", private_mode=True)
        finally:
            server.shutdown()
            worker.join()


if __name__ == "__main__":
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w")
    try:
        main()
    except Exception as exc:
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, "The editor could not open. Check that the full ZIP is extracted and Microsoft Edge WebView2 Runtime is installed.\n\n" + str(exc), "Whiteshark GTA VI Editor", 0x10)
        raise SystemExit(1)
