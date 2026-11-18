import asyncio
import logging
from crawler_engine.celery_app import celery_app
from crawler_engine.core.pocket_client import Pocket48Client
from crawler_engine.workers.chat_worker import ChatWorker
from crawler_engine.workers.live_detector import LiveDetector
from crawler_engine.scripts.record_stream import record_m3u8

logger = logging.getLogger(__name__)

@celery_app.task(name="crawler.poll_chat")
def poll_chat_task(owner_id: str, room_id: str, mock_mode: bool = False):
    """
    Celery task to poll a specific chatroom for new messages.
    """
    async def _run():
        client = Pocket48Client(mock_mode=mock_mode)
        worker = ChatWorker(client=client)
        return await worker.poll_room(owner_id=owner_id, room_id=room_id)

    loop = asyncio.get_event_loop()
    if loop.is_running():
        new_loop = asyncio.new_event_loop()
        count = new_loop.run_until_complete(_run())
        new_loop.close()
    else:
        count = loop.run_until_complete(_run())
    return {"status": "ok", "processed": count}

@celery_app.task(name="crawler.check_live_streams")
def check_live_streams_task(mock_mode: bool = False):
    """
    Celery task to check currently broadcasting idols.
    """
    async def _run():
        client = Pocket48Client(mock_mode=mock_mode)
        detector = LiveDetector(client=client)
        return await detector.check_open_lives()

    loop = asyncio.get_event_loop()
    if loop.is_running():
        new_loop = asyncio.new_event_loop()
        result = new_loop.run_until_complete(_run())
        new_loop.close()
    else:
        result = loop.run_until_complete(_run())
    return result

@celery_app.task(name="crawler.record_stream")
def record_stream_task(stream_url: str, output_path: str, duration: int = None):
    """
    Celery task calling FFmpeg to rip live stream .m3u8 in real time.
    """
    logger.info(f"Starting stream rip for: {stream_url} -> {output_path}")
    record_m3u8(stream_url, output_path, duration)
    return {"status": "completed", "output_path": output_path}
