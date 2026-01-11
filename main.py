#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
نظام إدارة تخزين أكياس الزيتون لمعاصر الزيتون
تم التطوير باستخدام Python و Tkinter و SQLite
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# إضافة المسارات للنماذج والخدمات
sys.path.append(os.path.join(os.path.dirname(__file__), 'models'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'services'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'gui'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from gui.main_window import MainWindow
from services.database_service import DatabaseService

class OliveMillManager:
    """الفئة الرئيسية للتطبيق"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("نظام إدارة تخزين أكياس الزيتون - معصرة الزيتون")
        self.root.geometry("1200x700")
        self.root.configure(bg="#f5f5f5")
        
        # إعداد قاعدة البيانات
        self.db_service = DatabaseService()
        self.db_service.initialize_database()
        
        # إنشاء النافذة الرئيسية
        self.main_window = MainWindow(self.root, self.db_service)
        
    def run(self):
        """تشغيل التطبيق"""
        self.root.mainloop()

if __name__ == "__main__":
    app = OliveMillManager()
    app.run()