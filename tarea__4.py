import tkinter as tk
from tkinter import ttk, messagebox
from abc import ABC, abstractmethod
import re
import logging

# Se deben registrar todos los errores y eventos relevantes.
logging.basicConfig(
    filename='registro_eventos.log', 
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

NOMBRE_SISTEMA = "Software FJ - Gestión Integral"

# Excepciones personalizadas 
class SoftwareFJError(Exception): """Clase base para errores del sistema"""
class ClienteError(SoftwareFJError): """Errores en validación de clientes"""
class ReservaError(SoftwareFJError): """Errores en el proceso de reserva"""

# Clase abstracta para entidades generales
class Entidad(ABC):
    contador = 1
    def __init__(self):
        self.id = Entidad.contador
        Entidad.contador += 1

    @abstractmethod
    def mostrar_info(self): pass

# Clase Cliente con encapsulación y validaciones
class Cliente(Entidad):
    def __init__(self, nombre, correo, telefono):
        super().__init__()
        self.nombre = self.validar_nombre(nombre)
        self.correo = self.validar_correo(correo)
        self.telefono = self.validar_telefono(telefono)

    def validar_nombre(self, n):
        if len(n) < 3 or not re.match(r"^[A-Za-z ]+$", n):
            raise ClienteError("Nombre inválido: debe tener al menos 3 letras.")
        return n

    def validar_correo(self, c):
        if not re.match(r"[^@]+@[^@]+\.[^@]+", c): 
            raise ClienteError("El formato del correo electrónico es incorrecto.")
        return c

    def validar_telefono(self, t):
        if not re.match(r"^3\d{9}$", t):
            raise ClienteError("El teléfono debe iniciar con 3 y tener 10 dígitos.")
        return t

    def mostrar_info(self):
        return f"Cliente: {self.nombre} (ID: {self.id})"

# Clase abstracta Servicio y derivadas con polimorfismo
class Servicio(ABC):
    def __init__(self, item, precio_base):
        self.item = item
        self.precio_base = precio_base

    @abstractmethod
    def calcular_costo(self, duracion): 
        """Método abstracto para ser sobrescrito [cite: 24]"""
        pass

class ServicioSala(Servicio):
    def calcular_costo(self, duracion):
        # Polimorfismo: Las salas incluyen un recargo fijo por mantenimiento
        return (self.precio_base * duracion) + 15000

class ServicioEquipo(Servicio):
    def calcular_costo(self, duracion):
        return self.precio_base * duracion

class ServicioAsesoria(Servicio):
    # Método con parámetros opcionales para simular sobrecarga
    def calcular_costo(self, duracion, es_urgente=False):
        total = self.precio_base * duracion
        if duracion > 5: total *= 0.85 # Descuento por volumen
        if es_urgente: total += 20000  # Recargo por urgencia
        return total

# Clase Reserva que integra cliente y servicio
class Reserva_Obj:
    def __init__(self, id_cliente, cliente_nom, servicio_obj, duracion):
        self.id_cliente = id_cliente
        self.cliente = cliente_nom
        self.servicio = servicio_obj
        self.duracion = duracion
        self.costo = servicio_obj.calcular_costo(duracion)
        self.estado = "Pendiente"


# DATOS GLOBALES (Sin bases de datos)

lista_clientes = []
lista_reservas = []

lista_equipos = [{"nombre": "Laptop gamer", "precio": 120000}, {"nombre": "Proyector", "precio": 50000}]
lista_salas = [{"tipo": "Sala ejecutiva", "precio": 50000}, {"tipo": "Sala coworking", "precio": 80000}]
lista_asesorias = [{"area": "Diseño gráfico", "precio": 80000}, {"area": "Marketing digital", "precio": 90000}]

# INTERFAZ GRÁFICA (UI)

root = tk.Tk()
root.title(NOMBRE_SISTEMA)
root.geometry("1350x700")
root.configure(padx=20, pady=20)

# Variables de control
var_id_sel = tk.StringVar(value="-")
var_cliente_sel = tk.StringVar(value="Ninguno")
var_servicio_sel = tk.StringVar(value="Ninguno")
var_precio_base = tk.DoubleVar(value=0.0)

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

# --- 1. REGISTRO ---
frame_c = tk.LabelFrame(root, text=" 1. Registro de Cliente ", padx=15, pady=15)
frame_c.pack(side="left", fill="y", padx=5)

ent_nom = tk.Entry(frame_c, width=35); ent_nom.pack(pady=5)
aplicar_placeholder(ent_nom, "Nombre completo")
ent_mail = tk.Entry(frame_c, width=35); ent_mail.pack(pady=5)
aplicar_placeholder(ent_mail, "Correo electrónico")
ent_tel = tk.Entry(frame_c, width=35); ent_tel.pack(pady=5)
aplicar_placeholder(ent_tel, "Teléfono (3xxxxxxxxx)")

def registrar_cliente():
    try: # Manejo robusto de excepciones 
        nom, mail, tel = ent_nom.get(), ent_mail.get(), ent_tel.get()
        if nom == "Nombre completo": raise ClienteError("Debe completar todos los campos.")

        c = Cliente(nom, mail, tel)
        lista_clientes.append(c)
        tabla_c.insert("", "end", values=(c.id, c.nombre, c.correo, c.telefono))
        messagebox.showinfo("Éxito", "Cliente registrado correctamente.")
    except ClienteError as e:
        logging.error(f"Fallo en registro de cliente: {e}")
        messagebox.showwarning("Error de Validación", str(e))
    except Exception as e:
        logging.critical(f"Error inesperado: {e}")
        messagebox.showerror("Error Crítico", "Consulte el log de errores.")
    finally: # Se ejecuta siempre 
        print("Operación de registro finalizada.")

tk.Button(frame_c, text="Registrar Cliente", bg="#4CAF50", fg="white", command=registrar_cliente).pack(pady=10)

tabla_c = ttk.Treeview(frame_c, columns=("ID","Nombre","Correo","Teléfono"), show="headings", height=12)
for col in ("ID","Nombre","Correo","Teléfono"): 
    tabla_c.heading(col, text=col)
    tabla_c.column(col, width=80)
tabla_c.pack(fill="both", expand=True)

# --- 2. SERVICIOS ---
frame_s = tk.LabelFrame(root, text=" 2. Selección de Servicio ", padx=15, pady=15)
frame_s.pack(side="left", fill="y", padx=5)

combo_tipo = ttk.Combobox(frame_s, values=["Sala","Equipo","Asesoría"], state="readonly")
combo_tipo.pack(pady=10)

tabla_s = ttk.Treeview(frame_s, columns=("Tipo","Item","Precio"), show="headings", height=12)
for col in ("Tipo","Item","Precio"): 
    tabla_s.heading(col, text=col)
    tabla_s.column(col, width=80)
tabla_s.pack(fill="both", expand=True)

def cargar_servicios(event):
    tabla_s.delete(*tabla_s.get_children())
    t = combo_tipo.get()
    if t == "Sala":
        for s in lista_salas: tabla_s.insert("", "end", values=("Sala", s["tipo"], s["precio"]))
    elif t == "Equipo":
        for e in lista_equipos: tabla_s.insert("", "end", values=("Equipo", e["nombre"], e["precio"]))
    else:
        for a in lista_asesorias: tabla_s.insert("", "end", values=("Asesoría", a["area"], a["precio"]))

combo_tipo.bind("<<ComboboxSelected>>", cargar_servicios)

# --- 3. RESERVAS ---
frame_r = tk.LabelFrame(root, text=" 3. Confirmar Reserva ", padx=15, pady=15)
frame_r.pack(side="right", fill="both", expand=True, padx=5)

panel_datos = tk.Frame(frame_r, relief="groove", borderwidth=1, padx=10, pady=10)
panel_datos.pack(fill="x", pady=5)

lbl_id = tk.Label(panel_datos, text="ID Cliente: -"); lbl_id.pack(anchor="w")
lbl_cli = tk.Label(panel_datos, text="Cliente: -"); lbl_cli.pack(anchor="w")
lbl_ser = tk.Label(panel_datos, text="Servicio: -"); lbl_ser.pack(anchor="w")

spn_duracion = tk.Spinbox(frame_r, from_=1, to=100, width=10)
spn_duracion.pack(pady=10)

def seleccionar_cliente(event):
    item = tabla_c.selection()
    if item:
        val = tabla_c.item(item)["values"]
        var_id_sel.set(val[0]); var_cliente_sel.set(val[1])
        lbl_id.config(text=f"ID Cliente: {val[0]}", fg="blue")
        lbl_cli.config(text=f"Cliente: {val[1]}", fg="blue")

def seleccionar_servicio(event):
    item = tabla_s.selection()
    if item:
        val = tabla_s.item(item)["values"]
        var_servicio_sel.set(val[1]); var_precio_base.set(val[2])
        lbl_ser.config(text=f"Servicio: {val[1]} (${val[2]:,.0f})", fg="green")

tabla_c.bind("<<TreeviewSelect>>", seleccionar_cliente)
tabla_s.bind("<<TreeviewSelect>>", seleccionar_servicio)

def crear_reserva():
    try:
        if not tabla_c.selection() or not tabla_s.selection():
            raise ReservaError("Debe seleccionar un cliente y un servicio de las tablas.")
        
        tipo, serv, precio = combo_tipo.get(), var_servicio_sel.get(), var_precio_base.get()
        dur = int(spn_duracion.get())

        # Implementación de polimorfismo según el tipo de servicio
        if tipo == "Sala": obj_s = ServicioSala(serv, precio)
        elif tipo == "Equipo": obj_s = ServicioEquipo(serv, precio)
        else: obj_s = ServicioAsesoria(serv, precio)

        res = Reserva_Obj(var_id_sel.get(), var_cliente_sel.get(), obj_s, dur)
        lista_reservas.append(res)
        tabla_r.insert("", "end", values=(res.id_cliente, res.cliente, res.servicio.item, res.duracion, f"${res.costo:,.0f}", res.estado))
        
    except ReservaError as e:
        logging.warning(f"Intento de reserva fallido: {e}")
        messagebox.showwarning("Atención", str(e))
    except ValueError:
        logging.error("Error de conversión: Duración no válida.")
        messagebox.showerror("Error", "La duración debe ser un número entero.")
    else: # Se ejecuta si no hubo excepciones 
        messagebox.showinfo("Éxito", "Reserva generada con éxito.")

tk.Button(frame_r, text="Generar Reserva", bg="#2196F3", fg="white", font=("Arial", 9, "bold"), command=crear_reserva).pack(pady=10)

def gestionar_estado(nuevo):
    try:
        sel = tabla_r.selection()[0]
        tabla_r.set(sel, "Estado", nuevo)
    except IndexError:
        messagebox.showwarning("Aviso", "Seleccione una reserva en la tabla inferior.")

f_btns = tk.Frame(frame_r)
f_btns.pack(pady=5)
tk.Button(f_btns, text="Confirmar", bg="#4CAF50", fg="white", width=10, command=lambda: gestionar_estado("Confirmada")).pack(side="left", padx=5)
tk.Button(f_btns, text="Cancelar", bg="#F44336", fg="white", width=10, command=lambda: gestionar_estado("Cancelada")).pack(side="left", padx=5)

tabla_r = ttk.Treeview(frame_r, columns=("ID","Cliente","Servicio","Dur","Costo","Estado"), show="headings", height=8)
for col in ("ID","Cliente","Servicio","Dur","Costo","Estado"): 
    tabla_r.heading(col, text=col)
    tabla_r.column(col, width=80)
tabla_r.pack(fill="both", expand=True, pady=10)

root.mainloop()
