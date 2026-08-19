# [step 1]>> 例如： API_KEY = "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" （此key无效）
API_KEY = "sk-此处填API密钥"

# [step 2]>> 改为True应用代理，如果直接在海外服务器部署，此处不修改
USE_PROXY = False
if USE_PROXY:
    # 填写格式是 [协议]://  [地址] :[端口]，填写之前不要忘记把USE_PROXY改成True，如果直接在海外服务器部署，此处不修改
    # 例如    "socks5h://localhost:11284"
    # [协议] 常见协议无非socks5h/http; 例如 v2**y 和 ss* 的默认本地协议是socks5h; 而cl**h 的默认本地协议是http
    # [地址] 懂的都懂，不懂就填localhost或者127.0.0.1肯定错不了（localhost意思是代理软件安装在本机上）
    # [端口] 在代理软件的设置里找。虽然不同的代理软件界面不一样，但端口号都应该在最显眼的位置上

    # 代理网络的地址，打开你的科学上网软件查看代理的协议(socks5/http)、地址(localhost)和端口(11284)
    proxies = { 
        #          [协议]://  [地址]  :[端口]
        "http":  "socks5h://localhost:11284", 
        "https": "socks5h://localhost:11284", 
    }
else:
    proxies = None


# [step 3]>> 以下配置可以优化体验，但大部分场合下并不需要修改
# 对话窗的高度
CHATBOT_HEIGHT = 1115

# 发送请求到OpenAI后，等待多久判定为超时
TIMEOUT_SECONDS = 25

# 网页的端口, -1代表随机端口
WEB_PORT = -1

# 网页服务监听的地址。"127.0.0.1"只允许本机访问（推荐）；"0.0.0.0"允许局域网/公网访问，此时务必配置AUTHENTICATION
SERVER_NAME = "127.0.0.1"

# 是否通过gradio的公网隧道(share链接)把服务暴露到互联网上。
# 警告：开启后任何拿到链接的人都能使用您的API_KEY，并能通过函数插件读取本机文件，请务必同时配置AUTHENTICATION
PUBLIC_SHARE = False

# 如果OpenAI不响应（网络卡顿、代理失败、KEY失效），重试的次数限制
MAX_RETRY = 2

# OpenAI模型选择是（gpt4现在只对申请成功的人开放）
LLM_MODEL = "gpt-3.5-turbo"

# OpenAI的API_URL
API_URL = "https://api.openai.com/v1/chat/completions"

# 设置并行使用的线程数
CONCURRENT_COUNT = 100

# 设置用户名和密码（相关功能不稳定，与gradio版本和网络都相关，如果本地使用不建议加这个）
AUTHENTICATION = [] # [("username", "password"), ("username2", "password2"), ...]

# 函数插件读取本地文件时，允许访问的额外目录（绝对路径）。默认只允许访问本项目所在目录（含上传目录private_upload）
# 例如 PLUGIN_PATH_WHITELIST = ["/home/me/my_projects"]
PLUGIN_PATH_WHITELIST = []

# 是否把完整的报错堆栈显示在网页上。开启会泄漏本机路径等信息，仅调试时使用，堆栈始终会写入gpt_log日志
SHOW_ERROR_TRACEBACK = False
