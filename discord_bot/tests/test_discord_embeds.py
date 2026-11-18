import pytest
from discord_bot.bot import (
    create_stream_deleted_embed,
    create_footprint_embed,
    create_mention_embed
)

def test_stream_deleted_embed():
    data = {
        "member_name": "宋昕冉",
        "live_id": "live_test_01",
        "is_deleted_on_pocket": True
    }
    embed = create_stream_deleted_embed(data)
    assert "LIVE STREAM ĐÃ BỊ XÓA" in embed.title
    assert "宋昕冉" in embed.description
    assert embed.color.value == 0xff9900

def test_footprint_embed():
    data = {
        "visitor_name": "孙芮",
        "visitor_id": 63556,
        "room_owner_id": "宋昕冉"
    }
    embed = create_footprint_embed(data)
    assert "DẤU CHÂN IDOL" in embed.title
    assert "孙芮" in embed.description

def test_mention_embed():
    data = {
        "target_member_name": "宋昕冉",
        "matched_alias": "Nhiễm Nhiễm",
        "source_owner_name": "孙芮",
        "message_text": "Nhiễm Nhiễm dễ thương quá"
    }
    embed = create_mention_embed(data)
    assert "RADAR NHẮC TÊN" in embed.title
    assert "宋昕冉" in embed.description
