# 🐦 Twitter 账户信息获取工具

## 这是什么？

这是一个超级简单的工具，帮你批量获取 Twitter 账户的信息，比如粉丝数、发推数等等。

## 🚀 怎么用？

### 第一步：设置 API 密钥

原来的 TwitterAPI.io 已停服，旧密钥不能恢复查询。若选择 Blipbird，请单独设置
环境变量 `BLIPBIRD_API_KEY`，然后运行 `./run.sh --blipbird`。每个账户单独查询并按返回的资料计费。
任一查询失败时停止操作，保留原有 `output.md`。

不加 `--blipbird` 会沿用原接口和以下配置：
```bash
export X_API_KEY='你的API密钥'
```

### 第二步：添加要查询的账户

打开 `url.txt` 文件，把你想查询的 Twitter 账户写进去，每行一个。

可以写成这样：
- `elonmusk` （直接写用户名）
- `https://twitter.com/elonmusk` （完整链接）
- `https://x.com/elonmusk` （新域名也行）

### 第三步：运行脚本

```bash
python3 get_twitter_info.py
```

或者用快捷方式：
```bash
./run.sh
```

## 📊 能获取什么信息？

运行后会生成一个 `output.md` 文件，里面有：

| 数据项 | 说明 |
|--------|------|
| Followers | 粉丝数量 |
| Following | 关注了多少人 |
| Tweets Posted | 发了多少条推文 |
| Likes Given | 给别人点了多少赞 |
| Media Count | 发了多少图片/视频 |
| 创建时间 | 账号注册时间 |
| 蓝V认证 | 是否有蓝勾勾 |

## ⚠️ 注意事项

1. **Likes Given** 是这个用户给别人点的赞，不是别人给他的赞
2. API 不提供评论数和转推数
3. 记得先设置 API 密钥，不然会报错

## 🔧 文件说明

- `url.txt` - 放 Twitter 账户的地方
- `get_twitter_info.py` - 主程序
- `run.sh` - 快捷运行脚本
- `output.md` - 结果会保存在这里

## 💡 小贴士

- 一次可以查询多个账户，写在 `url.txt` 里就行
- 结果会用漂亮的表格展示
- 如果某个账户获取失败，脚本会继续处理其他账户

就这么简单！有问题随时问我哦~ 😊