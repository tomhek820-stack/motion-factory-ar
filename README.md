# motion-factory
خط إنتاج فيديوهات Motion Graphics عربية — مجاني بالكامل، بلا مفاتيح API.

## الحالة الفعلية
- ✅ نواة الحركة، بذرة الأسلوب، عقد الحركة، قياس التنوع
- ✅ تشكيل عربي صحيح (HarfBuzz + fontTools)
- ✅ رندر 2D عمودي 1080x1920 عبر CairoSVG
- ✅ صوت Piper عربي ذكري + توقيت عبارات مضبوط بالبناء
- ⏳ غير منفذ: Blender 3D، محاذاة قسرية، motion blur، سلّم 1:1 و16:9

## التشغيل
الرندر في GitHub Actions (بلا GPU). Termux للتأليف والتحكم.
gh workflow run demo.yml -f seed=20261207
