import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import os
from lector_cfdi import leer_cfdi_xml
from inventario import actualizar_inventario, guardar_inventario, cargar_inventario
from main import mover_a_respaldo  # Reutilizamos tu función

class AppInventario:
    def __init__(self, root):
        self.root = root
        root.title("📦 Sistema de Inventario CFDI - Avanzado")
        root.geometry("900x600")

        # Frame superior con botones y búsqueda
        frame_top = tk.Frame(root)
        frame_top.pack(pady=10, fill=tk.X)

        self.boton_entrada = tk.Button(frame_top, text="📂 Procesar Entradas", command=lambda: self.procesar_facturas("entrada"))
        self.boton_entrada.pack(side=tk.LEFT, padx=5)

        self.boton_salida = tk.Button(frame_top, text="📤 Procesar Salidas", command=lambda: self.procesar_facturas("salida"))
        self.boton_salida.pack(side=tk.LEFT, padx=5)

        tk.Label(frame_top, text="Buscar:").pack(side=tk.LEFT, padx=10)
        self.entry_buscar = tk.Entry(frame_top)
        self.entry_buscar.pack(side=tk.LEFT, padx=5)
        self.entry_buscar.bind("<KeyRelease>", lambda e: self.filtrar_inventario())

        self.boton_editar = tk.Button(frame_top, text="✏️ Editar seleccionado", command=self.editar_entrada)
        self.boton_editar.pack(side=tk.RIGHT, padx=5)

        self.boton_eliminar = tk.Button(frame_top, text="🗑️ Eliminar seleccionado", command=self.eliminar_entrada)
        self.boton_eliminar.pack(side=tk.RIGHT, padx=5)

        # Tabla del inventario
        columnas = ("NoIdentificacion", "Descripcion", "Cantidad", "Unidad", "PrecioUnitario", "Importe")
        self.tree = ttk.Treeview(root, columns=columnas, show="headings", selectmode="browse")
        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130)
        self.tree.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

        # Carga inventario inicial
        self.cargar_inventario_tabla()

    def procesar_facturas(self, tipo):
        carpeta = filedialog.askdirectory(title=f"Selecciona carpeta de facturas de {tipo}")
        if not carpeta:
            return

        procesadas = 0
        for archivo in os.listdir(carpeta):
            if archivo.lower().endswith(".xml"):
                ruta_xml = os.path.join(carpeta, archivo)
                productos, certificado = leer_cfdi_xml(ruta_xml)

                if not productos:
                    continue

                actualizar_inventario(productos, tipo=tipo, certificado=certificado)
                mover_a_respaldo(ruta_xml, tipo)
                procesadas += 1

        messagebox.showinfo("Proceso completo", f"Se procesaron {procesadas} facturas de {tipo}.")
        self.cargar_inventario_tabla()

    def cargar_inventario_tabla(self):
        self.tree.delete(*self.tree.get_children())  # Limpiar tabla
        inventario = cargar_inventario()

        for fila in inventario:
            # fila = [NoIdentificacion, Descripcion, Cantidad, Unidad, PrecioUnitario, Importe]
            # Ajustamos tipos para mostrar
            noid, desc, cant, unidad, punit, importe = fila
            self.tree.insert("", tk.END, values=(noid, desc, cant, unidad, punit, importe))

    def filtrar_inventario(self):
        filtro = self.entry_buscar.get().lower()
        self.tree.delete(*self.tree.get_children())

        inventario = cargar_inventario()
        for fila in inventario:
            noid, desc, cant, unidad, punit, importe = fila
            if filtro in noid.lower() or filtro in desc.lower():
                self.tree.insert("", tk.END, values=(noid, desc, cant, unidad, punit, importe))

    def editar_entrada(self):
        seleccionado = self.tree.selection()
        if not seleccionado:
            messagebox.showwarning("Atención", "Selecciona un producto para editar.")
            return

        item = self.tree.item(seleccionado)
        valores = item["values"]

        # Pedir nuevos valores con diálogo simple
        noid = simpledialog.askstring("Editar NoIdentificacion", "NoIdentificacion:", initialvalue=valores[0])
        if noid is None: return

        desc = simpledialog.askstring("Editar Descripcion", "Descripcion:", initialvalue=valores[1])
        if desc is None: return

        try:
            cant = float(simpledialog.askstring("Editar Cantidad", "Cantidad:", initialvalue=valores[2]))
        except Exception:
            messagebox.showerror("Error", "Cantidad inválida")
            return

        unidad = simpledialog.askstring("Editar Unidad", "Unidad:", initialvalue=valores[3])
        if unidad is None: return

        try:
            punit = float(simpledialog.askstring("Editar Precio Unitario", "Precio Unitario:", initialvalue=valores[4]))
            importe = cant * punit
        except Exception:
            messagebox.showerror("Error", "Precio Unitario inválido")
            return

        # Actualizar tabla en GUI
        self.tree.item(seleccionado, values=(noid, desc, cant, unidad, punit, importe))

        # Actualizar inventario.csv
        inventario = cargar_inventario()
        # Buscar fila a editar por NoIdentificacion y Descripcion
        for i, fila in enumerate(inventario):
            if fila[0] == valores[0] and fila[1] == valores[1]:
                inventario[i] = [noid, desc, cant, unidad, punit, importe]
                break
        else:
            messagebox.showwarning("Aviso", "Producto no encontrado en inventario para actualizar.")
            return

        guardar_inventario(inventario)
        messagebox.showinfo("Éxito", "Producto actualizado correctamente.")

    def eliminar_entrada(self):
        seleccionado = self.tree.selection()
        if not seleccionado:
            messagebox.showwarning("Atención", "Selecciona un producto para eliminar.")
            return

        if not messagebox.askyesno("Confirmar", "¿Seguro que deseas eliminar el producto seleccionado?"):
            return

        item = self.tree.item(seleccionado)
        valores = item["values"]

        inventario = cargar_inventario()
        inventario = [fila for fila in inventario if not (fila[0] == valores[0] and fila[1] == valores[1])]

        guardar_inventario(inventario)
        self.tree.delete(seleccionado)
        messagebox.showinfo("Éxito", "Producto eliminado del inventario.")

if __name__ == "__main__":
    root = tk.Tk()
    app = AppInventario(root)
    root.mainloop()