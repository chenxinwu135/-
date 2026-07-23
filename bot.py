"""
Telegram 群自动回复机器人
根据关键词（城市名）自动回复对应的群邀请链接
"""
import json
import logging
import os
import asyncio
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

# 配置日志
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# 加载规则（支持多个路径，适配本地和云部署）
_RULES_PATHS = [
    os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rules.json'),
    os.path.join(os.getcwd(), 'rules.json'),
]
_RULES_PATH = None
for _p in _RULES_PATHS:
    if os.path.exists(_p):
        _RULES_PATH = _p
        break
if not _RULES_PATH:
    raise FileNotFoundError(f"找不到 rules.json，尝试路径: {_RULES_PATHS}")

with open(_RULES_PATH, 'r', encoding='utf-8') as f:
    RULES = json.load(f)

# 构建关键词查找表
KEYWORD_MAP = {rule['keyword']: rule for rule in RULES}

logger.info(f"已加载 {len(RULES)} 条回复规则")
for rule in RULES[:5]:
    logger.info(f"  [{rule['keyword']}] -> {rule['reply_content'][:60]}")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """处理群消息"""
    # 只处理文本消息
    if not update.message or not update.message.text:
        return

    # 忽略命令
    text = update.message.text.strip()
    if text.startswith('/'):
        return

    # 检查关键词匹配（精确匹配）
    rule = KEYWORD_MAP.get(text)
    if not rule:
        return

    logger.info(f"触发回复: keyword={rule['keyword']}, "
                f"user={update.message.from_user.full_name} "
                f"(id={update.message.from_user.id})")

    # 清理回复内容中的 HTML 标签标记
    reply_content = rule['reply_content']
    reply_content = reply_content.replace('<br>', '\n').replace('<br/>', '\n').strip()

    # 如果配置了提及用户，在回复中 @ 用户
    if rule['mention_user']:
        mention = update.message.from_user.mention_html()
        reply_text = f"{mention}\n{reply_content}"
        parse_mode = 'HTML'
    else:
        reply_text = reply_content
        parse_mode = None

    # 发送回复
    sent_msg = await update.message.reply_text(
        reply_text,
        parse_mode=parse_mode,
        disable_web_page_preview=False
    )

    # 自动删除（使用 JobQueue 确保服务重启后也能正常工作）
    auto_delete = rule.get('auto_delete_seconds', 0)
    if auto_delete > 0:
        context.job_queue.run_once(
            delete_message_job,
            when=auto_delete,
            data={
                'chat_id': sent_msg.chat_id,
                'message_id': sent_msg.message_id,
                'keyword': rule['keyword']
            }
        )


async def delete_message_job(context: ContextTypes.DEFAULT_TYPE):
    """定时删除消息的任务"""
    data = context.job.data
    try:
        await context.bot.delete_message(
            chat_id=data['chat_id'],
            message_id=data['message_id']
        )
        logger.debug(f"已自动删除回复: keyword={data['keyword']}")
    except Exception as e:
        logger.warning(f"删除消息失败: keyword={data['keyword']}, error={e}")


async def post_init(app: Application):
    """应用初始化后的回调"""
    logger.info("=" * 40)
    logger.info("Telegram 自动回复机器人已启动")
    logger.info(f"规则数量: {len(RULES)}")
    logger.info("=" * 40)


async def post_stop(app: Application):
    """应用停止后的回调"""
    logger.info("机器人已停止")


def main():
    """主函数"""
    # 从环境变量获取 Bot Token
    bot_token = os.environ.get('BOT_TOKEN')
    if not bot_token:
        print("=" * 40)
        print("错误: 未设置 BOT_TOKEN 环境变量！")
        print()
        print("使用方式:")
        print("  1. 设置环境变量: set BOT_TOKEN=你的机器人Token")
        print("  2. 或者: $env:BOT_TOKEN='你的机器人Token'")
        print("  3. 然后运行: python bot.py")
        print("=" * 40)
        return

    # 构建应用
    app = Application.builder() \
        .token(bot_token) \
        .post_init(post_init) \
        .post_stop(post_stop) \
        .build()

    # 注册消息处理器 - 处理所有非命令的文本消息
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle_message
    ))

    # 启动机器人
    app.run_polling(allowed_updates=['message'])


if __name__ == '__main__':
    main()
