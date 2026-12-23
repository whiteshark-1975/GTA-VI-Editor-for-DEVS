"""Whiteshark Gaming card pickup hotfix, Windows, version 1.0.0."""
import os
import sys
import tempfile
import threading
import queue
import json
import webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
from card_hotfix_core import patch

CREDIT = 'Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)'
NOTICE = 'Modified version of Save Garage. This unofficial tool is not made, checked or supported by NotHGM.'


def export(source, target):
    source, target = Path(source), Path(target)
    if target.exists() or target.resolve() == source.resolve():
        raise FileExistsError('Choose a new filename. Existing files are protected.')
    if not 16 <= source.stat().st_size <= 64 * 1024 * 1024:
        raise ValueError('Choose a decrypted GTA VI SARC save.')
    raw = source.read_bytes()
    if raw[:4] != b'JSAV':
        raise ValueError('Choose a decrypted SARC file with a JSAV header.')
    data, report = patch(raw)
    if patch(data)[0] != data:
        raise ValueError('The output failed the repeat-application check.')
    if source.read_bytes() != raw:
        raise ValueError('The input changed. Select the current file again.')
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
        temp = Path(f.name)
    try:
        temp.write_bytes(data)
        if temp.read_bytes() != data:
            raise OSError('Could not verify the written copy.')
        if os.name == 'nt':
            temp.rename(target)
        else:
            os.link(temp, target)
    finally:
        temp.unlink(missing_ok=True)
    return report


def gui():
    root = tk.Tk()
    root.title('Whiteshark Gaming  /  GTA VI  /  Card Hotfix 1.0.0')
    root.resizable(False, False)
    bg, panel, mint, fg = '#0b1523', '#162639', '#55e3ce', '#eff6ff'
    root.configure(bg=bg)
    icon = Path(__file__).with_name('Hotfix.ico')
    if icon.exists():
        root.iconbitmap(str(icon))
    main = tk.Frame(root, bg=bg, padx=26, pady=20)
    main.pack()
    def label(text, size=10, color=fg, bold=False):
        x = tk.Label(main, text=text, anchor='w', justify='left', wraplength=560,
                     fg=color, bg=bg, font=('Segoe UI',size,'bold' if bold else 'normal'))
        x.pack(fill='x', pady=3)
        return x
    label('WHITESHARK GAMING    /    GTA VI    +    PS5', 9, mint, True)
    label('Card pickup hotfix', 22, fg, True)
    label('Apply pickup records for all 480 card editions to a new save copy. Your inventory and original file stay unchanged.')
    label('12 locations still need in-game confirmation.', 10, '#ffc77b')
    selected = None
    results = queue.Queue()
    def choose():
        nonlocal selected
        s = filedialog.askopenfilename(title='Choose a decrypted SARC save')
        if s:
            selected = Path(s)
            status.config(text=selected.name, fg=fg)
            apply.config(state='normal')
    def button(text, fn, primary=False):
        b = tk.Button(main, text=text, font=('Segoe UI',11,'bold'), relief='flat', bd=0,
                      fg=bg if primary else fg, bg=mint if primary else panel, pady=8,
                      activebackground='#91f4e3',activeforeground=bg,command=fn,cursor='hand2')
        b.pack(fill='x',pady=6)
        return b
    browse = button('1    Choose decrypted save…',choose)
    status = label('No save selected',10,'#b1c6df')
    def run():
        dest = filedialog.asksaveasfilename(title='Save a new copy',initialdir=str(selected.parent),
                                            initialfile=selected.name+'-cards')
        if not dest:
            return
        def work():
            try:
                results.put(export(selected,dest))
            except Exception as e:
                results.put(e)
        def poll():
            if results.empty():
                root.after(100,poll)
                return
            result = results.get()
            root.protocol('WM_DELETE_WINDOW',root.destroy)
            for b in (browse,apply):
                b.config(state='normal')
            if isinstance(result,Exception):
                status.config(text='No copy created. Original unchanged.',fg='#ffc77b')
                messagebox.showerror('Could not create copy',str(result) or 'Unsupported save layout.')
            else:
                status.config(text='Verified copy  ·  '+Path(dest).name,fg=mint)
                messagebox.showinfo('Copy verified',('Pickup records applied.' if result.get('changed') else 'Records already present.')+'\n\n'+dest)
        for b in (browse,apply):
            b.config(state='disabled')
        root.protocol('WM_DELETE_WINDOW',lambda:None)
        status.config(text='Applying records and checking the copy…',fg=mint)
        threading.Thread(target=work,daemon=True).start()
        root.after(100,poll)
    apply=button('2    Apply and save a copy…',run,True)
    apply.config(state='disabled')
    label('Keep your backup. Test the copy in a spare slot before replacing a save.',9,'#b1c6df')
    link=label(CREDIT,9,mint)
    link.config(cursor='hand2')
    link.bind('<Button-1>',lambda e:webbrowser.open('https://github.com/NotHGM/save-garage'))
    label(NOTICE,9,'#b1c6df')
    root.mainloop()


if __name__ == '__main__':
    if len(sys.argv)==4 and sys.argv[1]=='--copy':
        try:
            result=export(*sys.argv[2:])
            if sys.stdout: print(json.dumps(result))
        except Exception as e:
            if sys.stderr: print(str(e),file=sys.stderr)
            sys.exit(1)
    else:
        gui()
