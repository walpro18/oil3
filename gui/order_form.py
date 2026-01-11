# -*- coding: utf-8 -*-
"""
نافذة إنشاء طلب جديد
"""

import tkinter as tk
from tkinter import ttk, messagebox
from utils.helpers import Helpers
from models.order import Order

class OrderForm:
    """فئة نموذج إنشاء طلب"""
    
    def __init__(self, parent, db_service):
        self.parent = parent
        self.db_service = db_service
        self.customer_id = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """إعداد واجهة المستخدم"""
        # عنوان الصفحة
        title_label = tk.Label(self.parent, text="إنشاء طلب جديد", 
                              font=("Arial", 20, "bold"), 
                              bg="white", fg="#2c3e50")
        title_label.pack(pady=20)
        
        # إطار النموذج
        form_frame = tk.Frame(self.parent, bg="white")
        form_frame.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
        
        # قسم بيانات الزبون
        customer_frame = tk.LabelFrame(form_frame, text="بيانات الزبون", 
                                      font=("Arial", 14, "bold"), bg="white", pady=10)
        customer_frame.pack(fill=tk.X, pady=10)
        
        # اختيار زبون موجود
        tk.Label(customer_frame, text="اختر زبون موجود:", font=("Arial", 12), 
                bg="white").grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        
        self.customer_combo = ttk.Combobox(customer_frame, font=("Arial", 12), state="readonly")
        self.customer_combo.grid(row=0, column=1, padx=10, pady=10, sticky=tk.W)
        self.load_customers()
        
        tk.Button(customer_frame, text="تحديث القائمة", font=("Arial", 10),
                 bg="#3498db", fg="white", relief=tk.RAISED,
                 command=self.load_customers).grid(row=0, column=2, padx=10, pady=10)
        
        # أو إنشاء زبون جديد
        tk.Label(customer_frame, text="أو أدخل بيانات زبون جديد:", font=("Arial", 12), 
                bg="white").grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        
        # اسم الزبون الجديد
        tk.Label(customer_frame, text="اسم الزبون:", font=("Arial", 11), 
                bg="white").grid(row=2, column=0, padx=10, pady=5, sticky=tk.W)
        self.new_customer_name = tk.Entry(customer_frame, font=("Arial", 11))
        self.new_customer_name.grid(row=2, column=1, padx=10, pady=5, sticky=tk.W)
        
        # هاتف الزبون الجديد
        tk.Label(customer_frame, text="رقم الهاتف:", font=("Arial", 11), 
                bg="white").grid(row=3, column=0, padx=10, pady=5, sticky=tk.W)
        self.new_customer_phone = tk.Entry(customer_frame, font=("Arial", 11))
        self.new_customer_phone.grid(row=3, column=1, padx=10, pady=5, sticky=tk.W)
        
        # قسم بيانات الأكياس
        bags_frame = tk.LabelFrame(form_frame, text="بيانات الأكياس", 
                                  font=("Arial", 14, "bold"), bg="white", pady=10)
        bags_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(bags_frame, text="عدد الأكياس:", font=("Arial", 12), 
                bg="white").grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        self.bag_count_entry = tk.Entry(bags_frame, font=("Arial", 12))
        self.bag_count_entry.grid(row=0, column=1, padx=10, pady=10, sticky=tk.W)
        self.bag_count_entry.insert(0, "1")
        
        tk.Label(bags_frame, text="حجم الكيس (كغ):", font=("Arial", 12), 
                bg="white").grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        self.bag_size_entry = tk.Entry(bags_frame, font=("Arial", 12))
        self.bag_size_entry.grid(row=1, column=1, padx=10, pady=10, sticky=tk.W)
        self.bag_size_entry.insert(0, "50")
        
        # ملاحظات
        tk.Label(bags_frame, text="ملاحظات (اختياري):", font=("Arial", 12), 
                bg="white").grid(row=2, column=0, padx=10, pady=10, sticky=tk.W)
        self.notes_text = tk.Text(bags_frame, height=3, font=("Arial", 11))
        self.notes_text.grid(row=2, column=1, padx=10, pady=10, sticky=tk.W)
        
        # أزرار التنفيذ
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="إنشاء الطلب", font=("Arial", 12),
                 bg="#2ecc71", fg="white", relief=tk.RAISED, padx=30,
                 command=self.create_order).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="مسح الحقول", font=("Arial", 12),
                 bg="#f39c12", fg="white", relief=tk.RAISED, padx=30,
                 command=self.clear_fields).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="إلغاء", font=("Arial", 12),
                 bg="#e74c3c", fg="white", relief=tk.RAISED, padx=30,
                 command=self.cancel).pack(side=tk.LEFT, padx=10)
    
    def load_customers(self):
        """تحميل قائمة الزبائن"""
        customers = self.db_service.get_customers()
        customer_names = [f"{c['id']}: {c['name']} - {c['phone']}" for c in customers]
        self.customer_combo['values'] = customer_names
        
        if customer_names:
            self.customer_combo.current(0)
    
    def create_order(self):
        """إنشاء طلب جديد"""
        # التحقق من بيانات الزبون
        customer_id = None
        
        if self.customer_combo.get():
            # استخدام زبون موجود
            selected = self.customer_combo.get()
            customer_id = int(selected.split(":")[0])
        elif self.new_customer_name.get().strip():
            # إنشاء زبون جديد
            name = self.new_customer_name.get().strip()
            phone = self.new_customer_phone.get().strip()
            notes = self.notes_text.get("1.0", tk.END).strip()
            
            if not name:
                messagebox.showerror("خطأ", "اسم الزبون مطلوب")
                return
            
            customer_id = self.db_service.add_customer(name, phone, "", notes)
        else:
            messagebox.showerror("خطأ", "الرجاء اختيار زبون موجود أو إدخال بيانات زبون جديد")
            return
        
        # التحقق من بيانات الأكياس
        try:
            bag_count = int(self.bag_count_entry.get())
            bag_size = float(self.bag_size_entry.get())
            
            if bag_count <= 0 or bag_size <= 0:
                raise ValueError("القيم يجب أن تكون موجبة")
            
        except ValueError:
            messagebox.showerror("خطأ", "قيم غير صالحة. الرجاء إدخال أرقام صحيحة موجبة")
            return
        
        # إنشاء الطلب
        order_number = Helpers.generate_order_number()
        order_id = self.db_service.create_order(order_number, customer_id)
        
        # إضافة الأكياس
        self.db_service.add_bags_to_order(order_id, bag_count, bag_size)
        
        messagebox.showinfo("نجاح", f"تم إنشاء الطلب بنجاح\nرقم الطلب: {order_number}")
        self.clear_fields()
        
        # عرض تفاصيل الطلب الجديد
        from gui.main_window import MainWindow
        main_window = self.parent.master.master
        main_window.view_order_details(order_number)
    
    def clear_fields(self):
        """مسح حقول النموذج"""
        self.customer_combo.set('')
        self.new_customer_name.delete(0, tk.END)
        self.new_customer_phone.delete(0, tk.END)
        self.bag_count_entry.delete(0, tk.END)
        self.bag_count_entry.insert(0, "1")
        self.bag_size_entry.delete(0, tk.END)
        self.bag_size_entry.insert(0, "50")
        self.notes_text.delete("1.0", tk.END)
    
    def cancel(self):
        """إلغاء العملية"""
        from gui.main_window import MainWindow
        main_window = self.parent.master.master
        main_window.show_dashboard()