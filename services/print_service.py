# -*- coding: utf-8 -*-
"""
خدمة الطباعة وإنشاء التقارير
"""

import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

class PrintService:
    """فئة خدمة الطباعة"""
    
    def __init__(self, db_service):
        self.db_service = db_service
        
        # إنشاء مجلد التقارير إذا لم يكن موجودًا
        if not os.path.exists("reports"):
            os.makedirs("reports")
    
    def generate_order_pdf(self, order_id):
        """إنشاء PDF لطلب محدد"""
        # الحصول على بيانات الطلب
        orders = self.db_service.get_orders()
        order = None
        for o in orders:
            if o['id'] == order_id:
                order = o
                break
        
        if not order:
            return
        
        # الحصول على بيانات الأكياس
        bags = self.db_service.get_bags_by_order(order_id)
        
        # إنشاء اسم الملف
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reports/order_{order['order_number']}_{timestamp}.pdf"
        
        # إنشاء المستند
        doc = SimpleDocTemplate(filename, pagesize=A4, 
                               rightMargin=2*cm, leftMargin=2*cm,
                               topMargin=2*cm, bottomMargin=2*cm)
        
        story = []
        styles = getSampleStyleSheet()
        
        # عنوان التقرير
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            alignment=1,  # وسط
            spaceAfter=30
        )
        
        story.append(Paragraph("معصرة الزيتون - تقرير الطلب", title_style))
        story.append(Spacer(1, 20))
        
        # معلومات الطلب
        order_info = [
            ["رقم الطلب:", order['order_number']],
            ["اسم الزبون:", order['customer_name']],
            ["حالة الطلب:", order['status']],
            ["تاريخ الإنشاء:", order['created_at']],
            ["آخر تحديث:", order.get('updated_at', '')]
        ]
        
        order_table = Table(order_info, colWidths=[5*cm, 10*cm])
        order_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.black),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black)
        ]))
        
        story.append(order_table)
        story.append(Spacer(1, 20))
        
        # بيانات الأكياس
        if bags:
            story.append(Paragraph("تفاصيل الأكياس:", styles['Heading2']))
            story.append(Spacer(1, 10))
            
            # حساب الإجماليات
            total_bags = 0
            total_weight = 0
            
            bags_data = [["رقم", "عدد الأكياس", "حجم الكيس (كغ)", "الوزن الإجمالي (كغ)", "تاريخ الإضافة"]]
            
            for i, bag in enumerate(bags, 1):
                bag_weight = bag['bag_count'] * bag['bag_size']
                bags_data.append([
                    str(i),
                    str(bag['bag_count']),
                    f"{bag['bag_size']:.2f}",
                    f"{bag_weight:.2f}",
                    bag['added_at']
                ])
                
                total_bags += bag['bag_count']
                total_weight += bag_weight
            
            # إضافة صف الإجمالي
            bags_data.append(["الإجمالي", str(total_bags), "", f"{total_weight:.2f}", ""])
            
            bags_table = Table(bags_data, colWidths=[1.5*cm, 3*cm, 3*cm, 4*cm, 4*cm])
            bags_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('ALIGN', (0, -1), (-1, -1), 'CENTER'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black)
            ]))
            
            story.append(bags_table)
            story.append(Spacer(1, 20))
        
        # معلومات إضافية
        story.append(Paragraph("ملاحظات:", styles['Heading2']))
        story.append(Spacer(1, 10))
        
        notes = order.get('notes', 'لا توجد ملاحظات')
        story.append(Paragraph(notes, styles['Normal']))
        
        # تذييل الصفحة
        story.append(Spacer(1, 30))
        footer_text = f"تم إنشاء التقرير في: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        story.append(Paragraph(footer_text, styles['Normal']))
        
        # بناء المستند
        doc.build(story)
        
        # فتح الملف
        os.startfile(filename)
    
    def generate_storage_report(self):
        """إنشاء تقرير المخزن"""
        # الحصول على بيانات المخزن
        settings = self.db_service.get_storage_settings()
        storage_locations = self.db_service.get_all_storage_locations()
        
        # إنشاء اسم الملف
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reports/storage_report_{timestamp}.pdf"
        
        # إنشاء المستند
        doc = SimpleDocTemplate(filename, pagesize=A4, 
                               rightMargin=2*cm, leftMargin=2*cm,
                               topMargin=2*cm, bottomMargin=2*cm)
        
        story = []
        styles = getSampleStyleSheet()
        
        # عنوان التقرير
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            alignment=1,
            spaceAfter=30
        )
        
        story.append(Paragraph("معصرة الزيتون - تقرير المخزن", title_style))
        story.append(Spacer(1, 20))
        
        # معلومات المخزن
        total_cells = settings['storage_width'] * settings['storage_height']
        used_cells = len(storage_locations)
        available_cells = total_cells - used_cells
        usage_percentage = (used_cells / total_cells * 100) if total_cells > 0 else 0
        
        storage_info = [
            ["أبعاد المخزن:", f"{settings['storage_width']} × {settings['storage_height']}"],
            ["إجمالي الخلايا:", str(total_cells)],
            ["الخلايا المستخدمة:", str(used_cells)],
            ["الخلايا المتاحة:", str(available_cells)],
            ["نسبة الاستخدام:", f"{usage_percentage:.1f}%"]
        ]
        
        storage_table = Table(storage_info, colWidths=[5*cm, 10*cm])
        storage_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.black),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black)
        ]))
        
        story.append(storage_table)
        story.append(Spacer(1, 20))
        
        # أماكن التخزين المستخدمة
        if storage_locations:
            story.append(Paragraph("أماكن التخزين المستخدمة:", styles['Heading2']))
            story.append(Spacer(1, 10))
            
            locations_data = [["موقع التخزين", "رقم الطلب", "اسم الزبون"]]
            
            for location in storage_locations:
                locations_data.append([
                    f"({location['storage_x']}, {location['storage_y']})",
                    location['order_number'],
                    location['customer_name']
                ])
            
            locations_table = Table(locations_data, colWidths=[4*cm, 5*cm, 6*cm])
            locations_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black)
            ]))
            
            story.append(locations_table)
        else:
            story.append(Paragraph("لا توجد أماكن تخزين مستخدمة", styles['Normal']))
        
        story.append(Spacer(1, 30))
        
        # تذييل الصفحة
        footer_text = f"تم إنشاء التقرير في: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        story.append(Paragraph(footer_text, styles['Normal']))
        
        # بناء المستند
        doc.build(story)
        
        # فتح الملف
        os.startfile(filename)
    
    def generate_orders_report(self):
        """إنشاء تقرير الطلبات"""
        # الحصول على بيانات الطلبات
        orders = self.db_service.get_orders()
        
        # إنشاء اسم الملف
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reports/orders_report_{timestamp}.pdf"
        
        # إنشاء المستند
        doc = SimpleDocTemplate(filename, pagesize=A4, 
                               rightMargin=2*cm, leftMargin=2*cm,
                               topMargin=2*cm, bottomMargin=2*cm)
        
        story = []
        styles = getSampleStyleSheet()
        
        # عنوان التقرير
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            alignment=1,
            spaceAfter=30
        )
        
        story.append(Paragraph("معصرة الزيتون - تقرير الطلبات", title_style))
        story.append(Spacer(1, 20))
        
        # إحصائيات عامة
        status_counts = {'قابل للزيادة': 0, 'مكتمل': 0, 'تم العصر': 0}
        for order in orders:
            status_counts[order['status']] += 1
        
        stats_info = [
            ["إجمالي الطلبات:", str(len(orders))],
            ["طلبات قابلة للزيادة:", str(status_counts['قابل للزيادة'])],
            ["طلبات مكتملة:", str(status_counts['مكتمل'])],
            ["طلبات تم عصرها:", str(status_counts['تم العصر'])]
        ]
        
        stats_table = Table(stats_info, colWidths=[5*cm, 10*cm])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.black),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black)
        ]))
        
        story.append(stats_table)
        story.append(Spacer(1, 20))
        
        # تفاصيل الطلبات
        if orders:
            story.append(Paragraph("تفاصيل الطلبات:", styles['Heading2']))
            story.append(Spacer(1, 10))
            
            orders_data = [["رقم الطلب", "اسم الزبون", "الحالة", "تاريخ الإنشاء"]]
            
            for order in orders:
                orders_data.append([
                    order['order_number'],
                    order['customer_name'],
                    order['status'],
                    order['created_at']
                ])
            
            orders_table = Table(orders_data, colWidths=[5*cm, 5*cm, 3*cm, 4*cm])
            orders_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black)
            ]))
            
            story.append(orders_table)
        
        story.append(Spacer(1, 30))
        
        # تذييل الصفحة
        footer_text = f"تم إنشاء التقرير في: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        story.append(Paragraph(footer_text, styles['Normal']))
        
        # بناء المستند
        doc.build(story)
        
        # فتح الملف
        os.startfile(filename)