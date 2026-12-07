# AGENTS.md
مستودع خط إنتاج motion graphics عربي.

## قواعد صارمة
1. لا خدمات مدفوعة ولا مفاتيح API وقت التشغيل.
2. لا عنصر بصري بلا حركة — `core/motion_contract.py` يرفضه.
3. لا easing خطي.
4. كل عشوائية عبر بذرة صريحة.
5. لا أرقام أداء مختلقة — قِس فعلياً.
6. كل تعديل يقابله اختبار في `tests/`.
7. النص العربي يمر عبر `text/shape_arabic.py` فقط. لا نص Blender مباشر.

## أوامر
python -m unittest discover -s tests -v
python tools/validate_scene.py scenes/demo.json
python tools/run_demo.py --seed 20261207

## تعريف الإنجاز
بناء ناجح + اختبارات ناجحة + ملف فيديو حقيقي + قياس موثق.
