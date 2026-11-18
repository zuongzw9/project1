import pytest
from crawler_engine.core.pocket_client import Pocket48Client
from crawler_engine.workers.chat_worker import ChatWorker

@pytest.mark.anyio
async def test_chat_worker_process_messages():
    client = Pocket48Client(mock_mode=True)
    worker = ChatWorker(client=client)

    # 1. Test Text chat classification
    text_raw = {
        "msgId": "test_msg_1",
        "msgType": "TEXT",
        "senderInfo": {"userId": 101, "nickname": "FanA"},
        "bodys": '{"text": "Xin chào Song Xinran!"}',
        "msgTime": 1700000000000
    }
    res_chat = await worker.process_raw_message(owner_id="677838", room_id="room_01", raw_msg=text_raw)
    assert res_chat["type"] == "CHAT"
    assert res_chat["data"]["text_original"] == "Xin chào Song Xinran!"

    # 2. Test Gift classification
    gift_raw = {
        "msgId": "test_gift_1",
        "msgType": "GIFT_REWARD",
        "senderInfo": {"userId": 102, "nickname": "TopDonor"},
        "bodys": '{"giftName": "Đùi gà", "giftNum": 10, "giftValue": 100}',
        "msgTime": 1700000001000
    }
    res_gift = await worker.process_raw_message(owner_id="677838", room_id="room_01", raw_msg=gift_raw)
    assert res_gift["type"] == "GIFT"
    assert res_gift["data"]["gift_name"] == "Đùi gà"
    assert res_gift["data"]["gift_num"] == 10

    # 3. Test Footprint classification
    footprint_raw = {
        "msgId": "test_fp_1",
        "msgType": "ROOM_ENTER",
        "senderInfo": {"userId": 63556, "nickname": "孙芮", "isIdol": True},
        "bodys": '{"text": "Sun Rui entered the room"}',
        "msgTime": 1700000002000
    }
    res_fp = await worker.process_raw_message(owner_id="677838", room_id="room_01", raw_msg=footprint_raw)
    assert res_fp["type"] == "FOOTPRINT"
    assert res_fp["data"]["visitor_name"] == "孙芮"

@pytest.mark.anyio
async def test_chat_worker_poll_room():
    client = Pocket48Client(mock_mode=True)
    worker = ChatWorker(client=client)

    count = await worker.poll_room(owner_id="677838", room_id="room_mock_01")
    assert count >= 3
