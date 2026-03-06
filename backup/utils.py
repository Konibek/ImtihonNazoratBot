import os
import re
import qrcode
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont

def generate_document(user_data, test_data, rank, score, percent):
    """
    user_data: {'name': 'Isaboyev Jonibek', 'school': 'Maktab', 'class_name': '9-B'}
    test_data: {'test_code': 'MATH2024', 'class_name': '9-B', 'date': '2024-01-01'}
    """
    try:
        # Media papkasini tekshirish
        media_dir = "media"
        templates_dir = os.path.join(media_dir, "templates")
        certificates_dir = os.path.join(media_dir, "certificates")
        
        # Papkalarni yaratish
        os.makedirs(templates_dir, exist_ok=True)
        os.makedirs(certificates_dir, exist_ok=True)
        
        # Shablonni tanlash (rank bo'yicha)
        if rank == 1:
            template_name = "diplom_1_darajali.jpg"
        elif rank == 2:
            template_name = "diplom_2_darajali.jpg"
        elif rank == 3:
            template_name = "diplom_3_darajali.jpg"
        else:
            template_name = "sertifikat.jpg"
            
        template_path = os.path.join(templates_dir, template_name)
        
        # Shablon bormi?
        if os.path.exists(template_path):
            img = Image.open(template_path)
            print(f"✅ Shablon topildi: {template_path}")
        else:
            print(f"❌ Shablon topilmadi: {template_path}")
            return None
            
        draw = ImageDraw.Draw(img)
        
        # Shriftlarni sozlash
        try:
            # Windows uchun
            font_title = ImageFont.truetype("arialbd.ttf", 80)
            font_name = ImageFont.truetype("arialbd.ttf", 50)
            font_text = ImageFont.truetype("arial.ttf", 45)
            font_small = ImageFont.truetype("arial.ttf", 35)
            font_qr = ImageFont.truetype("arial.ttf", 25)
        except:
            try:
                font_title = ImageFont.truetype("C:\\Windows\\Fonts\\arialbd.ttf", 80)
                font_name = ImageFont.truetype("C:\\Windows\\Fonts\\arialbd.ttf", 50)
                font_text = ImageFont.truetype("C:\\Windows\\Fonts\\arial.ttf", 45)
                font_small = ImageFont.truetype("C:\\Windows\\Fonts\\arial.ttf", 35)
                font_qr = ImageFont.truetype("C:\\Windows\\Fonts\\arial.ttf", 25)
            except:
                font_title = ImageFont.load_default()
                font_name = ImageFont.load_default()
                font_text = ImageFont.load_default()
                font_small = ImageFont.load_default()
                font_qr = ImageFont.load_default()
        
        # Rasm o'lchamlarini olish
        img_width, img_height = img.size
        
        # ===========================================
# ===========================================
# "USHBU DIPLOM" VA "_____ GA" ORALIG'IGA MOSLASH
# ===========================================

# "USHBU DIPLOM" va chiziqcha uchun
# ===========================================
# 🔴 ISMNI TEPAGA SURISH
# ===========================================

# "USHBU DIPLOM" va chiziqcha uchun
        ushbu_diplom_boshi = 400
        chiziqcha_boshi = 700
        chiziqcha_oxiri = 1300
        chiziqcha_ortasi = (chiziqcha_boshi + chiziqcha_oxiri) // 2

        # Ism enini hisoblash
        try:
            bbox_ism = draw.textbbox((0, 0), user_data['name'], font=font_name)
            ism_en = bbox_ism[2] - bbox_ism[0]
        except:
            ism_en = len(user_data['name']) * 30

        # Ismni chiziqcha o'rtasiga joylashtirish (OZGINA CHAPGA)
        ism_x = chiziqcha_ortasi - ism_en // 2 - 15  # 15 piksel chapga (-)
        ism_y = 490  # Tepalik o'zgarmasin

        ism_joyi = (ism_x, ism_y)

        # Ismni yozish
        draw.text((ism_joyi[0]+3, ism_joyi[1]+3), user_data['name'], fill=(100, 100, 100), font=font_name)  # Soya
        draw.text(ism_joyi, user_data['name'], fill=(255, 215, 0), font=font_name)  # Oltin
        
        # ===========================================
        # BOSHQA MATNLAR
        # ===========================================
        
        # Matn qatorlari
        matn1_joyi = (200, 610)
        matn2_joyi = (200, 680)
        matn3_joyi = (200, 750)
        matn4_joyi = (200, 820)
        
        # Tilak matni
        tilak_joyi = (200, 1050)
        
        # Sana
        sana_joyi = (200, 1130)
        
        # QR kod joyi
        qr_kod_joyi = (img_width - 380, 950)
        
        # Test natijalari
        test_info_joyi = (200, 1000)
        
        # ===========================================
        # MATNLARNI YOZISH
        # ===========================================
        
        # 1. Ism-familiya (soya effekti bilan)
        draw.text((ism_joyi[0]+3, ism_joyi[1]+3), user_data['name'], fill=(100, 100, 100), font=font_name)
        draw.text(ism_joyi, user_data['name'], fill=(255, 215, 0), font=font_name)
        
        # 2. Matn qatorlari
        matn1 = f"{user_data['class_name']} o'quvchilari o'rtasida tashkil etilgan test sinovida"
        matn2 = "yuqori bilim va salohiyat namoyon etib, testlarni mukammal"
        matn3 = f"{percent:.1f}% natija bilan bajarganligi uchun"
        matn4 = "ushbu bilan taqdirlanadi."

        # Matnlarni markazga joylashtirish
        try:
            bbox1 = draw.textbbox((0, 0), matn1, font=font_text)
            matn1_en = bbox1[2] - bbox1[0]
            matn1_x = (img_width - matn1_en) // 2
            
            bbox2 = draw.textbbox((0, 0), matn2, font=font_text)
            matn2_en = bbox2[2] - bbox2[0]
            matn2_x = (img_width - matn2_en) // 2
            
            bbox3 = draw.textbbox((0, 0), matn3, font=font_text)
            matn3_en = bbox3[2] - bbox3[0]
            matn3_x = (img_width - matn3_en) // 2
            
            bbox4 = draw.textbbox((0, 0), matn4, font=font_text)
            matn4_en = bbox4[2] - bbox4[0]
            matn4_x = (img_width - matn4_en) // 2
            
            print(f"Matn enlari: {matn1_en}, {matn2_en}, {matn3_en}, {matn4_en}")
            print(f"X koordinatalari: {matn1_x}, {matn2_x}, {matn3_x}, {matn4_x}")
            
        except Exception as e:
            print(f"Matn enini o'lchashda xato: {e}")
            matn1_x = img_width // 2 - len(matn1) * 10
            matn2_x = img_width // 2 - len(matn2) * 10
            matn3_x = img_width // 2 - len(matn3) * 10
            matn4_x = img_width // 2 - len(matn4) * 10

        # Matnlarni yozish
        draw.text((matn1_x, 610), matn1, fill=(135, 206, 250), font=font_text)
        draw.text((matn2_x, 680), matn2, fill=(135, 206, 250), font=font_text)
        draw.text((matn3_x, 750), matn3, fill=(135, 206, 250), font=font_text)
        draw.text((matn4_x, 820), matn4, fill=(135, 206, 250), font=font_text)
        
        # 3. Tilak matni
        tilak = "Sizga kelgusida yanada ulkan zafarlar va muvaffaqiyatlar tilaymiz!"
        draw.text(tilak_joyi, tilak, fill=(255, 255, 255), font=font_small)
        
        # 4. Sana
        sana = datetime.now().strftime("%d.%m.%Y")
        draw.text(sana_joyi, f"Sana: {sana}", fill=(255, 255, 255), font=font_small)
        
        # 5. Test natijalari
        test_info = f"Test kodi: {test_data['test_code']} | To'g'ri javoblar: {score}/{test_data['question_count']}"
        draw.text(test_info_joyi, test_info, fill=(255, 255, 255), font=font_small)
        
        # ===========================================
        # QR KOD (TUZATILGAN)
        # ===========================================
        
        qr_data = f"""
SERTIFIKAT
O'quvchi: {user_data['name']}
Sinf: {user_data['class_name']}
Test: {test_data['test_code']}
Natija: {score} to'g'ri ({percent:.1f}%)
Sana: {sana}
        """.strip()
        
        qr = qrcode.QRCode(version=1, box_size=5, border=2)
        qr.add_data(qr_data)
        qr.make(fit=True)
        qr_img = qr.make_image(fill_color="black", back_color="white")
        
        # QR kodni PIL Image formatiga o'tkazish
        qr_img = qr_img.convert('RGB')
        
        # QR kod o'lchamlarini olish
        qr_width, qr_height = qr_img.size
        
        # QR kodni joylashtirish (universal usul)
        try:
            img.paste(qr_img, (qr_kod_joyi[0], qr_kod_joyi[1]))
        except:
            try:
                qr_paste_joyi = (qr_kod_joyi[0], qr_kod_joyi[1], 
                                 qr_kod_joyi[0] + qr_width, qr_kod_joyi[1] + qr_height)
                img.paste(qr_img, qr_paste_joyi)
            except Exception as e:
                print(f"QR kod joylashtirishda xato: {e}")
        
        # QR kod yoniga matn
        qr_text_joyi = (qr_kod_joyi[0] - 20, qr_kod_joyi[1] + 15)
        draw.text(qr_text_joyi, "Haqiqiyilikni tekshirish", fill=(255, 255, 255), font=font_qr)
        
        # ===========================================
        
        # Sertifikatni saqlash
        safe_name = re.sub(r'[^\w\s]', '', user_data['name']).replace(' ', '_')
        safe_code = test_data['test_code'].replace('/', '_')
        output_filename = f"{safe_name}_{safe_code}_{sana.replace('.', '')}.jpg"
        output_path = os.path.join(certificates_dir, output_filename)
        img.save(output_path, quality=95)
        
        print(f"✅ Sertifikat yaratildi: {output_path}")
        return output_path
        
    except Exception as e:
        print(f"❌ Sertifikat yaratishda xato: {e}")
        import traceback
        traceback.print_exc()
        return None