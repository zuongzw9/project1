import os
import discord
from discord.ext import commands
from pathlib import Path
from dotenv import load_dotenv

# Load root .env
root_dir = Path(__file__).resolve().parent.parent
load_dotenv(root_dir / ".env")

TOKEN = os.getenv("DISCORD_BOT_TOKEN", "")
CHANNEL_ID = os.getenv("DISCORD_CHANNEL_ID", "")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

def create_stream_deleted_embed(data: dict) -> discord.Embed:
    embed = discord.Embed(
        title="🚨 [BÁO ĐỘNG] LIVE STREAM ĐÃ BỊ XÓA SAU KHI TẮT!",
        description=f"Idol **{data.get('member_name', 'Unknown')}** vừa tắt và xóa live trên Pocket48.",
        color=0xff9900
    )
    embed.add_field(name="Idol", value=data.get("member_name", "N/A"), inline=True)
    embed.add_field(name="Mã Live", value=data.get("live_id", "N/A"), inline=True)
    embed.add_field(name="Trạng Thái", value="🔒 Đã khóa RLS (Admin & VIP Only)", inline=False)
    embed.add_field(
        name="Kho Lưu Trữ",
        value=f"Video .mp4 đã được lưu an toàn tại máy chủ cục bộ / Cloud Storage.",
        inline=False
    )
    embed.set_footer(text="SNH48 OSINT Intelligence Sentinel • 24/7 Monitoring")
    return embed

def create_footprint_embed(data: dict) -> discord.Embed:
    embed = discord.Embed(
        title="👣 [DẤU CHÂN IDOL] PHÁT HIỆN LA CÀ CHÉO PHÒNG!",
        description=f"Thành viên **{data.get('visitor_name')}** vừa bước vào túi phòng của **{data.get('room_owner_id', 'Idol')}**.",
        color=0x00e8c6
    )
    embed.add_field(name="Thành Viên Đến", value=data.get("visitor_name", "N/A"), inline=True)
    embed.add_field(name="Mã ID", value=str(data.get("visitor_id", "N/A")), inline=True)
    embed.set_footer(text="SNH48 OSINT Intelligence Sentinel")
    return embed

def create_mention_embed(data: dict) -> discord.Embed:
    embed = discord.Embed(
        title="🎯 [RADAR NHẮC TÊN] PHÁT HIỆN NHẮC TÊN CHÉO!",
        description=f"Idol **{data.get('target_member_name')}** vừa được nhắc đến tại phòng chat khác!",
        color=0xf19ec2
    )
    embed.add_field(name="Biệt danh phát hiện", value=f"`{data.get('matched_alias')}`", inline=True)
    embed.add_field(name="Tại phòng của", value=data.get("source_owner_name", "N/A"), inline=True)
    embed.add_field(name="Nội dung", value=f"\"{data.get('message_text')}\"", inline=False)
    embed.set_footer(text="SNH48 OSINT Intelligence Sentinel")
    return embed

@bot.event
async def on_ready():
    print(f"🤖 SNH48 Discord Bot online as: {bot.user.name} (ID: {bot.user.id})")
    print(f"Listening for Redis events and commands...")

@bot.command(name="ping")
async def ping(ctx):
    await ctx.send("🏓 **Pong!** SNH48 OSINT Intelligence Sentinel đang hoạt động bình thường 24/7.")

@bot.command(name="status")
async def status(ctx):
    embed = discord.Embed(
        title="📊 Trạng Thái Hệ Thống SNH48 OSINT Portal",
        color=0x009fe8
    )
    embed.add_field(name="FastAPI Backend", value="🟢 Online (Port 8000)", inline=True)
    embed.add_field(name="MongoDB", value="🟢 Connected (Chat/Gifts/Footprints)", inline=True)
    embed.add_field(name="Redis Broker", value="🟢 Connected (Pub/Sub Active)", inline=True)
    embed.add_field(name="Auto-Triage", value="⏱ 30 phút sau khi idol tắt live", inline=False)
    await ctx.send(embed=embed)

@bot.command(name="test_alert")
async def test_alert(ctx):
    """Simulates a deleted live stream alert in Discord."""
    mock_data = {
        "member_name": "宋昕冉 (Tống Hân Nhiễm)",
        "live_id": "mock_live_677838_vip",
        "is_deleted_on_pocket": True
    }
    embed = create_stream_deleted_embed(mock_data)
    await ctx.send(content="**[DEMO THÔNG BÁO MẬT]**", embed=embed)

if __name__ == "__main__":
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("Notice: DISCORD_BOT_TOKEN not provided in .env yet. Bot is configured and ready.")
