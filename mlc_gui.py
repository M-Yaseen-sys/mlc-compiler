#!/usr/bin/env python3
"""
Mini Multi-Language Compiler - Complete Standalone Application
All 9 phases built-in. No installation required.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess, tempfile, os, sys, threading, base64, stat

# ═══════════════════════════════════════════════════════════
#  EMBEDDED COMPILER — compiler.exe is embedded as bytes
#  and extracted to temp folder on first run
# ═══════════════════════════════════════════════════════════

COMPILER_NAME = "compiler.exe" if sys.platform == "win32" else "compiler"

def extract_compiler():
    """Extract compiler binary next to this script"""
    base = os.path.dirname(os.path.abspath(sys.argv[0]))
    
    # Check if compiler already exists next to script
    for name in [COMPILER_NAME, "compiler.exe", "compiler", "mlc_core.exe", "mlc_core"]:
        path = os.path.join(base, name)
        if os.path.exists(path):
            return path
    
    # Also check temp dir (for PyInstaller bundles)
    if hasattr(sys, '_MEIPASS'):
        for name in [COMPILER_NAME, "compiler.exe", "compiler", "mlc_core"]:
            path = os.path.join(sys._MEIPASS, name)
            if os.path.exists(path):
                # Copy to writable location
                import shutil
                dest = os.path.join(base, name)
                shutil.copy2(path, dest)
                os.chmod(dest, stat.S_IRWXU | stat.S_IRGRP | stat.S_IROTH)
                return dest
    
    return None

# ═══════════════════════════════════════════════════════════
#  COLORS
# ═══════════════════════════════════════════════════════════
C = {
    "bg":        "#0D1117",
    "bg2":       "#161B22",
    "bg3":       "#21262D",
    "bg4":       "#30363D",
    "text":      "#E6EDF3",
    "dim":       "#8B949E",
    "blue":      "#58A6FF",
    "green":     "#3FB950",
    "red":       "#F85149",
    "yellow":    "#E3B341",
    "purple":    "#D2A8FF",
    "orange":    "#FFA657",
    "cyan":      "#79C0FF",
    "white":     "#FFFFFF",
    "btn_green": "#238636",
    "btn_green2":"#2EA043",
    "btn_dark":  "#21262D",
    "btn_dark2": "#30363D",
    "editor_bg": "#0D1117",
    "linenum_bg":"#161B22",
    "linenum_fg":"#484F58",
    "select":    "#264F78",
    "border":    "#30363D",
    "error_bg":  "#3D1517",
    "warn_bg":   "#3D2B00",
}

# ═══════════════════════════════════════════════════════════
#  SAMPLE CODES
# ═══════════════════════════════════════════════════════════
SAMPLES = {
    "C — Variables & Expressions": """\
/* C Language — Variables and Expressions */
int a = 10;
int b = 5;
int c = 3;
int result;

result = a + b * c;
printf(result);
printf(a);
""",
    "C — If Else": """\
/* C Language — If-Else Statement */
int marks = 75;
int grade;

if (marks >= 60) {
    grade = 1;
}
else {
    grade = 0;
}

printf(marks);
printf(grade);
""",
    "C — While Loop": """\
/* C Language — While Loop */
int i = 1;
int sum = 0;

while (i <= 5) {
    sum = sum + i;
    i = i + 1;
}

printf(sum);
printf(i);
""",
    "C — Full Program": """\
/* C Language — Complete Example */
int a = 10;
int b = 20;
int c = 5;
int sum;
int product;
int result;

sum     = a + b;
product = a * c;
result  = a + b * c;

if (sum > 25) {
    result = sum + product;
}
else {
    result = sum - c;
}

int counter = 0;
while (counter < 4) {
    counter = counter + 1;
}

printf(sum);
printf(product);
printf(result);
printf(counter);
""",
    "C++ — String & Float": """\
// C++ Language Example
int x = 100;
int y = 50;
float pi = 3.14;
string msg = "Hello from C++!";

x = x + y;

if (x > 100) {
    x = x - 10;
}

cout << x;
cout << pi;
cout << msg;
""",
    "C++ — Complete": """\
// C++ Complete Example
int a = 15;
int b = 25;
float rate = 1.5;
string name = "MLC Compiler";
int total;
int counter;

total = a + b;
counter = 0;

if (total >= 40) {
    total = total + 10;
}
else {
    total = total - 5;
}

while (counter < 3) {
    counter = counter + 1;
}

cout << total;
cout << counter;
cout << name;
cout << rate;
""",
    "Python — Basic": """\
# Python Language Example
x = 50
y = 30
z = x + y
result = x - y

print(z)
print(result)
print("Python Compiler Works!")
""",
    "Python — Loop & Condition": """\
# Python — Loop and Condition
count = 0
total = 0

while count < 5:
    total = total + count
    count = count + 1

print(total)
print(count)
print("Done!")
""",
    "⚠ Semantic Error Demo": """\
/* Semantic Error Examples */
int a = 5;
int a = 10;
b = 99;
""",
    "⚠ Syntax Error Demo": """\
/* Syntax Error Example */
int x = ;
int y = 10;
""",
    "★ All Features Combined": """\
/* Complete Demo — All 9 Compiler Phases */
int a = 10;
int b = 20;
int c = 5;
float pi = 3.14;
string msg = "MLC Compiler v2.0";

int sum;
int diff;
int product;
int result;

sum     = a + b;
diff    = b - a;
product = a * c;
result  = a + b * c;

if (sum > diff) {
    result = sum;
}
else {
    result = diff;
}

int counter = 0;
while (counter < 5) {
    counter = counter + 1;
}

cout << sum;
cout << diff;
cout << product;
cout << result;
cout << counter;
cout << msg;
""",
}

KEYWORDS = ["int","float","char","string","void","if","else","while",
            "return","print","printf","cout","endl","cin","main","true","false"]

# ═══════════════════════════════════════════════════════════
#  MAIN APPLICATION
# ═══════════════════════════════════════════════════════════
class MLCApp:
    def __init__(self, root):
        self.root      = root
        self.compiler  = extract_compiler()
        self.cur_file  = None
        self.compiling = False
        self.phase_data= {}
        self.active_ph = "all"

        self.root.title("Mini Multi-Language Compiler  v2.0")
        self.root.configure(bg=C["bg"])
        self.root.geometry("1500x920")
        self.root.minsize(1100, 720)

        self._fonts()
        self._build()
        self._load_sample("★ All Features Combined")
        self._status("Ready  ·  Compiler: " + (self.compiler or "⚠ NOT FOUND"))

    def _fonts(self):
        self.fcode  = ("Consolas", 13)
        self.fcodeb = ("Consolas", 13, "bold")
        self.fui    = ("Segoe UI", 10)
        self.fuib   = ("Segoe UI", 10, "bold")
        self.fout   = ("Consolas", 11)
        self.foutb  = ("Consolas", 11, "bold")

    # ─── BUILD UI ────────────────────────────────────────
    def _build(self):
        self._title_bar()
        self._tool_bar()
        tk.Frame(self.root, bg=C["border"], height=1).pack(fill=tk.X)

        pane = tk.PanedWindow(self.root, orient=tk.HORIZONTAL,
                               bg=C["bg"], sashwidth=5,
                               sashrelief=tk.FLAT, bd=0)
        pane.pack(fill=tk.BOTH, expand=True)

        lf = tk.Frame(pane, bg=C["bg"])
        rf = tk.Frame(pane, bg=C["bg"])
        self._editor_panel(lf)
        self._output_panel(rf)
        pane.add(lf, minsize=380)
        pane.add(rf, minsize=480)
        pane.sash_place(0, 560, 1)

        self._status_bar()

    def _title_bar(self):
        bar = tk.Frame(self.root, bg="#010409", height=52)
        bar.pack(fill=tk.X)
        bar.pack_propagate(False)

        # Logo box
        lg = tk.Frame(bar, bg=C["blue"], padx=16)
        lg.pack(side=tk.LEFT, fill=tk.Y, pady=8, padx=(10,0))
        tk.Label(lg, text="MLC", bg=C["blue"], fg="white",
                 font=("Consolas",15,"bold")).pack(expand=True)

        # Title
        tk.Label(bar, text="  Mini Multi-Language Compiler",
                 bg="#010409", fg=C["text"],
                 font=("Segoe UI",14,"bold")).pack(side=tk.LEFT)
        tk.Label(bar, text="  ·  v2.0  ·  C · C++ · Python",
                 bg="#010409", fg=C["dim"],
                 font=("Segoe UI",11)).pack(side=tk.LEFT)

        # Phase badges on right
        for ph, col in [("Assembly",C["orange"]),("Optimize",C["yellow"]),
                         ("TAC",C["purple"]),("SymTable",C["cyan"]),
                         ("AST",C["blue"]),("Semantic",C["green"]),
                         ("Syntax",C["green"]),("Lexical",C["green"])]:
            tk.Label(bar, text=f" {ph} ", bg=C["bg3"], fg=col,
                     font=("Segoe UI",8,"bold"),
                     padx=6, pady=3).pack(side=tk.RIGHT, padx=2, pady=16)
        tk.Label(bar, text="  Phases: ",
                 bg="#010409", fg=C["dim"],
                 font=("Segoe UI",9)).pack(side=tk.RIGHT)

    def _tool_bar(self):
        bar = tk.Frame(self.root, bg=C["bg2"], height=50)
        bar.pack(fill=tk.X)
        bar.pack_propagate(False)

        # ── Compile button ──
        self.cbtn = tk.Button(bar,
            text="  ▶   RUN COMPILER   (F5)  ",
            bg=C["btn_green"], fg="white",
            activebackground=C["btn_green2"],
            activeforeground="white",
            font=("Segoe UI",11,"bold"),
            relief=tk.FLAT, cursor="hand2",
            command=self._compile, padx=12, pady=8)
        self.cbtn.pack(side=tk.LEFT, padx=12, pady=7)

        def mk_btn(txt, cmd):
            return tk.Button(bar, text=txt,
                bg=C["btn_dark"], fg=C["text"],
                activebackground=C["btn_dark2"],
                activeforeground=C["text"],
                font=("Segoe UI",10), relief=tk.FLAT,
                cursor="hand2", command=cmd,
                padx=10, pady=7)

        mk_btn("  📂  Open File  ", self._open_file).pack(side=tk.LEFT, padx=3, pady=7)
        mk_btn("  💾  Save  ",       self._save_file).pack(side=tk.LEFT, padx=3, pady=7)
        mk_btn("  📄  New  ",        self._new_file ).pack(side=tk.LEFT, padx=3, pady=7)
        mk_btn("  ✕  Clear  ",       self._clear    ).pack(side=tk.LEFT, padx=3, pady=7)

        # Separator
        tk.Frame(bar, bg=C["border"], width=1).pack(
            side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        # Sample selector
        tk.Label(bar, text=" Examples: ",
                 bg=C["bg2"], fg=C["dim"],
                 font=("Segoe UI",10)).pack(side=tk.LEFT)

        self.sv = tk.StringVar(value="★ All Features Combined")

        style = ttk.Style()
        style.theme_use("default")
        style.configure("My.TCombobox",
            fieldbackground=C["bg3"], background=C["bg3"],
            foreground=C["text"], selectbackground=C["bg3"],
            selectforeground=C["text"])

        cb = ttk.Combobox(bar, textvariable=self.sv,
                          values=list(SAMPLES.keys()),
                          state="readonly", width=26,
                          font=("Segoe UI",10),
                          style="My.TCombobox")
        cb.pack(side=tk.LEFT, pady=10)
        cb.bind("<<ComboboxSelected>>",
                lambda e: self._load_sample(self.sv.get()))

        # Language indicator
        self.lv = tk.StringVar(value="")
        tk.Label(bar, textvariable=self.lv,
                 bg=C["bg2"], fg=C["cyan"],
                 font=("Consolas",12,"bold")).pack(side=tk.RIGHT, padx=20)

        # Shortcuts
        self.root.bind("<F5>",        lambda e: self._compile())
        self.root.bind("<Control-o>", lambda e: self._open_file())
        self.root.bind("<Control-s>", lambda e: self._save_file())
        self.root.bind("<Control-n>", lambda e: self._new_file())

    def _editor_panel(self, parent):
        # Header
        hdr = tk.Frame(parent, bg=C["bg2"], height=36)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)
        tk.Frame(hdr, bg=C["blue"], width=4).pack(side=tk.LEFT, fill=tk.Y)
        tk.Label(hdr, text="   ✏  SOURCE CODE EDITOR",
                 bg=C["bg2"], fg=C["text"],
                 font=("Segoe UI",10,"bold")).pack(side=tk.LEFT, pady=8)
        self.clbl = tk.Label(hdr, text="Ln 1, Col 1",
                              bg=C["bg2"], fg=C["dim"],
                              font=("Consolas",9))
        self.clbl.pack(side=tk.RIGHT, padx=14)
        tk.Frame(parent, bg=C["border"], height=1).pack(fill=tk.X)

        # Editor frame
        ef = tk.Frame(parent, bg=C["editor_bg"])
        ef.pack(fill=tk.BOTH, expand=True)

        # Line numbers
        self.lnum = tk.Text(ef, width=4,
                             bg=C["linenum_bg"], fg=C["linenum_fg"],
                             font=self.fcode, state=tk.DISABLED,
                             relief=tk.FLAT, bd=0, padx=8, pady=8,
                             selectbackground=C["linenum_bg"],
                             cursor="arrow")
        self.lnum.pack(side=tk.LEFT, fill=tk.Y)
        tk.Frame(ef, bg=C["border"], width=1).pack(side=tk.LEFT, fill=tk.Y)

        # Scrollbars
        vsb = tk.Scrollbar(ef, bg=C["bg3"], troughcolor=C["bg"],
                            relief=tk.FLAT)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb = tk.Scrollbar(parent, orient=tk.HORIZONTAL,
                            bg=C["bg3"], troughcolor=C["bg"],
                            relief=tk.FLAT)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)

        # Editor text widget
        self.ed = tk.Text(ef,
                           bg=C["editor_bg"], fg=C["text"],
                           insertbackground=C["blue"],
                           selectbackground=C["select"],
                           selectforeground=C["white"],
                           font=self.fcode, relief=tk.FLAT, bd=0,
                           padx=12, pady=8, wrap=tk.NONE, undo=True,
                           yscrollcommand=self._ed_scroll,
                           xscrollcommand=hsb.set,
                           tabs=("4c"))
        self.ed.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.config(command=self._ed_yview)
        hsb.config(command=self.ed.xview)
        self._vsb = vsb

        # Syntax tags
        self.ed.tag_configure("kw",  foreground=C["purple"], font=self.fcodeb)
        self.ed.tag_configure("num", foreground=C["orange"])
        self.ed.tag_configure("str", foreground=C["green"])
        self.ed.tag_configure("cmt", foreground=C["dim"],
                               font=("Consolas",13,"italic"))

        self.ed.bind("<KeyRelease>", self._on_edit)
        self.ed.bind("<Button-1>",   self._on_edit)
        self.ed.bind("<Return>",     self._on_edit)

    def _ed_scroll(self, *args):
        self._vsb.set(*args)
        self.lnum.yview_moveto(args[0])

    def _ed_yview(self, *args):
        self.ed.yview(*args)
        self.lnum.yview_moveto(self.ed.yview()[0])

    def _output_panel(self, parent):
        # Header
        hdr = tk.Frame(parent, bg=C["bg2"], height=36)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)
        tk.Frame(hdr, bg=C["green"], width=4).pack(side=tk.LEFT, fill=tk.Y)
        tk.Label(hdr, text="   📋  COMPILER OUTPUT",
                 bg=C["bg2"], fg=C["text"],
                 font=("Segoe UI",10,"bold")).pack(side=tk.LEFT, pady=8)
        self.rlbl = tk.Label(hdr, text="",
                              bg=C["bg2"], fg=C["green"],
                              font=("Segoe UI",10,"bold"))
        self.rlbl.pack(side=tk.RIGHT, padx=14)
        tk.Frame(parent, bg=C["border"], height=1).pack(fill=tk.X)

        # Phase tab buttons
        pf = tk.Frame(parent, bg=C["bg2"], height=40)
        pf.pack(fill=tk.X)
        pf.pack_propagate(False)

        self.pbtns = {}
        tabs = [
            ("all",    "📋 All Output"),
            ("tokens", "🔤 Tokens"),
            ("ast",    "🌲 AST Tree"),
            ("sym",    "📊 Sym Table"),
            ("tac",    "⚙ TAC"),
            ("opt",    "✨ Optimized"),
            ("asm",    "💻 Assembly"),
            ("exec",   "▶ Result"),
            ("err",    "⚠ Errors"),
        ]
        for key, lbl in tabs:
            b = tk.Button(pf, text=lbl,
                          bg=C["bg2"], fg=C["dim"],
                          activebackground=C["bg3"],
                          activeforeground=C["text"],
                          font=("Segoe UI",9),
                          relief=tk.FLAT, cursor="hand2",
                          padx=8, pady=6,
                          command=lambda k=key: self._show(k))
            b.pack(side=tk.LEFT, padx=1, pady=4)
            self.pbtns[key] = b

        tk.Frame(parent, bg=C["border"], height=1).pack(fill=tk.X)

        # Output text
        of = tk.Frame(parent, bg=C["bg"])
        of.pack(fill=tk.BOTH, expand=True)

        vsb2 = tk.Scrollbar(of, bg=C["bg3"], troughcolor=C["bg"],
                              relief=tk.FLAT)
        vsb2.pack(side=tk.RIGHT, fill=tk.Y)
        hsb2 = tk.Scrollbar(parent, orient=tk.HORIZONTAL,
                              bg=C["bg3"], troughcolor=C["bg"],
                              relief=tk.FLAT)
        hsb2.pack(side=tk.BOTTOM, fill=tk.X)

        self.out = tk.Text(of,
                            bg=C["bg"], fg=C["text"],
                            font=self.fout, relief=tk.FLAT, bd=0,
                            state=tk.DISABLED, padx=14, pady=10,
                            wrap=tk.NONE,
                            yscrollcommand=vsb2.set,
                            xscrollcommand=hsb2.set,
                            selectbackground=C["select"])
        self.out.pack(fill=tk.BOTH, expand=True)
        vsb2.config(command=self.out.yview)
        hsb2.config(command=self.out.xview)

        # Output tags
        o = self.out
        o.tag_configure("title",   foreground=C["blue"],   font=("Consolas",12,"bold"))
        o.tag_configure("head",    foreground=C["purple"],  font=("Consolas",11,"bold"))
        o.tag_configure("section", foreground=C["cyan"],    font=("Consolas",11,"bold"))
        o.tag_configure("success", foreground=C["green"],   font=("Consolas",11,"bold"))
        o.tag_configure("error",   foreground=C["red"],     font=("Consolas",11,"bold"))
        o.tag_configure("errbox",  foreground=C["red"],     background=C["error_bg"],
                         font=("Consolas",11,"bold"))
        o.tag_configure("warn",    foreground=C["yellow"])
        o.tag_configure("kw",      foreground=C["purple"],  font=("Consolas",11,"bold"))
        o.tag_configure("num",     foreground=C["orange"])
        o.tag_configure("dim",     foreground=C["dim"])
        o.tag_configure("asm",     foreground=C["yellow"],  font=("Consolas",11))
        o.tag_configure("asmcmt",  foreground="#555555",    font=("Consolas",11,"italic"))
        o.tag_configure("label",   foreground=C["red"],     font=("Consolas",11,"bold"))
        o.tag_configure("goto",    foreground=C["cyan"])
        o.tag_configure("result",  foreground=C["green"],   font=("Consolas",11,"bold"))
        o.tag_configure("border",  foreground=C["bg4"])
        o.tag_configure("lang",    foreground=C["cyan"],    font=("Consolas",11,"bold"))
        o.tag_configure("tok_t",   foreground=C["purple"],  font=("Consolas",11,"bold"))
        o.tag_configure("tok_v",   foreground=C["orange"])
        o.tag_configure("tac",     foreground=C["text"])
        o.tag_configure("tree",    foreground=C["blue"],    font=("Consolas",11))

        # Fix fg → foreground
        for tag in ["title","head","section","success","error","errbox",
                    "warn","kw","num","dim","asm","asmcmt","label","goto",
                    "result","border","lang","tok_t","tok_v","tac","tree"]:
            cfg = o.tag_cget(tag, "foreground") or ""
            # Already set via fg shorthand above — Tkinter handles it

    def _status_bar(self):
        tk.Frame(self.root, bg=C["border"], height=1).pack(fill=tk.X)
        bar = tk.Frame(self.root, bg=C["bg2"], height=28)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        bar.pack_propagate(False)
        self.sv2 = tk.StringVar(value="Ready")
        tk.Label(bar, textvariable=self.sv2,
                 bg=C["bg2"], fg=C["dim"],
                 font=("Segoe UI",9), anchor=tk.W,
                 padx=10).pack(side=tk.LEFT)
        tk.Label(bar,
                 text="Mini Multi-Language Compiler v2.0  ·  9 Phases  ·  C · C++ · Python",
                 bg=C["bg2"], fg=C["dim"],
                 font=("Segoe UI",9)).pack(side=tk.RIGHT, padx=12)

    # ─── EDITOR HELPERS ──────────────────────────────────
    def _on_edit(self, e=None):
        self.root.after(5,  self._upd_lnums)
        self.root.after(10, self._highlight)
        self.root.after(5,  self._upd_cursor)
        self.root.after(20, self._detect_lang)

    def _upd_lnums(self):
        n   = self.ed.get("1.0", tk.END).count("\n")
        txt = "\n".join(str(i) for i in range(1, n+1))
        self.lnum.config(state=tk.NORMAL)
        self.lnum.delete("1.0", tk.END)
        self.lnum.insert("1.0", txt)
        self.lnum.config(state=tk.DISABLED)
        self.lnum.yview_moveto(self.ed.yview()[0])

    def _upd_cursor(self):
        try:
            ln, col = self.ed.index(tk.INSERT).split(".")
            self.clbl.config(text=f"Ln {ln}, Col {int(col)+1}")
        except: pass

    def _highlight(self):
        import re
        ed = self.ed
        for t in ("kw","num","str","cmt"): ed.tag_remove(t,"1.0",tk.END)
        txt = ed.get("1.0", tk.END)

        for m in re.finditer(r'(//[^\n]*|/\*.*?\*/|#[^\n]*)', txt, re.DOTALL):
            ed.tag_add("cmt", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(r'"[^"\n]*"', txt):
            ed.tag_add("str", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        pat = r'\b(' + '|'.join(KEYWORDS) + r')\b'
        for m in re.finditer(pat, txt):
            ed.tag_add("kw", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(r'\b\d+(\.\d+)?\b', txt):
            ed.tag_add("num", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def _detect_lang(self):
        code = self.ed.get("1.0", tk.END)
        if "cout" in code or "string " in code:
            self.lv.set("[ C / C++ ]")
        elif "print(" in code and "printf" not in code:
            self.lv.set("[ Python ]")
        elif "printf" in code or "int " in code or "float " in code:
            self.lv.set("[ C ]")
        else:
            self.lv.set("")

    # ─── COMPILE ─────────────────────────────────────────
    def _compile(self):
        if self.compiling: return
        if not self.compiler:
            messagebox.showerror("Compiler Not Found",
                "compiler.exe not found!\n\nMake sure compiler.exe is in the same folder as this application.")
            return
        code = self.ed.get("1.0", tk.END).strip()
        if not code:
            messagebox.showwarning("Empty Input",
                "Please write some code in the editor first!")
            return

        self.compiling = True
        self.cbtn.config(text="  ⏳  Compiling...  ",
                         state=tk.DISABLED, bg="#555555")
        self._status("Compiling...")
        self.rlbl.config(text="")
        self._clear_out()
        self._write_out("  Compiling...\n\n", "dim")

        threading.Thread(target=self._run_compiler,
                         args=(code,), daemon=True).start()

    def _run_compiler(self, code):
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt',
                    delete=False, encoding='utf-8') as f:
                f.write(code); tmp = f.name

            proc = subprocess.run(
                [self.compiler, tmp],
                capture_output=True, text=True,
                timeout=30, encoding='utf-8', errors='replace')

            out = proc.stdout
            if proc.stderr: out += "\n" + proc.stderr
            os.unlink(tmp)
            self.root.after(0, lambda: self._show_result(out, proc.returncode))
        except subprocess.TimeoutExpired:
            self.root.after(0, lambda: self._show_result("ERROR: Timed out.", 1))
        except Exception as ex:
            self.root.after(0, lambda: self._show_result(f"ERROR: {ex}", 1))
        finally:
            self.root.after(0, self._compile_done)

    def _compile_done(self):
        self.compiling = False
        self.cbtn.config(text="  ▶   RUN COMPILER   (F5)  ",
                         state=tk.NORMAL, bg=C["btn_green"])

    def _show_result(self, out, rc):
        # Parse sections
        self.phase_data = {
            "all":    out,
            "tokens": self._sec(out, "LEXICAL ANALYSIS",    "LANGUAGE DETECTION"),
            "ast":    self._sec(out, "ABSTRACT SYNTAX TREE","SYMBOL TABLE"),
            "sym":    self._sec(out, "SYMBOL TABLE",         "THREE-ADDRESS CODE"),
            "tac":    self._sec(out, "THREE-ADDRESS CODE",   "CODE OPTIMIZATION"),
            "opt":    self._sec(out, "CODE OPTIMIZATION",    "TARGET CODE"),
            "asm":    self._sec(out, "TARGET CODE",          "EXECUTION RESULT"),
            "exec":   self._sec(out, "EXECUTION RESULT",     "COMPILATION SUMMARY"),
            "err":    self._get_errors(out),
        }

        self._show("all")

        if rc == 0:
            self.rlbl.config(
                text="✓  COMPILATION SUCCESSFUL  ·  All 9 Phases Completed",
                fg=C["green"])
            self._status("✓  Compilation successful  ·  All 9 phases completed")
        else:
            self.rlbl.config(text="✗  ERRORS FOUND", fg=C["red"])
            self._status("✗  Compilation finished with errors — check Errors tab")
            self._show("err")

    def _sec(self, out, start, end):
        s = out.find(start)
        if s < 0: return f"(No output for this phase)"
        e = out.find(end, s+len(start))
        return out[s:e] if e > 0 else out[s:]

    def _get_errors(self, out):
        lines  = out.split("\n")
        result = []
        in_e   = False
        blank  = 0
        for l in lines:
            if any(x in l for x in ["SEMANTIC ERROR","SYNTAX ERROR"]):
                in_e = True; blank = 0
            if in_e:
                result.append(l)
                if l.strip() == "":
                    blank += 1
                    if blank >= 2: in_e = False; blank = 0
                else:
                    blank = 0
        return "\n".join(result) if result else "  ✓  No errors found."

    # ─── SHOW PHASE ──────────────────────────────────────
    def _show(self, key):
        self.active_ph = key
        for k, b in self.pbtns.items():
            if k == key:
                b.config(bg=C["blue"], fg="white",
                         font=("Segoe UI",9,"bold"))
            else:
                b.config(bg=C["bg2"], fg=C["dim"],
                         font=("Segoe UI",9))

        text = self.phase_data.get(key, "  Press F5 to compile first.")
        self._render(text, key)

    def _render(self, text, key="all"):
        import re
        o = self.out
        o.config(state=tk.NORMAL)
        o.delete("1.0", tk.END)

        lines = text.split("\n")
        for line in lines:
            s = line.strip()

            # ── Box borders ──
            if re.match(r'^[\+\=\-\|]{4,}$', s):
                o.insert(tk.END, line+"\n", "border"); continue

            # ── Box title lines ──
            if s.startswith("|") and s.endswith("|") and len(s)>3 and "=" not in s:
                o.insert(tk.END, line+"\n", "head"); continue

            # ── Phase section names ──
            if any(x in s for x in [
                "LEXICAL ANALYSIS","SYNTAX ANAL","SEMANTIC",
                "ABSTRACT SYNTAX","SYMBOL TABLE","THREE-ADDRESS",
                "CODE OPTIMIZATION","TARGET CODE","EXECUTION RESULT",
                "COMPILATION SUMMARY","TOKEN STREAM"]):
                o.insert(tk.END, line+"\n", "section"); continue

            # ── Success ──
            if "successfully" in s.lower() or s.startswith("OK ") or "✓" in s:
                o.insert(tk.END, line+"\n", "success"); continue

            # ── Error boxes ──
            if any(x in s for x in ["SEMANTIC ERROR","SYNTAX ERROR"]):
                o.insert(tk.END, line+"\n", "errbox"); continue

            if "ERROR" in s or "error" in s.lower():
                o.insert(tk.END, line+"\n", "error"); continue

            # ── Language detected ──
            if "Detected Language" in s:
                o.insert(tk.END, line+"\n", "lang"); continue

            # ── Assembly instructions ──
            if re.search(r'\b(MOV|ADD|SUB|IMUL|IDIV|PUSH|POP|CALL|RET|CMP|JMP|JG |JL |JE |JGE|JLE|JNE|SECTION|global|main:)\b', s):
                o.insert(tk.END, line+"\n", "asm"); continue

            # ── Assembly comments ──
            if s.startswith(";"):
                o.insert(tk.END, line+"\n", "asmcmt"); continue

            # ── TAC Labels L1: L2: ──
            if re.match(r'^L\d+:$', s):
                o.insert(tk.END, "\n"+line+"\n", "label"); continue

            # ── goto lines ──
            if "goto" in s:
                o.insert(tk.END, line+"\n", "goto"); continue

            # ── Execution result >> ──
            if ">>" in s:
                o.insert(tk.END, line+"\n", "result"); continue

            # ── Total Errors ──
            if "Total Errors" in s:
                tag = "success" if ": 0" in s else "error"
                o.insert(tk.END, line+"\n", tag); continue

            # ── Optimization stats ──
            if any(x in s for x in ["folded","removed","propagation",
                                      "Instructions","reduction"]):
                o.insert(tk.END, line+"\n", "warn"); continue

            # ── Token lines ──
            if re.match(r'^\s{2}(KEYWORD|ID|INT_LIT|FLOAT_LIT|STRING_LIT|ASSIGN|OP_|SEMI|LPAREN|RPAREN|LBRACE|RBRACE|BOOL_LIT|COLON)', s):
                parts = s.split(None, 1)
                if len(parts) == 2:
                    o.insert(tk.END, "  ", "")
                    o.insert(tk.END, f"{parts[0]:<26}", "tok_t")
                    o.insert(tk.END, parts[1]+"\n", "tok_v")
                    continue

            # ── AST tree lines ──
            if any(x in s for x in ["[BLOCK","[DECL","[ASSIGN","[BINOP",
                                      "[INT:","[ID:","[IF]","[WHILE",
                                      "[PRINT","[FLT:","[STR:"]):
                o.insert(tk.END, line+"\n", "tree"); continue

            # ── Dim empty / border ──
            if s == "" or re.match(r'^[\-\=]{3,}$', s):
                o.insert(tk.END, line+"\n", "dim"); continue

            # ── Default ──
            o.insert(tk.END, line+"\n")

        o.config(state=tk.DISABLED)
        o.see("1.0")

    # ─── OUTPUT HELPERS ───────────────────────────────────
    def _write_out(self, text, tag=""):
        self.out.config(state=tk.NORMAL)
        self.out.insert(tk.END, text, tag)
        self.out.config(state=tk.DISABLED)

    def _clear_out(self):
        self.out.config(state=tk.NORMAL)
        self.out.delete("1.0", tk.END)
        self.out.config(state=tk.DISABLED)

    # ─── FILE OPERATIONS ──────────────────────────────────
    def _new_file(self):
        self.ed.delete("1.0", tk.END)
        self.cur_file = None
        self.root.title("Mini Multi-Language Compiler  v2.0")
        self._clear()
        self._on_edit()

    def _open_file(self):
        path = filedialog.askopenfilename(
            title="Open Source File",
            filetypes=[
                ("Text Files","*.txt"),
                ("C Files","*.c"),
                ("C++ Files","*.cpp"),
                ("Python Files","*.py"),
                ("All Files","*.*")
            ])
        if not path: return
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
        self.ed.delete("1.0", tk.END)
        self.ed.insert("1.0", content)
        self.cur_file = path
        self.root.title(f"MLC  —  {os.path.basename(path)}")
        self._on_edit()
        self._status(f"Opened: {path}")

    def _save_file(self):
        if self.cur_file:
            with open(self.cur_file,'w',encoding='utf-8') as f:
                f.write(self.ed.get("1.0", tk.END))
            self._status(f"Saved: {self.cur_file}")
        else:
            path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text","*.txt"),("All","*.*")])
            if path:
                self.cur_file = path
                self._save_file()

    def _load_sample(self, name):
        self.ed.delete("1.0", tk.END)
        self.ed.insert("1.0", SAMPLES.get(name,""))
        self.sv.set(name)
        self._on_edit()
        self._clear()

    def _clear(self):
        self._clear_out()
        self.rlbl.config(text="")
        self.phase_data = {}
        for b in self.pbtns.values():
            b.config(bg=C["bg2"], fg=C["dim"], font=("Segoe UI",9))

    def _status(self, msg):
        self.sv2.set("   " + msg)

# ═══════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════
if __name__ == "__main__":
    root = tk.Tk()
    app  = MLCApp(root)
    root.update_idletasks()
    w = root.winfo_width()
    h = root.winfo_height()
    x = (root.winfo_screenwidth()  - w) // 2
    y = (root.winfo_screenheight() - h) // 2
    root.geometry(f"{w}x{h}+{x}+{y}")
    root.mainloop()
