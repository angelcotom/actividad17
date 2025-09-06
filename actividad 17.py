import tkinter as tk
from tkinter import messagebox

# Clases POO

class Participante:
    def __init__(self, nombre, institucion):
        self._nombre = nombre
        self._institucion = institucion

    def mostrar_info(self):
        return f"{self._nombre} | {self._institucion}"

class BandaEscolar(Participante):
    categorias_validas = ["Primaria", "Básico", "Diversificado"]
    criterios_validos = ["ritmo", "uniformidad", "coreografía", "alineación", "puntualidad"]

    def __init__(self, nombre, institucion, categoria):
        super().__init__(nombre, institucion)
        self._categoria = None
        self._puntajes = {}
        self.set_categoria(categoria)

    def set_categoria(self, categoria):
        cat_lower = categoria.strip().lower()
        categorias_lower = [c.lower() for c in BandaEscolar.categorias_validas]
        if cat_lower not in categorias_lower:
            raise ValueError(f"Categoría inválida. Debe ser: {', '.join(BandaEscolar.categorias_validas)}")
        indice = categorias_lower.index(cat_lower)
        self._categoria = BandaEscolar.categorias_validas[indice]

    def registrar_puntajes(self, puntajes):
        if not all(c.lower() in [crit.lower() for crit in BandaEscolar.criterios_validos] for c in puntajes.keys()):
            raise ValueError(f"Criterios inválidos. Deben ser: {', '.join(BandaEscolar.criterios_validos)}")
        for valor in puntajes.values():
            if not isinstance(valor, (int, float)) or valor < 0 or valor > 10:
                raise ValueError("Los puntajes deben estar entre 0 y 10")
        self._puntajes = {c.lower(): puntajes[c] for c in puntajes}

    @property
    def total(self):
        return sum(self._puntajes.values()) if self._puntajes else 0

    @property
    def promedio(self):
        return self.total / len(BandaEscolar.criterios_validos) if self._puntajes else 0

    def mostrar_info(self):
        info = super().mostrar_info() + f" | {self._categoria}"
        if self._puntajes:
            info += f" | Puntajes: {self._puntajes} | Total: {self.total}"
        return info

class Concurso:
    def __init__(self, nombre, fecha):
        self.nombre = nombre
        self.fecha = fecha
        self._bandas = []

    def inscribir_banda(self, banda):
        if any(b._nombre.lower() == banda._nombre.lower() for b in self._bandas):
            raise ValueError(f"La banda '{banda._nombre}' ya está inscrita")
        self._bandas.append(banda)

    def registrar_evaluacion(self, nombre_banda, puntajes):
        banda = next((b for b in self._bandas if b._nombre.lower() == nombre_banda.lower()), None)
        if not banda:
            raise ValueError(f"Banda '{nombre_banda}' no encontrada")
        banda.registrar_puntajes(puntajes)

    def listar_bandas(self):
        return self._bandas

    def ranking(self):
        return sorted(self._bandas, key=lambda b: (
            b.total,
            b._puntajes.get("ritmo",0),
            b._puntajes.get("uniformidad",0),
            b._puntajes.get("coreografía",0),
            b._puntajes.get("alineación",0),
            b._puntajes.get("puntualidad",0)
        ), reverse=True)

# Instancia global del concurso
concurso = Concurso("Concurso de Bandas - 14 de Septiembre", "2025-09-14")

# Interfaz gráfica
class ConcursoBandasApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(concurso.nombre)
        self.root.geometry("600x400")

        self.menu()

        tk.Label(
            self.root,
            text=f"{concurso.nombre}\nFecha: {concurso.fecha}",
            font=("Arial", 12, "bold"),
            justify="center"
        ).pack(pady=50)

        self.root.mainloop()

    def menu(self):
        barra = tk.Menu(self.root)
        opciones = tk.Menu(barra, tearoff=0)
        opciones.add_command(label="Inscribir Banda", command=self.inscribir_banda)
        opciones.add_command(label="Registrar Evaluación", command=self.registrar_evaluacion)
        opciones.add_command(label="Listar Bandas", command=self.listar_bandas)
        opciones.add_command(label="Ver Ranking", command=self.ver_ranking)
        opciones.add_separator()
        opciones.add_command(label="Salir", command=self.root.quit)
        barra.add_cascade(label="Opciones", menu=opciones)
        self.root.config(menu=barra)

    def inscribir_banda(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Inscribir Banda")

        tk.Label(ventana, text="Nombre de la Banda:").pack()
        entry_nombre = tk.Entry(ventana)
        entry_nombre.pack()

        tk.Label(ventana, text="Institución:").pack()
        entry_institucion = tk.Entry(ventana)
        entry_institucion.pack()

        tk.Label(ventana, text=f"Categoría ({', '.join(BandaEscolar.categorias_validas)}):").pack()
        entry_categoria = tk.Entry(ventana)
        entry_categoria.pack()

        def guardar():
            nombre = entry_nombre.get().strip()
            institucion = entry_institucion.get().strip()
            categoria = entry_categoria.get().strip()

            if not nombre or not institucion or not categoria:
                messagebox.showerror("Error", "Todos los campos son obligatorios")
                return

            try:
                banda = BandaEscolar(nombre, institucion, categoria)
                concurso.inscribir_banda(banda)
                messagebox.showinfo("Éxito", f"Banda {nombre} inscrita correctamente")
                entry_nombre.delete(0, tk.END)
                entry_institucion.delete(0, tk.END)
                entry_categoria.delete(0, tk.END)
            except ValueError as e:
                messagebox.showerror("Error", str(e))

        tk.Button(ventana, text="Guardar", command=guardar).pack(pady=5)

    def registrar_evaluacion(self):
        if not concurso.listar_bandas():
            messagebox.showwarning("Aviso", "No hay bandas inscritas para evaluar")
            return

        ventana = tk.Toplevel(self.root)
        ventana.title("Registrar Evaluación")

        tk.Label(ventana, text="Selecciona la Banda a Evaluar:").pack()
        lb_bandas = tk.Listbox(ventana)
        for i, banda in enumerate(concurso.listar_bandas()):
            lb_bandas.insert(tk.END, f"{i+1}. {banda._nombre}")
        lb_bandas.pack()

        entradas = {}

        def seleccionar_banda(event):
            seleccion = lb_bandas.curselection()
            if not seleccion:
                return
            for w in ventana.pack_slaves():
                if isinstance(w, tk.Frame):
                    w.destroy()

            frame = tk.Frame(ventana)
            frame.pack(pady=5)
            idx = seleccion[0]
            banda = concurso.listar_bandas()[idx]

            for criterio in BandaEscolar.criterios_validos:
                tk.Label(frame, text=f"{criterio} (0-10):").pack()
                entry = tk.Entry(frame)
                entry.pack()
                entradas[criterio] = entry

            def guardar_puntajes():
                try:
                    puntajes = {}
                    for crit, entry in entradas.items():
                        val = entry.get().strip()
                        if not val.isdigit():
                            raise ValueError(f"Puntaje {crit} debe ser un número entre 0 y 10")
                        val = int(val)
                        if val < 0 or val > 10:
                            raise ValueError(f"Puntaje {crit} debe estar entre 0 y 10")
                        puntajes[crit] = val
                    concurso.registrar_evaluacion(banda._nombre, puntajes)
                    messagebox.showinfo("Éxito", f"Evaluación registrada para {banda._nombre}")
                    ventana.destroy()
                except ValueError as e:
                    messagebox.showerror("Error", str(e))

            tk.Button(frame, text="Guardar Evaluación", command=guardar_puntajes).pack(pady=5)

        lb_bandas.bind("<<ListboxSelect>>", seleccionar_banda)

    def listar_bandas(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Listado de Bandas")
        bandas = concurso.listar_bandas()
        if not bandas:
            tk.Label(ventana, text="No hay bandas inscritas.").pack()
            return
        for b in bandas:
            tk.Label(ventana, text=b.mostrar_info(), anchor="w", justify="left").pack(fill="x", padx=5, pady=2)
            tk.Label(ventana, text="----").pack()

    def ver_ranking(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Ranking Final")
        bandas = concurso.ranking()
        if not bandas:
            tk.Label(ventana, text="No hay bandas inscritas.").pack()
            return
        tk.Label(ventana, text="Ranking Final (Mayor puntaje a menor):", font=("Arial", 12, "bold")).pack(pady=5)
        for i, b in enumerate(bandas, start=1):
            tk.Label(ventana, text=f"{i}. {b.mostrar_info()}", anchor="w", justify="left").pack(fill="x", padx=5, pady=2)
            tk.Label(ventana, text="-----------------------------------------").pack()

if __name__ == "__main__":
    ConcursoBandasApp()

