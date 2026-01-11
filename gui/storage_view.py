# -*- coding: utf-8 -*-
"""
نافذة عرض المخزن
"""

import tkinter as tk
from tkinter import ttk, messagebox

class StorageView:
    """فئة عرض المخزن"""
    
    def __init__(self, parent, db_service):
        self.parent = parent
        self.db_service = db_service
        self.cells = {}
        self.cell_colors = {}
        self.color_index = 0
        
        self.setup_ui()
        self.draw_storage()
    
    def setup_ui(self):
        """إعداد واجهة المستخدم"""
        # عنوان الصفحة
        title_frame = tk.Frame(self.parent, bg="white")
        title_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(title_frame, text="عرض المخزن", 
                font=("Arial", 20, "bold"), 
                bg="white", fg="#2c3e50").pack(side=tk.LEFT)
        
        # أزرار التحكم
        control_frame = tk.Frame(self.parent, bg="white")
        control_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(control_frame, text="تحديث العرض", font=("Arial", 12),
                 bg="#3498db", fg="white", relief=tk.RAISED, padx=20,
                 command=self.refresh_storage).pack(side=tk.RIGHT, padx=5)
        
        tk.Button(control_frame, text="طباعة التقرير", font=("Arial", 12),
                 bg="#2ecc71", fg="white", relief=tk.RAISED, padx=20,
                 command=self.print_report).pack(side=tk.RIGHT, padx=5)
        
        # إطار عرض المخزن
        self.storage_frame = tk.Frame(self.parent, bg="white", relief=tk.SUNKEN, bd=2)
        self.storage_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # إنشاء Canvas لعرض المخزن
        self.canvas = tk.Canvas(self.storage_frame, bg="white", highlightthickness=0)
        
        # إضافة أشرطة التمرير
        v_scrollbar = tk.Scrollbar(self.storage_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        h_scrollbar = tk.Scrollbar(self.storage_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        
        self.canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # وضع العناصر في الشبكة
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # إطار داخل Canvas
        self.inner_frame = tk.Frame(self.canvas, bg="white")
        self.canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")
        
        # منطقة المعلومات
        info_frame = tk.LabelFrame(self.parent, text="معلومات المخزن", 
                                  font=("Arial", 14, "bold"), bg="white", pady=10)
        info_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.info_label = tk.Label(info_frame, text="", font=("Arial", 11), 
                                  bg="white", justify=tk.LEFT)
        self.info_label.pack(padx=10, pady=5)
        
        # قائمة الألوان والتفسير
        self.legend_frame = tk.Frame(self.parent, bg="white")
        self.legend_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(self.legend_frame, text="تفسير الألوان:", 
                font=("Arial", 12, "bold"), bg="white").pack(anchor=tk.W)
        
        self.legend_labels = {}
    
    def draw_storage(self):
        """رسم المخزن"""
        # مسح العناصر القديمة
        for widget in self.inner_frame.winfo_children():
            widget.destroy()
        
        self.cells.clear()
        
        # الحصول على إعدادات المخزن
        settings = self.db_service.get_storage_settings()
        if not settings:
            messagebox.showerror("خطأ", "لم يتم العثور على إعدادات المخزن")
            return
        
        width = settings['storage_width']
        height = settings['storage_height']
        cell_size = settings['cell_size']
        
        # الحصول على أماكن التخزين المستخدمة
        storage_locations = self.db_service.get_all_storage_locations()
        
        # إنشاء شبكة المخزن
        for y in range(height):
            for x in range(width):
                cell_frame = tk.Frame(self.inner_frame, 
                                     width=cell_size, 
                                     height=cell_size,
                                     relief=tk.RAISED, 
                                     bd=1,
                                     bg="#ffffff")
                cell_frame.grid(row=y, column=x, padx=1, pady=1)
                cell_frame.grid_propagate(False)
                
                # تثبيت الحجم
                cell_frame.pack_propagate(False)
                
                # إنشاء تسمية داخل الخلية
                label = tk.Label(cell_frame, text=f"{x},{y}", 
                                font=("Arial", 8), bg="#ffffff")
                label.pack(expand=True, fill=tk.BOTH)
                
                # تخزين المرجع
                self.cells[(x, y)] = {
                    'frame': cell_frame,
                    'label': label,
                    'occupied': False,
                    'order_number': None,
                    'customer_name': None
                }
                
                # ربط الأحداث
                cell_frame.bind("<Enter>", lambda e, x=x, y=y: self.on_cell_enter(x, y))
                cell_frame.bind("<Leave>", lambda e: self.on_cell_leave())
                label.bind("<Enter>", lambda e, x=x, y=y: self.on_cell_enter(x, y))
                label.bind("<Leave>", lambda e: self.on_cell_leave())
        
        # ملء أماكن التخزين المستخدمة
        for location in storage_locations:
            x = location['storage_x']
            y = location['storage_y']
            order_number = location['order_number']
            customer_name = location['customer_name']
            
            if (x, y) in self.cells:
                # تعيين لون للطلب
                if order_number not in self.cell_colors:
                    self.color_index = (self.color_index + 1) % len(self.get_color_palette())
                    self.cell_colors[order_number] = self.get_color_palette()[self.color_index]
                
                color = self.cell_colors[order_number]
                
                # تحديث الخلية
                self.cells[(x, y)]['frame'].config(bg=color)
                self.cells[(x, y)]['label'].config(bg=color, text=f"{x},{y}\n{order_number}")
                self.cells[(x, y)]['occupied'] = True
                self.cells[(x, y)]['order_number'] = order_number
                self.cells[(x, y)]['customer_name'] = customer_name
        
        # تحديث منطقة المعلومات
        total_cells = width * height
        used_cells = len(storage_locations)
        available_cells = total_cells - used_cells
        usage_percentage = (used_cells / total_cells * 100) if total_cells > 0 else 0
        
        info_text = f"""
        أبعاد المخزن: {width} × {height} (إجمالي {total_cells} خلية)
        الخلايا المستخدمة: {used_cells}
        الخلايا المتاحة: {available_cells}
        نسبة الاستخدام: {usage_percentage:.1f}%
        """
        self.info_label.config(text=info_text)
        
        # تحديث تفسير الألوان
        self.update_legend()
        
        # تحديث Canvas
        self.inner_frame.update_idletasks()
        self.canvas.config(scrollregion=self.canvas.bbox("all"))
        
        # ضبط حجم الإطار الداخلي
        self.inner_frame.config(width=width * (cell_size + 2), 
                               height=height * (cell_size + 2))
    
    def get_color_palette(self):
        """الحصول على لوحة الألوان"""
        return [
            "#FF9999", "#99FF99", "#9999FF", "#FFFF99", 
            "#FF99FF", "#99FFFF", "#FFCC99", "#CCFF99",
            "#99CCFF", "#FF99CC", "#CC99FF", "#99FFCC",
            "#FFCCCC", "#CCFFCC", "#CCCCFF", "#FFFFCC"
        ]
    
    def on_cell_enter(self, x, y):
        """حدث دخول الماوس إلى خلية"""
        cell = self.cells.get((x, y))
        if cell and cell['occupied']:
            tooltip_text = f"طلب: {cell['order_number']}\nزبون: {cell['customer_name']}"
            
            # تغيير لون الحدود للإشارة
            cell['frame'].config(relief=tk.SUNKEN, bd=2)
            
            # تحديث معلومات الخلية
            cell['label'].config(text=f"{x},{y}\n{cell['order_number']}\n{cell['customer_name']}")
    
    def on_cell_leave(self):
        """حدث خروج الماوس من خلية"""
        # إعادة جميع الخلايا إلى حالتها الأصلية
        for (x, y), cell in self.cells.items():
            if cell['occupied']:
                cell['frame'].config(relief=tk.RAISED, bd=1)
                cell['label'].config(text=f"{x},{y}\n{cell['order_number']}")
            else:
                cell['frame'].config(relief=tk.RAISED, bd=1)
                cell['label'].config(text=f"{x},{y}")
    
    def update_legend(self):
        """تحديث تفسير الألوان"""
        # مسح التفسير القديم
        for widget in self.legend_frame.winfo_children():
            if widget != self.legend_frame.winfo_children()[0]:  # الاحتفاظ بعنوان التفسير
                widget.destroy()
        
        # إضافة تفسيرات جديدة
        row_frame = None
        for i, (order_number, color) in enumerate(self.cell_colors.items()):
            if i % 4 == 0:
                row_frame = tk.Frame(self.legend_frame, bg="white")
                row_frame.pack(fill=tk.X, pady=2)
            
            legend_item = tk.Frame(row_frame, bg="white")
            legend_item.pack(side=tk.LEFT, padx=10)
            
            color_box = tk.Frame(legend_item, width=20, height=20, bg=color, relief=tk.RAISED, bd=1)
            color_box.pack(side=tk.LEFT, padx=2)
            color_box.pack_propagate(False)
            
            tk.Label(legend_item, text=order_number, font=("Arial", 9), bg="white").pack(side=tk.LEFT)
    
    def refresh_storage(self):
        """تحديث عرض المخزن"""
        self.draw_storage()
    
    def print_report(self):
        """طباعة تقرير المخزن"""
        from services.print_service import PrintService
        print_service = PrintService(self.db_service)
        print_service.generate_storage_report()