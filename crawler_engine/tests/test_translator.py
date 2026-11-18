import pytest
from crawler_engine.ai_pipeline.translator import AITranslator

def test_translator_fandom_phrases():
    translator = AITranslator(use_deep_model=False)

    text = "冉冉晚上好，送了66个鸡腿！辛苦了早点休息"
    translated = translator.translate(text, sender_name="FanTest")

    # Nicknames & Fandom slang must be accurately converted
    assert "Nhiễm Nhiễm" in translated
    assert "chào buổi tối" in translated
    assert "đùi gà" in translated
    assert "vất vả rồi" in translated or "nghỉ ngơi sớm" in translated

def test_translator_empty_and_unknown():
    translator = AITranslator(use_deep_model=False)
    assert translator.translate("") == ""
    assert translator.translate(None) == ""
