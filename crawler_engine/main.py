import asyncio
import argparse
import logging
from crawler_engine.core.session_manager import SessionManager
from crawler_engine.core.pocket_client import Pocket48Client
from crawler_engine.workers.chat_worker import ChatWorker
from crawler_engine.workers.live_detector import LiveDetector

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("CrawlerEngine")

async def run_chat_monitor(owner_id: str, room_id: str, interval: int = 5, mock: bool = False):
    logger.info(f"Starting chatroom monitor for owner {owner_id}, room {room_id} (mock={mock})...")
    client = Pocket48Client(mock_mode=mock)
    worker = ChatWorker(client=client)

    try:
        while True:
            processed = await worker.poll_room(owner_id=owner_id, room_id=room_id)
            if processed > 0:
                logger.info(f"Processed {processed} new events from room {room_id}")
            await asyncio.sleep(interval)
    except asyncio.CancelledError:
        logger.info("Chat monitor stopped.")

async def run_live_detector(interval: int = 10, mock: bool = False):
    logger.info(f"Starting live stream detector (mock={mock})...")
    client = Pocket48Client(mock_mode=mock)
    detector = LiveDetector(client=client)

    try:
        while True:
            res = await detector.check_open_lives()
            logger.info(f"Active lives: {res['active_count']} | New detected: {len(res['new_lives'])}")
            await asyncio.sleep(interval)
    except asyncio.CancelledError:
        logger.info("Live detector stopped.")

def main():
    parser = argparse.ArgumentParser(description="SNH48 Pocket48 Crawler Engine")
    parser.add_argument("--mode", choices=["chat", "live", "token"], default="live", help="Operation mode")
    parser.add_argument("--owner-id", default="677838", help="Pocket48 member ownerId")
    parser.add_argument("--room-id", default="room_mock_01", help="Pocket48 roomId")
    parser.add_argument("--mock", action="store_true", default=True, help="Use mock responses for local testing")
    parser.add_argument("--interval", type=int, default=5, help="Polling interval in seconds")

    args = parser.parse_args()

    if args.mode == "token":
        sm = SessionManager()
        token = asyncio.run(sm.get_token())
        print(f"Current Pocket48 Token: '{token}'")
        return

    if args.mode == "chat":
        asyncio.run(run_chat_monitor(args.owner_id, args.room_id, args.interval, args.mock))
    elif args.mode == "live":
        asyncio.run(run_live_detector(args.interval, args.mock))

if __name__ == "__main__":
    main()
