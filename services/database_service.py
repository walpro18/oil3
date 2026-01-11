# -*- coding: utf-8 -*-
"""
خدمة إدارة قاعدة البيانات
"""

import sqlite3
import os
from datetime import datetime

class DatabaseService:
    """فئة خدمة قاعدة البيانات"""
    
    def __init__(self, db_path="database/olive_mill.db"):
        self.db_path = db_path
        self.conn = None
        
    def get_connection(self):
        """إنشاء اتصال بقاعدة البيانات"""
        if not os.path.exists("database"):
            os.makedirs("database")
        
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        return self.conn
    
    def initialize_database(self):
        """تهيئة قاعدة البيانات وإنشاء الجداول"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # جدول الزبائن
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT,
                address TEXT,
                notes TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # جدول الطلبات
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_number TEXT UNIQUE NOT NULL,
                customer_id INTEGER NOT NULL,
                status TEXT DEFAULT 'قابل للزيادة',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers (id)
            )
        ''')
        
        # جدول الأكياس
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                bag_count INTEGER NOT NULL,
                bag_size REAL NOT NULL,
                added_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                storage_x INTEGER,
                storage_y INTEGER,
                FOREIGN KEY (order_id) REFERENCES orders (id)
            )
        ''')
        
        # جدول إعدادات المخزن
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS storage_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                storage_width INTEGER DEFAULT 10,
                storage_height INTEGER DEFAULT 15,
                cell_size INTEGER DEFAULT 40,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # إدخال إعدادات افتراضية للمخزن
        cursor.execute('SELECT COUNT(*) FROM storage_settings')
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO storage_settings (storage_width, storage_height, cell_size)
                VALUES (10, 15, 40)
            ''')
        
        conn.commit()
        conn.close()
    
    # دوال العمل مع الزبائن
    def add_customer(self, name, phone, address="", notes=""):
        """إضافة زبون جديد"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO customers (name, phone, address, notes)
            VALUES (?, ?, ?, ?)
        ''', (name, phone, address, notes))
        customer_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return customer_id
    
    def get_customers(self):
        """الحصول على قائمة الزبائن"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM customers ORDER BY name')
        customers = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return customers
    
    def get_customer_by_id(self, customer_id):
        """الحصول على زبون بواسطة المعرف"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM customers WHERE id = ?', (customer_id,))
        customer = cursor.fetchone()
        conn.close()
        return dict(customer) if customer else None
    
    # دوال العمل مع الطلبات
    def create_order(self, order_number, customer_id):
        """إنشاء طلب جديد"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO orders (order_number, customer_id, created_at, updated_at)
            VALUES (?, ?, ?, ?)
        ''', (order_number, customer_id, datetime.now(), datetime.now()))
        order_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return order_id
    
    def get_orders(self):
        """الحصول على قائمة الطلبات"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT o.*, c.name as customer_name 
            FROM orders o 
            LEFT JOIN customers c ON o.customer_id = c.id 
            ORDER BY o.created_at DESC
        ''')
        orders = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return orders
    
    def get_order_by_number(self, order_number):
        """الحصول على طلب بواسطة رقم الطلب"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT o.*, c.name as customer_name, c.phone, c.address, c.notes
            FROM orders o 
            LEFT JOIN customers c ON o.customer_id = c.id 
            WHERE o.order_number = ?
        ''', (order_number,))
        order = cursor.fetchone()
        conn.close()
        return dict(order) if order else None
    
    def update_order_status(self, order_id, status):
        """تحديث حالة الطلب"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE orders 
            SET status = ?, updated_at = ? 
            WHERE id = ?
        ''', (status, datetime.now(), order_id))
        conn.commit()
        conn.close()
    
    def delete_order(self, order_id):
        """حذف طلب"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # حذف الأكياس أولاً
        cursor.execute('DELETE FROM bags WHERE order_id = ?', (order_id,))
        
        # حذف الطلب
        cursor.execute('DELETE FROM orders WHERE id = ?', (order_id,))
        
        conn.commit()
        conn.close()
    
    # دوال العمل مع الأكياس
    def add_bags_to_order(self, order_id, bag_count, bag_size, storage_x=None, storage_y=None):
        """إضافة أكياس إلى طلب"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO bags (order_id, bag_count, bag_size, added_at, storage_x, storage_y)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (order_id, bag_count, bag_size, datetime.now(), storage_x, storage_y))
        conn.commit()
        conn.close()
    
    def get_bags_by_order(self, order_id):
        """الحصول على أكياس الطلب"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM bags WHERE order_id = ? ORDER BY added_at', (order_id,))
        bags = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return bags
    
    def get_total_bags_by_order(self, order_id):
        """الحصول على إجمالي عدد الأكياس للطلب"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT SUM(bag_count) FROM bags WHERE order_id = ?', (order_id,))
        total = cursor.fetchone()[0] or 0
        conn.close()
        return total
    
    # دوال إدارة المخزن
    def get_storage_settings(self):
        """الحصول على إعدادات المخزن"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM storage_settings ORDER BY id DESC LIMIT 1')
        settings = cursor.fetchone()
        conn.close()
        return dict(settings) if settings else None
    
    def update_storage_settings(self, width, height, cell_size):
        """تحديث إعدادات المخزن"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO storage_settings (storage_width, storage_height, cell_size)
            VALUES (?, ?, ?)
        ''', (width, height, cell_size))
        conn.commit()
        conn.close()
    
    def get_all_storage_locations(self):
        """الحصول على جميع أماكن التخزين المستخدمة"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT b.storage_x, b.storage_y, o.order_number, c.name as customer_name
            FROM bags b
            JOIN orders o ON b.order_id = o.id
            JOIN customers c ON o.customer_id = c.id
            WHERE b.storage_x IS NOT NULL AND b.storage_y IS NOT NULL
        ''')
        locations = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return locations
    
    def get_available_storage_locations(self, storage_width, storage_height):
        """الحصول على أماكن التخزين المتاحة"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # الحصول على جميع الأماكن المستخدمة
        cursor.execute('SELECT storage_x, storage_y FROM bags WHERE storage_x IS NOT NULL')
        used_locations = cursor.fetchall()
        used_set = set((row['storage_x'], row['storage_y']) for row in used_locations)
        
        # إنشاء قائمة الأماكن المتاحة
        available = []
        for x in range(storage_width):
            for y in range(storage_height):
                if (x, y) not in used_set:
                    available.append((x, y))
        
        conn.close()
        return available