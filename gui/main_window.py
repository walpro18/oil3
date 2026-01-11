# -*- coding: utf-8 -*-
"""
النافذة الرئيسية للتطبيق
"""

import tkinter as tk
from tkinter import ttk, messagebox
from gui.order_form import OrderForm
from gui.storage_view import StorageView
from gui.print_view import PrintView
from models.order import Order

class MainWindow:
    """فئة النافذة الرئيسية"""
    
    def __init__(self, root, db_service):
        self.root = root
        self.db_service = db_service
        self.current_frame = None
        
        self.setup_ui()
        self.show_dashboard()
    
    def setup_ui(self):
        """إعداد واجهة المستخدم"""
        # إنشاء شريط القوائم
        self.create_menu_bar()
        
        # إنشاء الشريط الجانبي
        self.create_sidebar()
        
        # منطقة المحتوى الرئيسية
        self.content_frame = tk.Frame(self.root, bg="#ffffff", relief=tk.RAISED, bd=1)
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def create_menu_bar(self):
        """إنشاء شريط القوائم"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # قائمة الملف
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="الملف", menu=file_menu)
        file_menu.add_command(label="اللوحة الرئيسية", command=self.show_dashboard)
        file_menu.add_separator()
        file_menu.add_command(label="خروج", command=self.root.quit)
        
        # قائمة الإدارة
        manage_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="الإدارة", menu=manage_menu)
        manage_menu.add_command(label="إدارة الزبائن", command=self.manage_customers)
        manage_menu.add_command(label="إعدادات المخزن", command=self.manage_storage_settings)
        
        # قائمة التقارير
        report_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="التقارير", menu=report_menu)
        report_menu.add_command(label="تقرير المخزن", command=self.show_storage_report)
        report_menu.add_command(label="تقرير الطلبات", command=self.show_orders_report)
    
    def create_sidebar(self):
        """إنشاء الشريط الجانبي"""
        sidebar = tk.Frame(self.root, bg="#2c3e50", width=250)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        sidebar.pack_propagate(False)
        
        # عنوان الشريط الجانبي
        title_label = tk.Label(sidebar, text="معصرة الزيتون", 
                              font=("Arial", 16, "bold"), 
                              bg="#2c3e50", fg="white", pady=20)
        title_label.pack(fill=tk.X)
        
        # الأزرار الرئيسية
        buttons = [
            ("🏠 اللوحة الرئيسية", self.show_dashboard),
            ("➕ طلب جديد", self.create_new_order),
            ("📋 إدارة الطلبات", self.manage_orders),
            ("📦 عرض المخزن", self.view_storage),
            ("🖨️ طباعة الطلبات", self.print_orders),
            ("📊 التقارير", self.show_reports),
            ("⚙️ الإعدادات", self.show_settings),
            ("❌ خروج", self.root.quit)
        ]
        
        for text, command in buttons:
            btn = tk.Button(sidebar, text=text, font=("Arial", 12),
                          bg="#34495e", fg="white", relief=tk.FLAT,
                          padx=20, pady=15, anchor=tk.W,
                          command=command)
            btn.pack(fill=tk.X, padx=10, pady=5)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#4a6583"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#34495e"))
    
    def clear_content_frame(self):
        """مسح إطار المحتوى"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def show_dashboard(self):
        """عرض اللوحة الرئيسية"""
        self.clear_content_frame()
        
        # عنوان الصفحة
        title_label = tk.Label(self.content_frame, text="اللوحة الرئيسية", 
                              font=("Arial", 20, "bold"), 
                              bg="white", fg="#2c3e50")
        title_label.pack(pady=20)
        
        # بطاقات الإحصائيات
        stats_frame = tk.Frame(self.content_frame, bg="white")
        stats_frame.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
        
        # الحصول على الإحصائيات
        orders = self.db_service.get_orders()
        customers = self.db_service.get_customers()
        storage_settings = self.db_service.get_storage_settings()
        
        total_orders = len(orders)
        total_customers = len(customers)
        active_orders = len([o for o in orders if o['status'] == 'قابل للزيادة'])
        storage_capacity = storage_settings['storage_width'] * storage_settings['storage_height']
        
        stats_data = [
            ("إجمالي الطلبات", total_orders, "#3498db"),
            ("إجمالي الزبائن", total_customers, "#2ecc71"),
            ("طلبات قابلة للزيادة", active_orders, "#e74c3c"),
            ("سعة المخزن", storage_capacity, "#f39c12")
        ]
        
        for i, (title, value, color) in enumerate(stats_data):
            card = tk.Frame(stats_frame, bg=color, relief=tk.RAISED, bd=2)
            card.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="nsew")
            
            tk.Label(card, text=title, font=("Arial", 12, "bold"), 
                    bg=color, fg="white", pady=10).pack()
            tk.Label(card, text=str(value), font=("Arial", 24, "bold"), 
                    bg=color, fg="white", pady=10).pack()
            
            stats_frame.grid_columnconfigure(i%2, weight=1)
            stats_frame.grid_rowconfigure(i//2, weight=1)
        
        # الطلبات الحديثة
        recent_frame = tk.LabelFrame(self.content_frame, text="الطلبات الحديثة", 
                                    font=("Arial", 14, "bold"), bg="white", pady=10)
        recent_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ("رقم الطلب", "اسم الزبون", "الحالة", "تاريخ الإنشاء")
        tree = ttk.Treeview(recent_frame, columns=columns, show="headings", height=8)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # إضافة بيانات الطلبات
        for order in orders[:10]:  # عرض آخر 10 طلبات
            tree.insert("", tk.END, values=(
                order['order_number'],
                order['customer_name'],
                order['status'],
                order['created_at']
            ))
        
        scrollbar = ttk.Scrollbar(recent_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_new_order(self):
        """إنشاء طلب جديد"""
        self.clear_content_frame()
        OrderForm(self.content_frame, self.db_service)
    
    def manage_orders(self):
        """إدارة الطلبات"""
        self.clear_content_frame()
        
        # عنوان الصفحة
        title_label = tk.Label(self.content_frame, text="إدارة الطلبات", 
                              font=("Arial", 20, "bold"), 
                              bg="white", fg="#2c3e50")
        title_label.pack(pady=20)
        
        # أزرار التحكم
        control_frame = tk.Frame(self.content_frame, bg="white")
        control_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(control_frame, text="إضافة طلب جديد", font=("Arial", 12),
                 bg="#2ecc71", fg="white", relief=tk.RAISED, padx=20,
                 command=self.create_new_order).pack(side=tk.RIGHT, padx=5)
        
        tk.Button(control_frame, text="تحديث القائمة", font=("Arial", 12),
                 bg="#3498db", fg="white", relief=tk.RAISED, padx=20,
                 command=self.refresh_orders_table).pack(side=tk.RIGHT, padx=5)
        
        # جدول الطلبات
        table_frame = tk.Frame(self.content_frame, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ("رقم الطلب", "اسم الزبون", "الحالة", "تاريخ الإنشاء", "الإجراءات")
        self.orders_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.orders_tree.heading(col, text=col)
            if col == "الإجراءات":
                self.orders_tree.column(col, width=200)
            else:
                self.orders_tree.column(col, width=150)
        
        # إضافة بيانات الطلبات
        self.refresh_orders_table()
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.orders_tree.yview)
        self.orders_tree.configure(yscrollcommand=scrollbar.set)
        
        self.orders_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # ربط حدث النقر المزدوج
        self.orders_tree.bind("<Double-1>", self.on_order_double_click)
    
    def refresh_orders_table(self):
        """تحديث جدول الطلبات"""
        # مسح البيانات القديمة
        for item in self.orders_tree.get_children():
            self.orders_tree.delete(item)
        
        # الحصول على الطلبات
        orders = self.db_service.get_orders()
        
        # إضافة البيانات الجديدة
        for order in orders:
            self.orders_tree.insert("", tk.END, values=(
                order['order_number'],
                order['customer_name'],
                order['status'],
                order['created_at'],
                "عرض/تعديل"
            ), tags=(order['order_number'],))
    
    def on_order_double_click(self, event):
        """حدث النقر المزدوج على الطلب"""
        item = self.orders_tree.selection()[0]
        order_number = self.orders_tree.item(item)['tags'][0]
        self.view_order_details(order_number)
    
    def view_order_details(self, order_number):
        """عرض تفاصيل الطلب"""
        self.clear_content_frame()
        
        # الحصول على بيانات الطلب
        order_data = self.db_service.get_order_by_number(order_number)
        if not order_data:
            messagebox.showerror("خطأ", "الطلب غير موجود")
            self.manage_orders()
            return
        
        order = Order.from_dict(order_data)
        bags = self.db_service.get_bags_by_order(order.id)
        
        # عنوان الصفحة
        title_frame = tk.Frame(self.content_frame, bg="white")
        title_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(title_frame, text=f"تفاصيل الطلب: {order.order_number}", 
                font=("Arial", 18, "bold"), bg="white", fg="#2c3e50").pack(side=tk.LEFT)
        
        tk.Button(title_frame, text="رجوع", font=("Arial", 12),
                 bg="#95a5a6", fg="white", relief=tk.RAISED, padx=20,
                 command=self.manage_orders).pack(side=tk.RIGHT, padx=5)
        
        # معلومات الطلب
        info_frame = tk.LabelFrame(self.content_frame, text="معلومات الطلب", 
                                  font=("Arial", 14, "bold"), bg="white", pady=10)
        info_frame.pack(fill=tk.X, padx=20, pady=10)
        
        info_text = f"""
        اسم الزبون: {order.customer_name}
        رقم الطلب: {order.order_number}
        حالة الطلب: {order.status}
        تاريخ الإنشاء: {order.created_at}
        آخر تحديث: {order.updated_at}
        إجمالي الأكياس: {self.db_service.get_total_bags_by_order(order.id)}
        """
        
        tk.Label(info_frame, text=info_text, font=("Arial", 12), 
                bg="white", justify=tk.LEFT).pack(padx=20, pady=10)
        
        # أزرار التحكم
        control_frame = tk.Frame(self.content_frame, bg="white")
        control_frame.pack(fill=tk.X, padx=20, pady=10)
        
        if order.status == 'قابل للزيادة':
            tk.Button(control_frame, text="إضافة أكياس", font=("Arial", 12),
                     bg="#3498db", fg="white", relief=tk.RAISED, padx=20,
                     command=lambda: self.add_bags_to_order(order)).pack(side=tk.RIGHT, padx=5)
            
            tk.Button(control_frame, text="تغيير الحالة", font=("Arial", 12),
                     bg="#f39c12", fg="white", relief=tk.RAISED, padx=20,
                     command=lambda: self.change_order_status(order)).pack(side=tk.RIGHT, padx=5)
        
        tk.Button(control_frame, text="طباعة الطلب", font=("Arial", 12),
                 bg="#2ecc71", fg="white", relief=tk.RAISED, padx=20,
                 command=lambda: self.print_order(order)).pack(side=tk.RIGHT, padx=5)
        
        tk.Button(control_frame, text="حذف الطلب", font=("Arial", 12),
                 bg="#e74c3c", fg="white", relief=tk.RAISED, padx=20,
                 command=lambda: self.delete_order(order)).pack(side=tk.RIGHT, padx=5)
        
        # جدول الأكياس
        bags_frame = tk.LabelFrame(self.content_frame, text="الأكياس", 
                                  font=("Arial", 14, "bold"), bg="white", pady=10)
        bags_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        if bags:
            columns = ("عدد الأكياس", "حجم الكيس", "تاريخ الإضافة", "موقع التخزين")
            tree = ttk.Treeview(bags_frame, columns=columns, show="headings", height=10)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=150)
            
            for bag in bags:
                location = f"({bag['storage_x']}, {bag['storage_y']})" if bag['storage_x'] is not None else "غير محدد"
                tree.insert("", tk.END, values=(
                    bag['bag_count'],
                    f"{bag['bag_size']} كغ",
                    bag['added_at'],
                    location
                ))
            
            scrollbar = ttk.Scrollbar(bags_frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        else:
            tk.Label(bags_frame, text="لا توجد أكياس مضافة لهذا الطلب", 
                    font=("Arial", 12), bg="white").pack(pady=20)
    
    def add_bags_to_order(self, order):
        """إضافة أكياس إلى طلب"""
        dialog = tk.Toplevel(self.root)
        dialog.title(f"إضافة أكياس للطلب: {order.order_number}")
        dialog.geometry("400x300")
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # مركز النافذة
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        tk.Label(dialog, text="عدد الأكياس:", font=("Arial", 12), 
                bg="white").pack(pady=(20, 5))
        bag_count_entry = tk.Entry(dialog, font=("Arial", 12))
        bag_count_entry.pack(pady=5, padx=20, fill=tk.X)
        bag_count_entry.insert(0, "1")
        
        tk.Label(dialog, text="حجم الكيس (كغ):", font=("Arial", 12), 
                bg="white").pack(pady=(20, 5))
        bag_size_entry = tk.Entry(dialog, font=("Arial", 12))
        bag_size_entry.pack(pady=5, padx=20, fill=tk.X)
        bag_size_entry.insert(0, "50")
        
        def save_bags():
            try:
                count = int(bag_count_entry.get())
                size = float(bag_size_entry.get())
                
                if count <= 0 or size <= 0:
                    raise ValueError("القيم يجب أن تكون موجبة")
                
                # إضافة الأكياس
                self.db_service.add_bags_to_order(order.id, count, size)
                messagebox.showinfo("نجاح", f"تم إضافة {count} كيس بنجاح")
                dialog.destroy()
                self.view_order_details(order.order_number)
                
            except ValueError as e:
                messagebox.showerror("خطأ", "قيم غير صالحة. الرجاء إدخال أرقام صحيحة")
        
        tk.Button(dialog, text="إضافة", font=("Arial", 12),
                 bg="#2ecc71", fg="white", relief=tk.RAISED, padx=20,
                 command=save_bags).pack(pady=20)
        
        tk.Button(dialog, text="إلغاء", font=("Arial", 12),
                 bg="#95a5a6", fg="white", relief=tk.RAISED, padx=20,
                 command=dialog.destroy).pack()
    
    def change_order_status(self, order):
        """تغيير حالة الطلب"""
        dialog = tk.Toplevel(self.root)
        dialog.title("تغيير حالة الطلب")
        dialog.geometry("300x200")
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # مركز النافذة
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        tk.Label(dialog, text="اختر الحالة الجديدة:", font=("Arial", 12), 
                bg="white").pack(pady=20)
        
        status_var = tk.StringVar(value=order.status)
        
        for status in Order.STATUS_CHOICES:
            if status != order.status:
                tk.Radiobutton(dialog, text=status, variable=status_var, 
                             value=status, font=("Arial", 12), bg="white").pack(anchor=tk.W, padx=50)
        
        def update_status():
            new_status = status_var.get()
            self.db_service.update_order_status(order.id, new_status)
            messagebox.showinfo("نجاح", f"تم تحديث حالة الطلب إلى {new_status}")
            dialog.destroy()
            self.view_order_details(order.order_number)
        
        tk.Button(dialog, text="تحديث", font=("Arial", 12),
                 bg="#2ecc71", fg="white", relief=tk.RAISED, padx=20,
                 command=update_status).pack(pady=20)
    
    def print_order(self, order):
        """طباعة الطلب"""
        from services.print_service import PrintService
        print_service = PrintService(self.db_service)
        print_service.generate_order_pdf(order.id)
    
    def delete_order(self, order):
        """حذف الطلب"""
        if messagebox.askyesno("تأكيد الحذف", 
                              f"هل أنت متأكد من حذف الطلب {order.order_number}؟\nسيتم حذف جميع الأكياس المرتبطة به."):
            self.db_service.delete_order(order.id)
            messagebox.showinfo("نجاح", "تم حذف الطلب بنجاح")
            self.manage_orders()
    
    def view_storage(self):
        """عرض المخزن"""
        self.clear_content_frame()
        StorageView(self.content_frame, self.db_service)
    
    def print_orders(self):
        """طباعة الطلبات"""
        self.clear_content_frame()
        PrintView(self.content_frame, self.db_service)
    
    def manage_customers(self):
        """إدارة الزبائن"""
        self.clear_content_frame()
        
        # عنوان الصفحة
        title_label = tk.Label(self.content_frame, text="إدارة الزبائن", 
                              font=("Arial", 20, "bold"), 
                              bg="white", fg="#2c3e50")
        title_label.pack(pady=20)
        
        # أزرار التحكم
        control_frame = tk.Frame(self.content_frame, bg="white")
        control_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(control_frame, text="إضافة زبون جديد", font=("Arial", 12),
                 bg="#2ecc71", fg="white", relief=tk.RAISED, padx=20,
                 command=self.add_new_customer).pack(side=tk.RIGHT, padx=5)
        
        tk.Button(control_frame, text="تحديث القائمة", font=("Arial", 12),
                 bg="#3498db", fg="white", relief=tk.RAISED, padx=20,
                 command=self.refresh_customers_table).pack(side=tk.RIGHT, padx=5)
        
        # جدول الزبائن
        table_frame = tk.Frame(self.content_frame, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ("الاسم", "الهاتف", "العنوان", "تاريخ التسجيل", "عدد الطلبات")
        self.customers_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.customers_tree.heading(col, text=col)
            self.customers_tree.column(col, width=150)
        
        # إضافة بيانات الزبائن
        self.refresh_customers_table()
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.customers_tree.yview)
        self.customers_tree.configure(yscrollcommand=scrollbar.set)
        
        self.customers_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def refresh_customers_table(self):
        """تحديث جدول الزبائن"""
        # مسح البيانات القديمة
        for item in self.customers_tree.get_children():
            self.customers_tree.delete(item)
        
        # الحصول على الزبائن
        customers = self.db_service.get_customers()
        
        # إضافة البيانات الجديدة
        for customer in customers:
            self.customers_tree.insert("", tk.END, values=(
                customer['name'],
                customer['phone'],
                customer['address'],
                customer['created_at'],
                "0"  # يمكن إضافة عدد الطلبات في المستقبل
            ))
    
    def add_new_customer(self):
        """إضافة زبون جديد"""
        dialog = tk.Toplevel(self.root)
        dialog.title("إضافة زبون جديد")
        dialog.geometry("400x400")
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # مركز النافذة
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        tk.Label(dialog, text="اسم الزبون:", font=("Arial", 12), 
                bg="white").pack(pady=(20, 5))
        name_entry = tk.Entry(dialog, font=("Arial", 12))
        name_entry.pack(pady=5, padx=20, fill=tk.X)
        
        tk.Label(dialog, text="رقم الهاتف:", font=("Arial", 12), 
                bg="white").pack(pady=(10, 5))
        phone_entry = tk.Entry(dialog, font=("Arial", 12))
        phone_entry.pack(pady=5, padx=20, fill=tk.X)
        
        tk.Label(dialog, text="العنوان:", font=("Arial", 12), 
                bg="white").pack(pady=(10, 5))
        address_entry = tk.Entry(dialog, font=("Arial", 12))
        address_entry.pack(pady=5, padx=20, fill=tk.X)
        
        tk.Label(dialog, text="ملاحظات:", font=("Arial", 12), 
                bg="white").pack(pady=(10, 5))
        notes_text = tk.Text(dialog, height=4, font=("Arial", 12))
        notes_text.pack(pady=5, padx=20, fill=tk.X)
        
        def save_customer():
            name = name_entry.get().strip()
            phone = phone_entry.get().strip()
            address = address_entry.get().strip()
            notes = notes_text.get("1.0", tk.END).strip()
            
            if not name:
                messagebox.showerror("خطأ", "اسم الزبون مطلوب")
                return
            
            self.db_service.add_customer(name, phone, address, notes)
            messagebox.showinfo("نجاح", "تم إضافة الزبون بنجاح")
            dialog.destroy()
            self.refresh_customers_table()
        
        tk.Button(dialog, text="حفظ", font=("Arial", 12),
                 bg="#2ecc71", fg="white", relief=tk.RAISED, padx=20,
                 command=save_customer).pack(pady=20)
        
        tk.Button(dialog, text="إلغاء", font=("Arial", 12),
                 bg="#95a5a6", fg="white", relief=tk.RAISED, padx=20,
                 command=dialog.destroy).pack()
    
    def manage_storage_settings(self):
        """إدارة إعدادات المخزن"""
        dialog = tk.Toplevel(self.root)
        dialog.title("إعدادات المخزن")
        dialog.geometry("400x300")
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # مركز النافذة
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        settings = self.db_service.get_storage_settings()
        
        tk.Label(dialog, text="عرض المخزن (عدد الأعمدة):", font=("Arial", 12), 
                bg="white").pack(pady=(20, 5))
        width_entry = tk.Entry(dialog, font=("Arial", 12))
        width_entry.pack(pady=5, padx=20, fill=tk.X)
        width_entry.insert(0, str(settings['storage_width']))
        
        tk.Label(dialog, text="ارتفاع المخزن (عدد الصفوف):", font=("Arial", 12), 
                bg="white").pack(pady=(10, 5))
        height_entry = tk.Entry(dialog, font=("Arial", 12))
        height_entry.pack(pady=5, padx=20, fill=tk.X)
        height_entry.insert(0, str(settings['storage_height']))
        
        tk.Label(dialog, text="حجم الخلية (بكسل):", font=("Arial", 12), 
                bg="white").pack(pady=(10, 5))
        cell_size_entry = tk.Entry(dialog, font=("Arial", 12))
        cell_size_entry.pack(pady=5, padx=20, fill=tk.X)
        cell_size_entry.insert(0, str(settings['cell_size']))
        
        def save_settings():
            try:
                width = int(width_entry.get())
                height = int(height_entry.get())
                cell_size = int(cell_size_entry.get())
                
                if width <= 0 or height <= 0 or cell_size <= 0:
                    raise ValueError("القيم يجب أن تكون موجبة")
                
                self.db_service.update_storage_settings(width, height, cell_size)
                messagebox.showinfo("نجاح", "تم تحديث إعدادات المخزن بنجاح")
                dialog.destroy()
                
            except ValueError as e:
                messagebox.showerror("خطأ", "قيم غير صالحة. الرجاء إدخال أرقام صحيحة موجبة")
        
        tk.Button(dialog, text="حفظ", font=("Arial", 12),
                 bg="#2ecc71", fg="white", relief=tk.RAISED, padx=20,
                 command=save_settings).pack(pady=20)
        
        tk.Button(dialog, text="إلغاء", font=("Arial", 12),
                 bg="#95a5a6", fg="white", relief=tk.RAISED, padx=20,
                 command=dialog.destroy).pack()
    
    def show_storage_report(self):
        """عرض تقرير المخزن"""
        from services.print_service import PrintService
        print_service = PrintService(self.db_service)
        print_service.generate_storage_report()
    
    def show_orders_report(self):
        """عرض تقرير الطلبات"""
        from services.print_service import PrintService
        print_service = PrintService(self.db_service)
        print_service.generate_orders_report()
    
    def show_reports(self):
        """عرض التقارير"""
        self.clear_content_frame()
        
        title_label = tk.Label(self.content_frame, text="التقارير والإحصائيات", 
                              font=("Arial", 20, "bold"), 
                              bg="white", fg="#2c3e50")
        title_label.pack(pady=20)
        
        reports_frame = tk.Frame(self.content_frame, bg="white")
        reports_frame.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
        
        reports = [
            ("📊 تقرير المخزن", "عرض تقرير مفصل عن المخزن", self.show_storage_report),
            ("📋 تقرير الطلبات", "عرض تقرير عن جميع الطلبات", self.show_orders_report),
            ("📈 إحصائيات شهرية", "عرض إحصائيات الشهر الحالي", lambda: None),
            ("👥 تقرير الزبائن", "عرض تقرير عن الزبائن", lambda: None)
        ]
        
        for i, (title, description, command) in enumerate(reports):
            card = tk.Frame(reports_frame, bg="#ecf0f1", relief=tk.RAISED, bd=2)
            card.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="nsew")
            
            tk.Label(card, text=title, font=("Arial", 14, "bold"), 
                    bg="#ecf0f1", fg="#2c3e50", pady=5).pack()
            tk.Label(card, text=description, font=("Arial", 10), 
                    bg="#ecf0f1", fg="#7f8c8d", wraplength=200).pack(padx=10)
            
            if command:
                tk.Button(card, text="عرض التقرير", font=("Arial", 10),
                         bg="#3498db", fg="white", relief=tk.RAISED,
                         command=command).pack(pady=10)
            
            reports_frame.grid_columnconfigure(i%2, weight=1)
            reports_frame.grid_rowconfigure(i//2, weight=1)
    
    def show_settings(self):
        """عرض الإعدادات"""
        self.clear_content_frame()
        
        title_label = tk.Label(self.content_frame, text="الإعدادات", 
                              font=("Arial", 20, "bold"), 
                              bg="white", fg="#2c3e50")
        title_label.pack(pady=20)
        
        settings_frame = tk.Frame(self.content_frame, bg="white")
        settings_frame.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
        
        settings = [
            ("⚙️ إعدادات المخزن", "تعديل أبعاد المخزن وتقسيماته", self.manage_storage_settings),
            ("💾 نسخ احتياطي", "إنشاء نسخة احتياطية من قاعدة البيانات", self.backup_database),
            ("📤 تصدير البيانات", "تصدير البيانات إلى ملف Excel", self.export_data),
            ("🔄 استعادة", "استعادة البيانات من نسخة احتياطية", self.restore_database)
        ]
        
        for i, (title, description, command) in enumerate(settings):
            card = tk.Frame(settings_frame, bg="#ecf0f1", relief=tk.RAISED, bd=2)
            card.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="nsew")
            
            tk.Label(card, text=title, font=("Arial", 14, "bold"), 
                    bg="#ecf0f1", fg="#2c3e50", pady=5).pack()
            tk.Label(card, text=description, font=("Arial", 10), 
                    bg="#ecf0f1", fg="#7f8c8d", wraplength=200).pack(padx=10)
            
            tk.Button(card, text="فتح", font=("Arial", 10),
                     bg="#3498db", fg="white", relief=tk.RAISED,
                     command=command).pack(pady=10)
            
            settings_frame.grid_columnconfigure(i%2, weight=1)
            settings_frame.grid_rowconfigure(i//2, weight=1)
    
    def backup_database(self):
        """إنشاء نسخة احتياطية من قاعدة البيانات"""
        import shutil
        from datetime import datetime
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = f"backup/olive_mill_backup_{timestamp}.db"
            
            if not os.path.exists("backup"):
                os.makedirs("backup")
            
            shutil.copy2("database/olive_mill.db", backup_file)
            messagebox.showinfo("نجاح", f"تم إنشاء نسخة احتياطية في: {backup_file}")
            
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل إنشاء النسخة الاحتياطية: {str(e)}")
    
    def export_data(self):
        """تصدير البيانات إلى Excel"""
        try:
            import csv
            from datetime import datetime
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            export_file = f"exports/data_export_{timestamp}.csv"
            
            if not os.path.exists("exports"):
                os.makedirs("exports")
            
            # تصدير الطلبات
            orders = self.db_service.get_orders()
            
            with open(export_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['رقم الطلب', 'اسم الزبون', 'الحالة', 'تاريخ الإنشاء'])
                
                for order in orders:
                    writer.writerow([
                        order['order_number'],
                        order['customer_name'],
                        order['status'],
                        order['created_at']
                    ])
            
            messagebox.showinfo("نجاح", f"تم تصدير البيانات إلى: {export_file}")
            
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل تصدير البيانات: {str(e)}")
    
    def restore_database(self):
        """استعادة البيانات من نسخة احتياطية"""
        from tkinter import filedialog
        import shutil
        
        backup_file = filedialog.askopenfilename(
            title="اختر ملف النسخة الاحتياطية",
            filetypes=[("ملفات قاعدة البيانات", "*.db"), ("جميع الملفات", "*.*")]
        )
        
        if backup_file:
            try:
                shutil.copy2(backup_file, "database/olive_mill.db")
                messagebox.showinfo("نجاح", "تم استعادة البيانات بنجاح")
                
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل استعادة البيانات: {str(e)}")