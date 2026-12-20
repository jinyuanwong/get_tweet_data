#!/bin/bash

# 由 Python 入口检查所选服务的密钥
exec python3 get_twitter_info.py "$@"
