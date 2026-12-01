from app.services.preprocessing import build_text, clean_text


def test_unicode_and_literal_duration():
    assert clean_text("  Ｎasi\u200b\n  Telur\uFEFF\t") == "Nasi Telur"
    assert build_text("  Ｎasi\u200d dan telur ", "Aduk\t5 menit.") == (
        "Bahan: Nasi dan telur Instruksi: Aduk 5 menit."
    )


def test_invisible_only_input_is_empty():
    assert clean_text("\u200b\u200c\u200d\ufeff  \n") == ""
