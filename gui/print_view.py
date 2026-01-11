# -*- coding: utf-8 -*-
"""
نافذة طباعة الطلبات
"""

import tkinter as tk
from tkinter import ttk, messagebox
from services.print_service import PrintService

class PrintView:
    """فئة عرض الطباعة"""
    
    def __init__(self, parent, db_service):
        self.parent = parent
        self.db_service = db_service
        self.print_service = PrintService(db_service)
        
        self.setup_ui()
    
    def setup_ui(self):
        """إعداد واجهة المستخدم"""
        # عنوان الصفحة
        title_label = tk.Label(self.parent, text="الطباعة والتقارير", 
                              font=("Arial", 20, "bold"), 
                              bg="white", fg="#2c3e50")
        title_label.pack(pady=20)
        
        # إطار الخيارات
        options_frame = tk.LabelFrame(self.parent, text="خيارات الطباعة", 
                                     font=("Arial", 14, "bold"), bg="white", pady=10)
        options_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # اختيار نوع التقرير
        tk.Label(options_frame, text="نوع التقرير:", font=("Arial", 12), 
                bg="white").grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        
        self.report_type = tk.StringVar(value="order")
        
        tk.Radiobutton(options_frame, text="طلب محدد", variable=self.report_type, 
                      value="order", font=("Arial", 11), bg="white").grid(row=0, column=1, padx=10, pady=5, sticky=tk.W)
        
        tk.Radiobutton(options_frame, text="تقرير المخزن", variable=self.report_type, 
                      value="storage", font=("Arial", 11), bg="white").grid(row=1, column=1, padx=10, pady=5, sticky=tk.W)
        
        tk.Radiobutton(options_frame, text="تقرير الطلبات", variable=self.report_type, 
                      value="orders", font=("Arial", 11), bg="white").grid(row=2, column=1, padx=10, pady=5, sticky=tk.W)
        
        # اختيار الطلب (إذا كان النوع "طلب محدد")
        tk.Label(options_frame, text="اختر الطلب:", font=("Arial", 12), 
                bg="white").grid(row=3, column=0, padx=10, pady=10, sticky=tk.W)
        
        self.order_combo = ttk.Combobox(options_frame, font=("Arial", 12), state="readonly")
        self.order_combo.grid(row=3, column=1, padx=10, pady=10, sticky=tk.W)
        self.load_orders()
        
        # خيارات إضافية
        tk.Label(options_frame, text="خيارات إضافية:", font=("Arial", 12), 
                bg="white").grid(row=4, column=0, padx=10, pady=10, sticky=tk.W)
        
        self.include_details = tk.BooleanVar(value=True)
        self.include_locations = tk.BooleanVar(value=True)
        
        tk.Checkbutton(options_frame, text="تضمين التفاصيل الكاملة", 
                      variable=self.include_details, font=("Arial", 11), 
                      bg="white").grid(row=4, column=1, padx=10, pady=5, sticky=tk.W)
        
        tk.Checkbutton(options_frame, text="تضمين مواقع التخزين", 
                      variable=self.include_locations, font=("Arial", 11), 
                      bg="white").grid(row=5, column=1, padx=10, pady=5, sticky=tk.W)
        
        # أزرار التنفيذ
        button_frame = tk.Frame(self.parent, bg="white")
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="عرض معاينة", font=("Arial", 12),
                 bg="#3498db", fg="white", relief=tk.RAISED, padx=30,
                 command=self.preview_report).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="طباعة إلى PDF", font=("Arial", 12),
                 bg="#2ecc71", fg="white", relief=tk.RAISED, padx=30,
                 command=self.generate_pdf).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="تصدير إلى Excel", font=("Arial", 12),
                 bg="#f39c12", fg="white", relief=tk.RAISED, padx=30,
                 command=self.export_to_excel).pack(side=tk.LEFT, padx=10)
        
        # منطقة المعاينة
        preview_frame = tk.LabelFrame(self.parent, text="معاينة التقرير", 
                                     font=("Arial", 14, "bold"), bg="white", pady=10)
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # إنشاء منطقة نص للمعاينة
        self.preview_text = tk.Text(preview_frame, font=("Arial", 11), 
                                   wrap=tk.WORD, height=15)
        scrollbar = tk.Scrollbar(preview_frame, command=self.preview_text.yview)
        self.preview_text.configure(yscrollcommand=scrollbar.set)
        
        self.preview_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def load_orders(self):
        """تحميل قائمة الطلبات"""
        orders = self.db_service.get_orders()
        order_list = [f"{o['order_number']} - {o['customer_name']}" for o in orders]
        self.order_combo['values'] = order_list
        
        if order_list:
            self.order_combo.current(0)
    
    def preview_report(self):
        """عرض معاينة التقرير"""
        report_type = self.report_type.get()
        
        if report_type == "order":
            self.preview_order_report()
        elif report_type == "storage":
            self.preview_storage_report()
        elif report_type == "orders":
            self.preview_orders_report()
    
    def preview_order_report(self):
        """معاينة تقرير طلب محدد"""
        selected = self.order_combo.get()
        if not selected:
            messagebox.showwarning("تحذير", "الرجاء اختيار طلب")
            return
        
        order_number = selected.split(" - ")[0]
        order_data = self.db_service.get_order_by_number(order_number)
        
        if not order_data:
            messagebox.showerror("خطأ", "الطلب غير موجود")
            return
        
        # توليد نص المعاينة
        preview = f"""
        ========================================
                    تقرير الطلب
        ========================================
        
        معلومات الطلب:
        -------------
        رقم الطلب: {order_data['order_number']}
        اسم الزبون: {order_data['customer_name']}
        هاتف الزبون: {order_data['phone']}
        عنوان الزبون: {order_data['address']}
        حالة الطلب: {order_data['status']}
        تاريخ الإنشاء: {order_data['created_at']}
        
        الأكياس:
        --------
        """
        
        bags = self.db_service.get_bags_by_order(order_data['id'])
        total_bags = 0
        total_weight = 0
        
        for bag in bags:
            bag_weight = bag['bag_count'] * bag['bag_size']
            preview += f"• {bag['bag_count']} كيس × {bag['bag_size']} كغ = {bag_weight} كغ\n"
            total_bags += bag['bag_count']
            total_weight += bag_weight
        
        preview += f"""
        الإجمالي:
        ---------
        عدد الأكياس: {total_bags}
        الوزن الإجمالي: {total_weight} كغ
        
        ملاحظات:
        -------
        {order_data.get('notes', 'لا توجد ملاحظات')}
        
        ========================================
        """
        
        self.preview_text.delete("1.0", tk.END)
        self.preview_text.insert("1.0", preview)
    
    def preview_storage_report(self):
        """معاينة تقرير المخزن"""
        settings = self.db_service.get_storage_settings()
        storage_locations = self.db_service.get_all_storage_locations()
        
        preview = f"""
        ========================================
                 تقرير المخزن
        ========================================
        
        إعدادات المخزن:
        ---------------
        الأبعاد: {settings['storage_width']} × {settings['storage_height']}
        إجمالي الخلايا: {settings['storage_width'] * settings['storage_height']}
        
        الخلايا المستخدمة: {len(storage_locations)}
        الخلايا المتاحة: {(settings['storage_width'] * settings['storage_height']) - len(storage_locations)}
        
        أماكن التخزين المستخدمة:
        -----------------------
        """
        
        if storage_locations:
            for location in storage_locations:
                preview += f"• الموقع ({location['storage_x']}, {location['storage_y']}) - "
                preview += f"الطلب: {location['order_number']} - "
                preview += f"الزبون: {location['customer_name']}\n"
        else:
            preview += "لا توجد أماكن تخزين مستخدمة\n"
        
        preview += """
        ========================================
        """
        
        self.preview_text.delete("1.0", tk.END)
        self.preview_text.insert("1.0", preview)
    
    def preview_orders_report(self):
        """معاينة تقرير الطلبات"""
        orders = self.db_service.get_orders()
        
        preview = f"""
        ========================================
               تقرير الطلبات
        ========================================
        
        إجمالي الطلبات: {len(orders)}
        
        تفاصيل الطلبات:
        ---------------
        """
        
        status_counts = {'قابل للزيادة': 0, 'مكتمل': 0, 'تم العصر': 0}
        
        for order in orders:
            preview += f"""
        رقم الطلب: {order['order_number']}
        الزبون: {order['customer_name']}
        الحالة: {order['status']}
        تاريخ الإنشاء: {order['created_at']}
        --------------------------
            """
            
            status_counts[order['status']] += 1
        
        preview += f"""
        إحصائيات الحالات:
        ----------------
        قابل للزيادة: {status_counts['قابل للزيادة']}
        مكتمل: {status_counts['مكتمل']}
        تم العصر: {status_counts['تم العصر']}
        
        ========================================
        """
        
        self.preview_text.delete("1.0", tk.END)
        self.preview_text.insert("1.0", preview)
    
    def generate_pdf(self):
        """إنشاء ملف PDF"""
        report_type = self.report_type.get()
        
        if report_type == "order":
            selected = self.order_combo.get()
            if not selected:
                messagebox.showwarning("تحذير", "الرجاء اختيار طلب")
                return
            
            order_number = selected.split(" - ")[0]
            order_data = self.db_service.get_order_by_number(order_number)
            
            if order_data:
                self.print_service.generate_order_pdf(order_data['id'])
                messagebox.showinfo("نجاح", "تم إنشاء ملف PDF بنجاح")
            else:
                messagebox.showerror("خطأ", "الطلب غير موجود")
        
        elif report_type == "storage":
            self.print_service.generate_storage_report()
            messagebox.showinfo("نجاح", "تم إنشاء ملف PDF بنجاح")
        
        elif report_type == "orders":
            self.print_service.generate_orders_report()
            messagebox.showinfo("نجاح", "تم إنشاء ملف PDF بنجاح")
    
    def export_to_excel(self):
        """تصدير إلى Excel"""
        try:
            import csv
            from datetime import datetime
            
            report_type = self.report_type.get()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if report_type == "order":
                selected = self.order_combo.get()
                if not selected:
                    messagebox.showwarning("تحذير", "الرجاء اختيار طلب")
                    return
                
                order_number = selected.split(" - ")[0]
                export_file = f"exports/order_{order_number}_{timestamp}.csv"
                
                order_data = self.db_service.get_order_by_number(order_number)
                if not order_data:
                    messagebox.showerror("خطأ", "الطلب غير موجود")
                    return
                
                bags = self.db_service.get_bags_by_order(order_data['id'])
                
                with open(export_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['رقم الطلب', order_data['order_number']])
                    writer.writerow(['اسم الزبون', order_data['customer_name']])
                    writer.writerow(['الحالة', order_data['status']])
                    writer.writerow(['تاريخ الإنشاء', order_data['created_at']])
                    writer.writerow([])
                    writer.writerow(['عدد الأكياس', 'حجم الكيس (كغ)', 'الوزن الإجمالي (كغ)'])
                    
                    for bag in bags:
                        writer.writerow([bag['bag_count'], bag['bag_size'], bag['bag_count'] * bag['bag_size']])
                
                messagebox.showinfo("نجاح", f"تم تصدير البيانات إلى: {export_file}")
            
            elif report_type == "storage":
                export_file = f"exports/storage_{timestamp}.csv"
                
                storage_locations = self.db_service.get_all_storage_locations()
                
                with open(export_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['موقع التخزين', 'رقم الطلب', 'اسم الزبون'])
                    
                    for location in storage_locations:
                        writer.writerow([f"({location['storage_x']}, {location['storage_y']})", 
                                       location['order_number'], 
                                       location['customer_name']])
                
                messagebox.showinfo("نجاح", f"تم تصدير البيانات إلى: {export_file}")
            
            elif report_type == "orders":
                export_file = f"exports/orders_{timestamp}.csv"
                
                orders = self.db_service.get_orders()
                
                with open(export_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['رقم الطلب', 'اسم الزبون', 'الحالة', 'تاريخ الإنشاء'])
                    
                    for order in orders:
                        writer.writerow([order['order_number'], order['customer_name'], 
                                       order['status'], order['created_at']])
                
                messagebox.showinfo("نجاح", f"تم تصدير البيانات إلى: {export_file}")
        
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل تصدير البيانات: {str(e)}")