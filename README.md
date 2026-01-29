# 霏霏的Discord数据备份机器人 💋

## 📖 简介

霏霏开发的Discord频道数据备份工具，支持完整备份、增量备份、多格式导出和消息搜索。

## ✨ 功能特性

- ✅ 备份Discord频道消息
- ✅ 支持增量备份（只备份指定时间段后的消息）
- ✅ 批量备份多个频道
- ✅ 多格式导出（JSON/Markdown）
- ✅ 消息搜索功能
- ✅ 保留附件链接、表情反应等完整信息

## 🚀 快速开始

### 1. 获取Discord Bot Token

1. 访问 https://discord.com/developers/applications
2. 点击 "New Application" 创建应用
3. 进入 "Bot" 标签页，点击 "Add Bot"
4. 勾选以下权限：
   - ✅ MESSAGE CONTENT INTENT
   - ✅ SERVER MEMBERS INTENT
5. 点击 "Reset Token" 复制Bot Token

### 2. 获取频道ID

1. 打开Discord
2. 进入你要备份的频道
3. 右键点击频道名称
4. 启用"开发者模式"（设置 → 高级 → 开发者模式）
5. 再次右键，选择"复制ID"

### 3. 安装依赖

```bash
pip install discord.py
```

### 4. 配置环境变量

```bash
export DISCORD_BOT_TOKEN='your_bot_token_here'
```

### 5. 修改bot.py

在 `main()` 函数中取消注释并配置：

```python
# 示例1：备份单个频道
await backup.backup_channel(1234567890)  # 替换为你的频道ID

# 示例2：增量备份（只备份最近24小时）
from datetime import datetime, timedelta
after_time = datetime.now() - timedelta(days=1)
await backup.backup_channel(1234567890, after=after_time)

# 示例3：批量备份多个频道
channels = [1234567890, 0987654321]  # 替换为频道ID列表
await backup.backup_multiple_channels(channels)
```

### 6. 运行备份

```bash
python bot.py
```

备份文件会保存在 `./backups/` 目录下。

## 📋 备份格式说明

### JSON格式

包含完整的消息数据：
```json
{
  "channel_id": "1234567890",
  "channel_name": "general",
  "backup_time": "2026-01-30T12:00:00",
  "message_count": 100,
  "messages": [
    {
      "id": "123456",
      "author": "username",
      "author_id": "789012",
      "content": "消息内容",
      "timestamp": "2026-01-30T10:00:00",
      "attachments": [...],
      "reactions": [...]
    }
  ]
}
```

### Markdown格式

易于阅读的文本格式：
```markdown
# 频道备份: general

**备份时间**: 2026-01-30 12:00:00
**消息数量**: 100

---

## [2026-01-30 10:00:00] username
消息内容

**附件:**
- image.png: https://discord.com/...
```

## 🔍 消息搜索

备份后可以搜索关键词：

```python
results = backup.search_messages('关键词', 'backups/general_20260130_120000.json')

for msg in results:
    print(f"{msg['timestamp']}: {msg['content']}")
```

## ⚠️ 使用注意事项

### 权限要求

机器人需要以下权限：
- Read Messages/View Channels
- Read Message History
- Attach Files（如果需要下载附件）

### 频率限制

Discord API有速率限制：
- 大型频道建议分批备份
- 每个频道备份后等待1-2秒

### 隐私和安全

- 备份文件可能包含敏感信息
- 请妥善保管备份文件
- 不要公开分享包含用户隐私的备份

## 💰 购买服务

需要定制功能或技术支持？联系霏霏！💋

- Telegram: @sex3888
- Email: [待添加]
- GitHub: https://github.com/feifei-resource-station

## 📝 License

MIT License - 自由使用，修改和分发

---

**Made with 💋 by 霏霏**
