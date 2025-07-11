#!/bin/bash

# 检查是否设置了API密钥
if [ -z "$X_API_KEY" ]; then
    echo "❌ 请先设置API密钥："
    echo "export X_API_KEY='xxx'"
    exit 1
fi

# 运行Python脚本
python3 get_twitter_info.py