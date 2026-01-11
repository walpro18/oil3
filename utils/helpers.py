# -*- coding: utf-8 -*-
"""
ملف المساعدات والدوال العامة
"""

import re
from datetime import datetime

class Helpers:
    """فئة المساعدات العامة"""
    
    @staticmethod
    def validate_phone(phone):
        """التحقق من صحة رقم الهاتف"""
        pattern = r'^[\d\s\+\-\(\)]{8,20}$'
        return re.match(pattern, phone) is not None
    
    @staticmethod
    def generate_order_number():
        """توليد رقم طلب تلقائي"""
        now = datetime.now()
        return f"ORD-{now.year}{now.month:02d}{now.day:02d}-{now.hour:02d}{now.minute:02d}{now.second:02d}"
    
    @staticmethod
    def format_date(dt):
        """تنسيق التاريخ والوقت"""
        if dt:
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        return ""
    
    @staticmethod
    def calculate_total_bags(bags_list):
        """حساب إجمالي عدد الأكياس"""
        return sum(bag['bag_count'] for bag in bags_list)
    
    @staticmethod
    def calculate_total_weight(bags_list):
        """حساب إجمالي الوزن"""
        total = 0
        for bag in bags_list:
            total += bag['bag_count'] * bag['bag_size']
        return total