# -*- coding: utf-8 -*-
"""
نموذج الزبون
"""

class Customer:
    """فئة تمثل الزبون"""
    
    def __init__(self, id=None, name="", phone="", address="", notes="", created_at=None):
        self.id = id
        self.name = name
        self.phone = phone
        self.address = address
        self.notes = notes
        self.created_at = created_at
    
    @classmethod
    def from_dict(cls, data):
        """إنشاء كائن زبون من قاموس"""
        return cls(
            id=data.get('id'),
            name=data.get('name', ''),
            phone=data.get('phone', ''),
            address=data.get('address', ''),
            notes=data.get('notes', ''),
            created_at=data.get('created_at')
        )
    
    def to_dict(self):
        """تحويل الكائن إلى قاموس"""
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'address': self.address,
            'notes': self.notes,
            'created_at': self.created_at
        }