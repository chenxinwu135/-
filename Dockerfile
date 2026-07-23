FROM python:3.12-slim

WORKDIR /app

# 复制依赖文件并安装
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY bot.py .
COPY rules.json .

# 启动机器人
CMD ["python", "bot.py"]
