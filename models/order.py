# -*- coding: utf-8 -*-
"""
نموذج الطلب
"""

from datetime import datetime

class Order:
    """فئة تمثل طلب تخزين"""
    
    STATUS_CHOICES = ['قابل للزيادة', 'مكتمل', 'تم العصر']
    
    def __init__(self, id=None, order_number="", customer_id=None, status="قابل للزيادة", 
                 created_at=None, updated_at=None, customer_name=""):
        self.id = id
        self.order_number = order_number
        self.customer_id = customer_id
        self.status = status
        self.created_at = created_at
        self.updated_at = updated_at
        self.customer_name = customer_name
    
    @classmethod
    def from_dict(cls, data):
        """إنشاء كائن طلب من قاموس"""
        return cls(
            id=data.get('id'),
            order_number=data.get('order_number', ''),
            customer_id=data.get('customer_id'),
            status=data.get('status', 'قابل للزيادة'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at'),
            customer_name=data.get('customer_name', '')
        )
    
    def to_dict(self):
        """تحويل الكائن إلى قاموس"""
        return {
            'id': self.id,
            'order_number': self.order_number,
            'customer_id': self.customer_id,
            'status': self.status,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'customer_name': self.customer_name
        }
    
    def can_add_bags(self):
        """التحقق من إمكانية إضافة أكياس للطلب"""
        return self.status == 'قابل للزيادة'
    
    def mark_as_completed(self):
        """تغيير حالة الطلب إلى مكتمل"""
        self.status = 'مكتمل'
        self.updated_at = datetime.now()
    
    def mark_as_pressed(self):
        """تغيير حالة الطلب إلى تم العصر"""
        self.status = 'تم العصر'
        self.updated_at = datetime.now()