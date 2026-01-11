# -*- coding: utf-8 -*-
"""
نموذج المخزن
"""

class Storage:
    """فئة تمثل المخزن"""
    
    def __init__(self, width=10, height=15, cell_size=40):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.grid = [[None for _ in range(width)] for _ in range(height)]
    
    def place_bag(self, x, y, order_number, customer_name):
        """وضع كيس في موقع معين"""
        if 0 <= x < self.width and 0 <= y < self.height:
            self.grid[y][x] = {
                'order_number': order_number,
                'customer_name': customer_name
            }
            return True
        return False
    
    def remove_bag(self, x, y):
        """إزالة كيس من موقع معين"""
        if 0 <= x < self.width and 0 <= y < self.height:
            self.grid[y][x] = None
            return True
        return False
    
    def is_location_available(self, x, y):
        """التحقق من توفر الموقع"""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x] is None
        return False
    
    def get_location_info(self, x, y):
        """الحصول على معلومات الموقع"""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x]
        return None