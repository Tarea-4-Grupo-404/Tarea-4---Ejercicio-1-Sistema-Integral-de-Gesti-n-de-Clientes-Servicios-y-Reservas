import tkinter as tk
from tkinter import ttk, messagebox
from abc import ABC, abstractmethod
from datetime import datetime
import re

# =========================
# CONFIGURACIÓN Y DATOS
# =========================
NOMBRE_SISTEMA = "Software FJ - Gestión Integral"

# Listas de servicios actualizadas
lista_equipos = [
    {"nombre": "Laptop básica", "precio": 70000},
    {"nombre": "Laptop gamer", "precio": 120000},
    {"nombre": "Proyector", "precio": 50000},
    {"nombre": "Cámara profesional", "precio": 150000},
    {"nombre": "Micrófono profesional", "precio": 40000}
]

lista_salas = [
    {"tipo": "Sala básica", "precio": 20000},
    {"tipo": "Sala ejecutiva", "precio": 50000},
    {"tipo": "Sala coworking", "precio": 80000}
]

lista_asesorias = [
    {"area": "Desarrollo de software", "precio": 100000},
    {"area": "Diseño gráfico", "precio": 80000},
    {"area": "Marketing digital", "precio": 90000},
    {"area": "UX/UI", "precio": 95000},
    {"area": "Arte y diseño", "precio": 85000}
]

lista_clientes = []
lista_reservas = []

# =========================
# LÓGICA (MODELOS)
# =========================
class ClienteError(Exception): pass

class Entidad(ABC):
    contador = 1
    def __init__(self):
        self.id = Entidad.contador
        Entidad.contador += 1

    @abstractmethod
    def mostrar_info(self): pass

class Cliente(Entidad):
    def __init__(self, nombre, correo, telefono):
        super().__init__()
        self.nombre = self.validar_nombre(nombre)
        self.correo = self.validar_correo(correo)
        self.telefono = self.validar_telefono(telefono)

    def validar_nombre(self, n):
        if len(n) < 3 or not re.match(r"^[A-Za-z ]+$", n):
            raise ClienteError("Nombre inválido (mín. 3 letras)")
        return n

    def validar_correo(self, c):
        if "@" not in c: raise ClienteError("Correo electrónico inválido")
        return c

    def validar_telefono(self, t):
        if not re.match(r"^3\d{9}$", t):
            raise ClienteError("Teléfono debe iniciar con 3 y tener 10 dígitos")
        return t

    def mostrar_info(self): pass

class Reserva_Obj:
    def __init__(self, id_cliente, cliente, servicio, duracion, costo):
        self.id_cliente = id_cliente
        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.costo = costo
        self.estado = "Pendiente"

# =========================
# INTERFAZ GRÁFICA (UI)
# =========================
root = tk.Tk()
root.title(NOMBRE_SISTEMA)
root.geometry("1350x700")
root.configure(padx=20, pady=20)

# Variables de control para migración
var_id_sel = tk.StringVar(value="-")
var_cliente_sel = tk.StringVar(value="Ninguno")
var_servicio_sel = tk.StringVar(value="Ninguno")
var_precio_base = tk.DoubleVar(value=0.0)

# Función mejorada de Placeholder
def aplicar_placeholder(entry, text):
    entry.insert(0, text)
    entry.config(foreground="grey")
    def on_in(e):
        if entry.get() == text:
            entry.delete(0, tk.END)
            entry.config(foreground="black")
    def on_out(e):
        if entry.get() == "":
            entry.insert(0, text)
            entry.config(foreground="grey")
    entry.bind("<FocusIn>", on_in)
    entry.bind("<FocusOut>", on_out)

# -------- PASO 1: REGISTRO DE CLIENTE --------
frame_c = tk.LabelFrame(root, text=" 1. Registro de Cliente ", padx=15, pady=15)
frame_c.pack(side="left", fill="y", padx=5)

ent_nom = tk.Entry(frame_c, width=35); ent_nom.pack(pady=5)
aplicar_placeholder(ent_nom, "Nombre completo")

ent_mail = tk.Entry(frame_c, width=35); ent_mail.pack(pady=5)
aplicar_placeholder(ent_mail, "Correo electrónico")

ent_tel = tk.Entry(frame_c, width=35); ent_tel.pack(pady=5)
aplicar_placeholder(ent_tel, "Teléfono (3xxxxxxxxx)")

def registrar_cliente():
    try:
        nom = ent_nom.get()
        mail = ent_mail.get()
        tel = ent_tel.get()
        
        # Validar que no se envíen los placeholders
        if nom == "Nombre completo" or mail == "Correo electrónico" or tel == "Teléfono (3xxxxxxxxx)":
            raise ClienteError("Por favor complete todos los campos")

        c = Cliente(nom, mail, tel)
        lista_clientes.append(c)
        tabla_c.insert("", "end", values=(c.id, c.nombre, c.correo, c.telefono))
        
        # LIMPIEZA DE BARRAS Y REESTABLECER PLACEHOLDERS
        for entry, txt in [(ent_nom, "Nombre completo"), (ent_mail, "Correo electrónico"), (ent_tel, "Teléfono (3xxxxxxxxx)")]:
            entry.delete(0, tk.END)
            entry.insert(0, txt)
            entry.config(foreground="grey")
            
        messagebox.showinfo("Éxito", "Cliente registrado correctamente")
    except Exception as e:
        messagebox.showerror("Error", str(e))

tk.Button(frame_c, text="Registrar Cliente", bg="#4CAF50", fg="white", font=("Arial", 9, "bold"), 
          command=registrar_cliente, height=2).pack(pady=15)

tabla_c = ttk.Treeview(frame_c, columns=("ID","Nombre","Correo","Teléfono"), show="headings", height=15)
for col in ("ID","Nombre","Correo","Teléfono"):
    tabla_c.heading(col, text=col)
    tabla_c.column(col, width=50 if col=="ID" else 100)
tabla_c.pack(fill="both", expand=True)

# -------- PASO 2: SELECCIÓN DE SERVICIO --------
frame_s = tk.LabelFrame(root, text=" 2. Selección de Servicio ", padx=15, pady=15)
frame_s.pack(side="left", fill="y", padx=5)

tk.Label(frame_s, text="Categoría de servicio:").pack()
combo_tipo = ttk.Combobox(frame_s, values=["Sala","Equipo","Asesoría"], state="readonly", width=30)
combo_tipo.pack(pady=10)

tabla_s = ttk.Treeview(frame_s, columns=("Tipo","Item","Precio"), show="headings", height=15)
for col in ("Tipo","Item","Precio"):
    tabla_s.heading(col, text=col)
    tabla_s.column(col, width=100)
tabla_s.pack(fill="both", expand=True)

def cargar_servicios(event):
    tabla_s.delete(*tabla_s.get_children())
    tipo = combo_tipo.get()
    if tipo == "Sala":
        for s in lista_salas: tabla_s.insert("", "end", values=("Sala", s["tipo"], s["precio"]))
    elif tipo == "Equipo":
        for e in lista_equipos: tabla_s.insert("", "end", values=("Equipo", e["nombre"], e["precio"]))
    elif tipo == "Asesoría":
        for a in lista_asesorias: tabla_s.insert("", "end", values=("Asesoría", a["area"], a["precio"]))

combo_tipo.bind("<<ComboboxSelected>>", cargar_servicios)

# -------- PASO 3: CONFIRMAR RESERVA --------
frame_r = tk.LabelFrame(root, text=" 3. Confirmar Reserva ", padx=15, pady=15)
frame_r.pack(side="right", fill="both", expand=True, padx=5)

# Panel de visualización de migración
panel_migra = tk.Frame(frame_r, relief="groove", borderwidth=1, padx=10, pady=10)
panel_migra.pack(fill="x", pady=5)

tk.Label(panel_migra, text="DATOS SELECCIONADOS", font=("Arial", 10, "bold")).pack()
lbl_id = tk.Label(panel_migra, text="ID Cliente: -")
lbl_id.pack(anchor="w")
lbl_cli = tk.Label(panel_migra, text="Cliente: -")
lbl_cli.pack(anchor="w")
lbl_ser = tk.Label(panel_migra, text="Servicio: -")
lbl_ser.pack(anchor="w")

tk.Label(frame_r, text="Indique Duración:").pack(pady=(15,0))
spn_duracion = tk.Spinbox(frame_r, from_=1, to=100, width=15, font=("Arial", 11))
spn_duracion.pack(pady=5)

# Eventos de Selección (Migración en tiempo real)
def seleccionar_cliente(event):
    item = tabla_c.selection()
    if item:
        val = tabla_c.item(item)["values"]
        var_id_sel.set(val[0])
        var_cliente_sel.set(val[1])
        lbl_id.config(text=f"ID Cliente: {val[0]}", fg="blue")
        lbl_cli.config(text=f"Cliente: {val[1]}", fg="blue")

def seleccionar_servicio(event):
    item = tabla_s.selection()
    if item:
        val = tabla_s.item(item)["values"]
        var_servicio_sel.set(val[1])
        var_precio_base.set(val[2])
        lbl_ser.config(text=f"Servicio: {val[1]} (${val[2]:,.0f})", fg="green")
        # Resetear duración a 1
        spn_duracion.delete(0, "end")
        spn_duracion.insert(0, "1")

tabla_c.bind("<<TreeviewSelect>>", seleccionar_cliente)
tabla_s.bind("<<TreeviewSelect>>", seleccionar_servicio)

def crear_reserva():
    try:
        if not tabla_c.selection() or not tabla_s.selection():
            raise Exception("Debe seleccionar un cliente y un servicio de las tablas")
        
        id_c = var_id_sel.get()
        nom_c = var_cliente_sel.get()
        serv = var_servicio_sel.get()
        dur = int(spn_duracion.get())
        precio = var_precio_base.get()
        
        # Cálculo: Precio × Duración
        total = precio * dur
        
        res = Reserva_Obj(id_c, nom_c, serv, dur, total)
        lista_reservas.append(res)
        
        tabla_r.insert("", "end", values=(res.id_cliente, res.cliente, res.servicio, res.duracion, f"${res.costo:,.0f}", res.estado))
        
    except Exception as e:
        messagebox.showerror("Error", str(e))

# Botonera de control
btn_frame = tk.Frame(frame_r)
btn_frame.pack(pady=15)

tk.Button(btn_frame, text="Generar Reserva", bg="#2196F3", fg="white", width=18, font=("Arial", 9, "bold"),
          command=crear_reserva).pack(side="left", padx=5)

def cambiar_estado(nuevo):
    try:
        item = tabla_r.selection()[0]
        tabla_r.set(item, "Estado", nuevo)
    except:
        messagebox.showwarning("Atención", "Seleccione una reserva en la tabla inferior")

tk.Button(btn_frame, text="Confirmar", bg="#4CAF50", fg="white", width=10, command=lambda: cambiar_estado("Confirmada")).pack(side="left", padx=2)
tk.Button(btn_frame, text="Cancelar", bg="#F44336", fg="white", width=10, command=lambda: cambiar_estado("Cancelada")).pack(side="left", padx=2)

# Tabla Final de Reservas
tabla_r = ttk.Treeview(frame_r, columns=("ID","Cliente","Servicio","Duración","Costo","Estado"), show="headings")
for col in ("ID","Cliente","Servicio","Duración","Costo","Estado"):
    tabla_r.heading(col, text=col)
    tabla_r.column(col, width=90)
tabla_r.pack(fill="both", expand=True, pady=10)

root.mainloop()