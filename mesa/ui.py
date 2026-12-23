import json
import tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
from .core import CAT, TEMPLATES, normalize, read_document, mask, prompt

DECISIONS = ["Pendiente de revisar", "Usar la respuesta", "Pedir correcciones", "Descartar la respuesta"]


def text(box):
    return box.get("1.0", "end-1c")


def put(box, value):
    state = box["state"]
    box.configure(state="normal")
    box.delete("1.0", "end")
    box.insert("1.0", value)
    box.configure(state=state)


def line(parent, side="top"):
    frame = ttk.Frame(parent)
    frame.pack(fill="x", side=side, pady=4)
    return frame


def label(parent, title):
    ttk.Label(parent, text=title).pack(side="left", padx=5)


def button(parent, title, action):
    ttk.Button(parent, text=title, command=action).pack(side="left", padx=3)


def combo(parent, choices, editable=False, width=23):
    box = ttk.Combobox(parent, values=choices, width=width, state="normal" if editable else "readonly")
    box.current(0)
    box.pack(side="left", padx=4)
    return box


def area(parent, height=3, readonly=False):
    return ScrolledText(parent, wrap="word", height=height, width=12, font="TkDefaultFont",
                        relief="flat", padx=8, pady=6, fg="#183450", bg="white", undo=not readonly,
                        state="disabled" if readonly else "normal")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mesa de prompts 0.7")
        self.geometry(f"{min(1220,self.winfo_screenwidth()-50)}x{min(810,self.winfo_screenheight()-90)}")
        self.minsize(940, 620)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background="#edf3f8", foreground="#193654")
        style.configure("TButton", background="#126c70", foreground="white", padding=6, borderwidth=0)
        style.map("TButton", background=[("active", "#17445a")])
        style.configure("TNotebook.Tab", padding=(18, 9))
        style.map("TNotebook.Tab", background=[("selected", "#183450")], foreground=[("selected", "white")])
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True)
        self.editor = self.page("Preparar mi prompt")
        self.docs = self.page("Consultar documentos")
        self.review = self.page("Revisar la respuesta")
        self.build_editor()
        self.build_docs()
        self.build_review()
        self.load_template()
        self.protocol("WM_DELETE_WINDOW", self.close_app)
        self.after(150, self.refresh)

    def page(self, name):
        page = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(page, text=name)
        return page

    def build_editor(self):
        top = line(self.editor)
        label(top, "Tarea")
        self.kind = combo(top, list(TEMPLATES), width=29)
        self.kind.bind("<<ComboboxSelected>>", self.load_template)
        label(top, "Rol")
        self.role = combo(top, CAT["roles"], True)
        self.outline = tk.BooleanVar()
        ttk.Checkbutton(top, text="Pedir esquema previo", variable=self.outline).pack(side="left", padx=8)
        bar = line(self.editor, "bottom")
        button(bar, "Nuevo", self.reset)
        button(bar, "Abrir borrador", self.open_draft)
        button(bar, "Guardar borrador", self.save_draft)
        button(bar, "Copiar prompt", self.copy)
        self.status = ttk.Label(bar)
        self.status.pack(side="left", padx=6)
        grid = ttk.Frame(self.editor)
        grid.pack(fill="both", expand=True)
        for col, weight in enumerate((0, 5, 5)):
            grid.columnconfigure(col, weight=weight)
        self.fields = [None]*7
        self.tips = []
        for row, index in enumerate((0, 1, 2, 3, 4, 6, 5)):
            grid.rowconfigure(row, weight=1, uniform="fields")
            left = ttk.Frame(grid, width=250)
            left.grid(row=row, column=0, sticky="ew")
            ttk.Label(left, text=CAT["questions"][row], wraplength=245, font="TkHeadingFont").pack(anchor="w")
            tip = ttk.Label(left, wraplength=245, foreground="#406687")
            tip.pack(anchor="w")
            self.tips.append(tip)
            card = ttk.Frame(grid)
            card.grid(row=row, column=1, sticky="nsew", padx=8, pady=3)
            if index == 2:
                button(card, "‹", lambda: self.tone(-1))
                ttk.Button(card, text="›", width=3, command=lambda: self.tone(1)).pack(side="right")
            self.fields[index] = area(card, 1)
            self.fields[index].pack(fill="both", expand=True)
        self.preview = area(grid, readonly=True)
        self.preview.grid(row=0, column=2, rowspan=7, sticky="nsew", pady=3)

    def tone(self, step):
        tones = CAT["tones"]
        current = text(self.fields[2])
        index = tones.index(current) if current in tones else (-1 if step > 0 else 0)
        put(self.fields[2], tones[(index+step) % len(tones)])

    def build_docs(self):
        bar = line(self.docs)
        button(bar, "Pegar correo", lambda: self.replace(self.clipboard_get()))
        button(bar, "Abrir DOCX, PDF o TXT", self.import_file)
        button(bar, "Ocultar correos, RUT y móviles", lambda: put(self.source, mask(text(self.source))))
        button(bar, "Limpiar", lambda: self.replace(""))
        row = line(self.docs)
        label(row, "Acción")
        self.operation = combo(row, CAT["operations"], width=27)
        self.operation.bind("<<ComboboxSelected>>", lambda e: self.detail.delete(0, "end"))
        label(row, "Rol")
        self.specialty = combo(row, CAT["roles"], True, 21)
        label(row, "Tono")
        self.voice = combo(row, CAT["tones"], True, 22)
        row = line(self.docs)
        label(row, "Instrucción adicional, consulta o idioma de destino")
        self.detail = ttk.Entry(row)
        self.detail.pack(fill="x", expand=True)
        bottom = line(self.docs, "bottom")
        button(bottom, "Copiar prompt", self.copy)
        button(bottom, "Guardar como TXT", self.save_query)
        self.count = ttk.Label(bottom)
        self.count.pack(side="left", padx=8)
        self.source, self.result = area(self.docs), area(self.docs, readonly=True)
        for box, title in [(self.source, "Documento editable"), (self.result, "Prompt para la IA")]:
            frame = ttk.LabelFrame(self.docs, text=title)
            frame.pack(side="left", expand=True, fill="both", padx=4)
            box.pack(in_=frame, fill="both", expand=True)

    def replace(self, value):
        if not text(self.source) or messagebox.askyesno("Consulta", "¿Reemplazar el documento actual?"):
            put(self.source, value)

    def import_file(self):
        file = filedialog.askopenfilename(filetypes=[("Documentos", "*.pdf *.docx *.txt")])
        if file:
            self.replace(read_document(Path(file)))

    def query(self):
        i = self.operation.current()
        extra = self.detail.get().strip()
        source = text(self.source)
        info = f"{len(source.split())} palabras · {len(source)} caracteres"
        if len(source) > 15000:
            info += " · Comprueba el límite de tu chat"
        if i >= 13 and not extra:
            self.count.config(text="Indica el idioma de destino." if i == 13 else "Escribe tu consulta.")
            return ""
        self.count.config(text=info)
        if not source.strip():
            return ""
        return prompt([CAT["requests"][i]+" "+extra, "", self.voice.get(), "", "", "", source],
                      self.specialty.get())

    def build_review(self):
        label(line(self.review), "Pega la respuesta de la IA y contrasta los datos con tus fuentes.")
        self.answer = area(self.review)
        self.answer.pack(fill="both", expand=True)
        self.checks = []
        for issue in CAT["problems"]:
            flag = tk.BooleanVar()
            self.checks.append(flag)
            ttk.Checkbutton(self.review, text=issue, variable=flag).pack(anchor="w", pady=2)
        row = line(self.review)
        label(row, "Decisión")
        self.decision = combo(row, DECISIONS)
        label(row, "Explica el motivo en la casilla inferior.")
        self.reason = area(self.review)
        self.reason.pack(fill="both", expand=True)
        bar = line(self.review)
        button(bar, "Añadir ajustes al prompt", self.adjust)
        button(bar, "Guardar borrador", self.save_draft)
        button(bar, "Volver al prompt", lambda: self.tabs.select(0))

    def adjust(self):
        for flag, correction in zip(self.checks, CAT["corrections"]):
            if flag.get() and correction not in text(self.fields[5]):
                self.fields[5].insert("end", "\n"+correction)
        self.tabs.select(0)

    def snapshot(self):
        flags = "".join(str(int(v.get())) for v in self.checks)
        return [text(b) for b in self.fields] + [self.active, self.role.get(), str(int(self.outline.get())),
                text(self.answer), flags, self.decision.get(), text(self.reason)]

    def restore(self, data):
        values = normalize(data)
        self.active = values[7] if values[7] in TEMPLATES else next(iter(TEMPLATES))
        self.kind.set(self.active)
        for box, value in zip(self.fields, values):
            put(box, value)
        for tip, value in zip(self.tips, TEMPLATES[self.active]["examples"]):
            tip.config(text="Ej. "+value)
        self.role.set(values[8])
        self.outline.set(values[9]=="1")
        put(self.answer, values[10])
        for i, flag in enumerate(self.checks):
            flag.set(values[11][i:i+1]=="1")
        self.decision.set(values[12])
        put(self.reason, values[13])
        self.saved = self.snapshot()
        self.status.config(text="Edita las sugerencias y sustituye los corchetes.")

    def leave(self):
        return self.saved == self.snapshot() or messagebox.askyesno("Borrador", "¿Descartar los cambios sin guardar?")

    def load_template(self, event=None):
        if event and not self.leave():
            self.kind.set(self.active)
            return
        name = self.kind.get()
        self.restore(TEMPLATES[name]["values"]+[name, self.role.get()])

    def reset(self):
        if self.leave():
            self.kind.current(0)
            self.role.current(0)
            self.load_template()

    def open_draft(self):
        path = filedialog.askopenfilename(filetypes=[("Borrador", "*.json")])
        if path:
            data = normalize(json.loads(Path(path).read_text("utf-8-sig")))
            if self.leave():
                self.restore(data)

    def save_draft(self):
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("Borrador", "*.json")])
        if path:
            data = self.snapshot()
            Path(path).write_text(json.dumps(data, ensure_ascii=False), "utf8")
            self.saved = data
            self.status.config(text="Borrador guardado.")

    def save_query(self):
        value = self.query()
        if not value:
            raise ValueError("Completa el documento y la consulta.")
        path = filedialog.asksaveasfilename(defaultextension=".txt")
        if path:
            Path(path).write_text(value, "utf8")

    def current(self):
        return prompt(self.snapshot()[:7], self.role.get(), self.outline.get())

    def refresh(self):
        if self.tabs.index("current") == 1:
            box, value = self.result, self.query()
        else:
            box, value = self.preview, self.current()
        if text(box) != value:
            put(box, value)
        self.after(300, self.refresh)

    def copy(self):
        docs = self.tabs.index("current") == 1
        value = self.query() if docs else self.current()
        if not value:
            raise ValueError("Completa la tarea o la consulta antes de copiar.")
        self.clipboard_clear()
        self.clipboard_append(value)
        if not docs:
            self.status.config(text="Prompt copiado.")
        else:
            messagebox.showinfo("Consulta", "Prompt copiado.")

    def close_app(self):
        if self.leave() and (not text(self.source) or messagebox.askyesno("Consulta", "¿Cerrar la consulta temporal?")):
            self.destroy()

    def report_callback_exception(self, kind, error, trace):
        messagebox.showerror("No se pudo completar la operación", str(error))
