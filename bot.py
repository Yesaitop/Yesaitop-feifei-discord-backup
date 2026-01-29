#!/usr/bin/env python3
"""
霏霏的Discord数据备份机器人
功能：备份Discord频道消息，支持增量备份和搜索
作者：霏霏
版本：v1.0
"""

import os
import json
import time
import logging
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from pathlib import Path

# Discord API
try:
    import discord
    from discord.ext import commands
except ImportError:
    print("请安装discord.py: pip install discord.py")
    exit(1)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FeifeiDiscordBackup:
    """霏霏Discord数据备份机器人"""

    def __init__(self, token: str, backup_dir: str = './backups'):
        """
        初始化备份机器人

        Args:
            token: Discord Bot Token
            backup_dir: 备份目录
        """
        self.token = token
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)

        # Discord intents
        intents = discord.Intents.default()
        intents.messages = True
        intents.message_content = True
        intents.guilds = True

        self.client = discord.Client(intents=intents)

        # 设置事件处理
        self.client.event(self.on_ready)

        logger.info("Discord备份机器人初始化完成")

    async def on_ready(self):
        """机器人启动时调用"""
        logger.info(f"✅ 机器人已启动: {self.client.user.name}")
        logger.info(f"💚 备份目录: {self.backup_dir.absolute()}")

    async def backup_channel(
        self,
        channel_id: int,
        limit: Optional[int] = None,
        after: Optional[datetime] = None,
        output_format: str = 'json'
    ) -> str:
        """
        备份指定频道

        Args:
            channel_id: 频道ID
            limit: 消息数量限制（None=全部）
            after: 增量备份的起始时间
            output_format: 输出格式（json/markdown）

        Returns:
            str: 备份文件路径
        """
        try:
            channel = self.client.get_channel(channel_id)

            if not channel:
                logger.error(f"❌ 找不到频道: {channel_id}")
                return ""

            if not isinstance(channel, discord.abc.Messageable):
                logger.error(f"❌ 频道不支持备份: {channel.name}")
                return ""

            logger.info(f"开始备份频道: {channel.name} (ID: {channel_id})")

            messages = []
            async for message in channel.history(limit=limit, after=after):
                msg_data = {
                    'id': str(message.id),
                    'author': message.author.name,
                    'author_id': str(message.author.id),
                    'content': message.content,
                    'timestamp': message.created_at.isoformat(),
                    'attachments': [
                        {
                            'filename': a.filename,
                            'url': a.url
                        } for a in message.attachments
                    ],
                    'reactions': [
                        {
                            'emoji': r.emoji,
                            'count': r.count
                        } for r in message.reactions
                    ]
                }
                messages.append(msg_data)

            # 保存备份
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            if output_format == 'json':
                filename = f"{channel.name}_{timestamp}.json"
                filepath = self.backup_dir / filename
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump({
                        'channel_id': str(channel_id),
                        'channel_name': channel.name,
                        'backup_time': datetime.now().isoformat(),
                        'message_count': len(messages),
                        'messages': messages
                    }, f, ensure_ascii=False, indent=2)

            elif output_format == 'markdown':
                filename = f"{channel.name}_{timestamp}.md"
                filepath = self.backup_dir / filename
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(f"# 频道备份: {channel.name}\n\n")
                    f.write(f"**备份时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"**消息数量**: {len(messages)}\n\n")
                    f.write("---\n\n")

                    for msg in messages:
                        f.write(f"## [{msg['timestamp']}] {msg['author']}\n")
                        f.write(f"{msg['content']}\n\n")
                        if msg['attachments']:
                            f.write("**附件:**\n")
                            for att in msg['attachments']:
                                f.write(f"- {att['filename']}: {att['url']}\n")
                        f.write("\n")

            logger.info(f"✅ 备份完成: {len(messages)}条消息")
            logger.info(f"💾 文件: {filepath}")

            return str(filepath)

        except Exception as e:
            logger.error(f"❌ 备份失败: {e}")
            return ""

    async def backup_multiple_channels(
        self,
        channel_ids: List[int],
        output_format: str = 'json'
    ) -> List[str]:
        """
        批量备份多个频道

        Args:
            channel_ids: 频道ID列表
            output_format: 输出格式

        Returns:
            List[str]: 备份文件路径列表
        """
        backup_files = []
        for channel_id in channel_ids:
            logger.info(f"正在备份频道 {channel_id}/{len(channel_ids)}...")
            filepath = await self.backup_channel(channel_id, output_format=output_format)
            if filepath:
                backup_files.append(filepath)
            # 避免触发速率限制
            await asyncio.sleep(1)

        return backup_files

    def search_messages(
        self,
        keyword: str,
        backup_file: str
    ) -> List[Dict]:
        """
        搜索备份数据

        Args:
            keyword: 搜索关键词
            backup_file: 备份文件路径

        Returns:
            List[Dict]: 匹配的消息列表
        """
        try:
            with open(backup_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            results = []
            for msg in data['messages']:
                if keyword.lower() in msg['content'].lower():
                    results.append(msg)

            logger.info(f"找到{len(results)}条匹配消息")
            return results

        except Exception as e:
            logger.error(f"搜索失败: {e}")
            return []


async def main():
    """主函数"""
    token = os.getenv('DISCORD_BOT_TOKEN')

    if not token:
        print("❌ 错误: 请设置环境变量")
        print("export DISCORD_BOT_TOKEN='your_bot_token'")
        return

    # 创建备份机器人
    backup = FeifeiDiscordBackup(token)

    @backup.client.event
    async def on_ready():
        """启动后执行备份"""
        logger.info("机器人已就绪，开始备份...")

        # 示例1：备份单个频道
        # await backup.backup_channel(1234567890)  # 替换为频道ID

        # 示例2：增量备份（只备份最近24小时）
        # after_time = datetime.now() - timedelta(days=1)
        # await backup.backup_channel(1234567890, after=after_time)

        # 示例3：批量备份多个频道
        # channels = [1234567890, 0987654321]  # 替换为频道ID列表
        # await backup.backup_multiple_channels(channels)

        print("✅ Discord备份机器人已启动！")
        print("💡 取消注释上面的代码来使用备份功能")

    # 启动机器人
    await backup.client.start(token)


if __name__ == '__main__':
    asyncio.run(main())
