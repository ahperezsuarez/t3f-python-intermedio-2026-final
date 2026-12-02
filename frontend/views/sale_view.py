import customtkinter as ctk
from tkinter import messagebox
from frontend.services.sale_service import SaleService
from frontend.services.customer_service import CustomerService
from frontend.services.product_service import ProductService
from frontend.config import COLORS

class SaleView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        self.cart_items = []
        self.customers_list = []
        self.products_list = []

        self.selected_customer_id = None
        self.selected_product = None

        # Columna Izquierda: Generar Venta
        self.checkout_frame = ctk.CTkFrame(self, corner_radius=10)
        self.checkout_frame.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

        ctk.CTkLabel(self.checkout_frame, text="Nueva Venta", font=ctk.CTkFont(size=18, weight="bold")).pack(padx=20, pady=(15, 10))

        # Clientes (Búsqueda interactiva)
        customer_input_frame = ctk.CTkFrame(self.checkout_frame, fg_color="transparent")
        customer_input_frame.pack(padx=20, pady=5, fill="x")
        customer_input_frame.grid_columnconfigure(0, weight=1)

        self.txt_customers = ctk.CTkEntry(customer_input_frame, placeholder_text="Email del cliente...")
        self.txt_customers.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        self.txt_customers.bind("<Return>", lambda event: self.search_customers())

        btn_search_customer = ctk.CTkButton(customer_input_frame, text="Buscar", width=80, command=self.search_customers, fg_color=COLORS.get("info", "#1f6aa5"))
        btn_search_customer.grid(row=0, column=1, sticky="nsew")
        
        customers_container = ctk.CTkFrame(self.checkout_frame, height=65, fg_color="transparent")
        customers_container.pack(padx=20, pady=(0, 5), fill="x")
        customers_container.pack_propagate(False)

        self.scroll_customers = ctk.CTkScrollableFrame(customers_container, fg_color="transparent")
        self.scroll_customers.pack(fill="both", expand=True)

        # Productos (Búsqueda interactiva con botón y Enter)
        product_input_frame = ctk.CTkFrame(self.checkout_frame, fg_color="transparent")
        product_input_frame.pack(padx=20, pady=(5, 5), fill="x")
        product_input_frame.grid_columnconfigure(0, weight=1)

        self.txt_products = ctk.CTkEntry(product_input_frame, placeholder_text="Buscar producto...")
        self.txt_products.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        self.txt_products.bind("<Return>", lambda event: self.filter_products())

        btn_search_product = ctk.CTkButton(product_input_frame, text="Buscar", width=80, command=self.filter_products, fg_color=COLORS.get("info", "#1f6aa5"))
        btn_search_product.grid(row=0, column=1, sticky="nsew")
        
        products_container = ctk.CTkFrame(self.checkout_frame, height=95, fg_color="transparent")
        products_container.pack(padx=20, pady=(0, 5), fill="x")
        products_container.pack_propagate(False)

        self.scroll_products = ctk.CTkScrollableFrame(products_container, fg_color="transparent")
        self.scroll_products.pack(fill="both", expand=True)

        # Cantidad
        self.txt_qty = ctk.CTkEntry(self.checkout_frame, placeholder_text="Cantidad")
        self.txt_qty.pack(padx=20, pady=5, fill="x")

        btn_add = ctk.CTkButton(self.checkout_frame, text="Agregar al Carrito", command=self.add_to_cart, fg_color=COLORS["info"])
        btn_add.pack(padx=20, pady=5, fill="x")

        self.cart_box = ctk.CTkTextbox(self.checkout_frame, height=90)
        self.cart_box.pack(padx=20, pady=5, fill="x")

        self.lbl_total = ctk.CTkLabel(self.checkout_frame, text="Total: $0.00", font=ctk.CTkFont(size=15, weight="bold"))
        self.lbl_total.pack(padx=20, pady=5)

        btn_process = ctk.CTkButton(self.checkout_frame, text="Confirmar Venta", command=self.process_sale, fg_color=COLORS["success"])
        btn_process.pack(padx=20, pady=(5, 15), fill="x")

        self.history_frame = ctk.CTkFrame(self, corner_radius=10)
        self.history_frame.grid(row=0, column=1, padx=(0, 15), pady=15, sticky="nsew")

        ctk.CTkLabel(self.history_frame, text="Registro de Ventas", font=ctk.CTkFont(size=20, weight="bold")).pack(anchor="w", padx=15, pady=15)
        self.scroll = ctk.CTkScrollableFrame(self.history_frame)
        self.scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.load_data()
        self.load_sales_history()

    def load_data(self):
        customers, _ = CustomerService.get_all()
        self.customers_list = customers if customers else []

        prods, _ = ProductService.get_all()
        self.products_list = prods if prods else []

    def search_customers(self):
        for w in self.scroll_customers.winfo_children():
            w.destroy()

        query = self.txt_customers.get().strip().lower()
        if not query:
            self.selected_customer_id = None
            messagebox.showwarning("Atención", "Ingrese un email para buscar")
            return

        filtered = [
            c for c in self.customers_list
            if query in str(c.get('email', '')).lower()
            or query in str(c.get('name', '')).lower()
            or query in str(c.get('id', ''))
        ]
        
        if not filtered:
            messagebox.showinfo("Sin resultados", "No se encontraron clientes con ese criterio.")
            return

        exact_match = next((c for c in filtered if query == str(c.get('email', '')).lower() or query == str(c.get('name', '')).lower()), None)
        
        if exact_match or len(filtered) == 1:
            customer_to_select = exact_match if exact_match else filtered[0]
            self.select_customer(customer_to_select)
            for c in filtered:
                email_display = c.get('email', 'Sin email')
                btn = ctk.CTkButton(
                    self.scroll_customers,
                    text=f"#{c['id']} - {c['name']} ({email_display})", 
                    anchor="w",
                    fg_color="transparent" if c['id'] != self.selected_customer_id else COLORS.get("info", "#1f6aa5"), 
                    text_color=COLORS.get("text", "white"),
                    command=lambda cust=c: self.select_customer(cust)
                )
                btn.pack(fill="x", pady=1)
            return

        for c in filtered:
            email_display = c.get('email', 'Sin email')
            btn = ctk.CTkButton(
                self.scroll_customers,
                text=f"#{c['id']} - {c['name']} ({email_display})",
                anchor="w",
                fg_color="transparent",
                text_color=COLORS.get("text", "white"),
                command=lambda cust=c: self.select_customer(cust)
            )
            btn.pack(fill="x", pady=1)

    def select_customer(self, customer):
        self.selected_customer_id = customer['id']
        self.txt_customers.delete(0, "end")
        self.txt_customers.insert(0, customer['name'])

    def filter_products(self, event=None):
        for w in self.scroll_products.winfo_children():
            w.destroy()

        query = self.txt_products.get().strip().lower()
        if not query:
            self.selected_product = None
            messagebox.showwarning("Atención", "Ingrese un producto para buscar")
            return

        filtered = [p for p in self.products_list if query in p['name'].lower()]

        if not filtered:
            messagebox.showinfo("Sin resultados", "No se encontraron productos con ese criterio.")
            return

        exact_match = next((p for p in filtered if query == p['name'].lower()), None)
        
        if exact_match or len(filtered) == 1:
            prod_to_select = exact_match if exact_match else filtered[0]
            self.selected_product = prod_to_select 

        for p in filtered:
            is_selected = self.selected_product and p['id'] == self.selected_product['id']
            btn = ctk.CTkButton(
                self.scroll_products,
                text=f"#{p['id']} Nombre: {p['name']} (${p['price']}) Stock: {p['stock']}",
                anchor="w", 
                fg_color=COLORS.get("info", "#1f6aa5") if is_selected else "transparent", 
                text_color=COLORS.get("text", "white"),
                command=lambda prod=p: self.select_product(prod)
            )
            btn.pack(fill="x", pady=1)

    def select_product(self, product):
        self.selected_product = product
        self.txt_products.delete(0, "end")
        self.txt_products.insert(0, product['name'])
        
        # Refrescamos visualmente el contenedor para marcar el botón seleccionado
        self.filter_products()

    def add_to_cart(self):
        qty_str = self.txt_qty.get().strip()

        if not self.selected_product or not qty_str.isdigit():
            messagebox.showwarning("Atención", "Seleccioná un producto de la lista y una cantidad válida")
            return

        qty = int(qty_str)
        if qty <= 0:
            return

        subtotal = self.selected_product["price"] * qty
        self.cart_items.append({
            "product_id": self.selected_product["id"], 
            "name": self.selected_product["name"], 
            "quantity": qty, 
            "price": self.selected_product["price"], 
            "subtotal": subtotal
        })

        self.update_cart_display()
        self.txt_qty.delete(0, "end")
        self.txt_products.delete(0, "end")
        self.selected_product = None

    def update_cart_display(self):
        self.cart_box.delete("1.0", "end")
        total = 0.0
        for item in self.cart_items:
            self.cart_box.insert("end", f"{item['name']} x{item['quantity']} = ${item['subtotal']:.2f}\n")
            total += item["subtotal"]
        self.lbl_total.configure(text=f"Total: ${total:.2f}")

    def process_sale(self):
        if not self.selected_customer_id or not self.cart_items:
            messagebox.showwarning("Atención", "Debe seleccionar un cliente de la lista y tener productos en el carrito")
            return

        items_payload = [{"product_id": i["product_id"], "quantity": i["quantity"]} for i in self.cart_items]

        ok, err = SaleService.create_sale(self.selected_customer_id, items_payload)
        if not ok:
            messagebox.showerror("Error", err)
            return

        messagebox.showinfo("Éxito", "Venta procesada con éxito")
        self.cart_items.clear()
        self.selected_customer_id = None
        self.txt_customers.delete(0, "end")
        self.txt_products.delete(0, "end")

        for w in self.scroll_customers.winfo_children():
            w.destroy()
        for w in self.scroll_products.winfo_children():
            w.destroy()

        self.update_cart_display()
        self.load_data()
        self.load_sales_history()

    def load_sales_history(self):
        for w in self.scroll.winfo_children():
            w.destroy()

        sales, _ = SaleService.get_all()
        if not sales:
            return

        for s in sales:
            card = ctk.CTkFrame(self.scroll, corner_radius=8, fg_color=COLORS["bg_card"])
            card.pack(fill="x", padx=5, pady=5)

            ctk.CTkLabel(card, text=f"Venta #{s['id']} | Cliente: {s['customer_name']} | Fecha: {s['date']} | Total: ${s['total']:.2f}", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=10, pady=(8, 4))

            details_text = " | ".join([f"{item['product_name']} (x{item['quantity']} a ${item['unit_price']:.2f})" for item in s["items"]])
            ctk.CTkLabel(card, text=f"Detalle: {details_text}", text_color=COLORS["muted_text"], font=ctk.CTkFont(size=12)).pack(anchor="w", padx=10, pady=(0, 8))

    def refresh(self):
        self.load_data()
        self.load_sales_history()