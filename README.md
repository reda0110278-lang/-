# التشغيل
    python -m venv .venv
    .venv\Scripts\activate        # Linux/Mac: source .venv/bin/activate
    pip install "flet[all]==1.1.4"
    flet run                      # تجربة على الحاسوب
    flet build apk                # أول مرة تُنزّل أدوات Flutter وAndroid (حجم كبير)
الملف الناتج في build/apk.

الخطوط (مجانية من Google Fonts): ضع Cairo.ttf وTajawal.ttf في src/assets/fonts.
احتفظ بمفتاح توقيع التطبيق في مكان آمن قبل توزيع أي نسخة، وإلا تعذر التحديث فوقها.
