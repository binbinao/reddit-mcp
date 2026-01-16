# Reddit MCP服务器 - 配置指南

> 🎯 完整的Reddit API配置和MCP服务器设置指南

## 📋 目录

1. [环境要求](#环境要求)
2. [Reddit应用注册](#reddit应用注册)
3. [环境变量配置](#环境变量配置)
4. [安装和测试](#安装和测试)
5. [MCP客户端配置](#mcp客户端配置)
6. [常见问题](#常见问题)

---

## 环境要求

### 必需软件

- **Python**: 3.11 或更高版本
  ```bash
  python --version
  ```

- **pip**: Python包管理器
  ```bash
  pip --version
  ```

### 可选工具

- **uv**: 更快的Python包管理器（推荐）
  ```bash
  # macOS/Linux
  curl -LsSf https://astral.sh/uv/install.sh | sh

  # Windows (PowerShell)
  powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```

---

## Reddit应用注册

这是最重要的一步！你需要创建一个Reddit开发者应用来获取API凭证。

### 步骤1: 登录Reddit

访问 [Reddit](https://www.reddit.com/) 并登录你的账号。

如果你没有账号，需要先注册一个。注意：
- Reddit账号需要满足一定的年龄要求（通常是几天的注册时间）
- 某些功能可能需要邮箱验证

### 步骤2: 创建Reddit应用

1. 访问 [Reddit应用偏好设置页面](https://www.reddit.com/prefs/apps)

2. 向下滚动到页面底部的 **"developed apps"** 部分

3. 点击 **"create another app..."** 或 **"create app"** 按钮

4. 填写应用信息：

   - **name**: 随便起个名字，例如 `reddit-mcp-server`
   - **type**: ⚠️ **必须选择 `script`**（这非常重要！）
   - **description**: 可选，例如 "MCP server for accessing Reddit data"
   - **about url**: 可选，可以填你的GitHub仓库链接或留空
   - **redirect uri**: ⚠️ **留空**（对于script类型应用，这个字段不重要）

5. 点击 **"create app"** 按钮

### 步骤3: 获取凭证

创建成功后，你会看到应用详情页面。你需要找到以下信息：

#### 🔑 Client ID

- 位置：应用名称下方的一行14字符的字符串
- 例如：`p1z9q8r7s6t5u4v`
- ⚠️ 注意：不要与"app id"混淆！

#### 🔐 Client Secret

- 位置：紧挨着 "secret" 文字旁边的27字符字符串
- 例如：`abcdEFGH1234ijklMNOP5678qrst`
- 点击 "secret" 旁边的眼睛图标可以显示/隐藏

#### 👤 用户名和密码

- 使用你自己的Reddit账号凭证
- 用户名区分大小写
- 确保你知道正确的密码

### 步骤4: 记录凭证

将以下信息记录下来（建议使用密码管理器）：

```
Client ID:        ___________ (14字符)
Client Secret:    ___________ (27字符)
Username:         ___________ (你的Reddit用户名)
Password:         ___________ (你的Reddit密码)
```

---

## 环境变量配置

### 方法1: 使用 .env 文件（推荐）

1. 在项目根目录下，复制 `.env.example` 文件：

   ```bash
   cp .env.example .env
   ```

2. 编辑 `.env` 文件，填入你的Reddit凭证：

   ```env
   # Reddit应用客户端ID（14字符的字符串）
   REDDIT_CLIENT_ID=p1z9q8r7s6t5u4v

   # Reddit应用客户端密钥（27字符的字符串）
   REDDIT_CLIENT_SECRET=abcdEFGH1234ijklMNOP5678qrst

   # 用户代理字符串（格式：script:your_app_name:version:your_username）
   REDDIT_USER_AGENT=script:reddit-mcp:1.0.0:your_reddit_username

   # 你的Reddit用户名
   REDDIT_USERNAME=your_reddit_username

   # 你的Reddit密码
   REDDIT_PASSWORD=your_reddit_password
   ```

   ⚠️ **重要提示**：
   - 不要在值中添加额外的空格
   - 不要添加引号或括号
   - 用户名和密码要准确（区分大小写）

3. ⚠️ 安全提醒：
   - `.env` 文件包含敏感信息，**不要**提交到Git仓库
   - 项目已配置 `.gitignore` 文件，会自动忽略 `.env`

---

## 安装和测试

### 步骤1: 创建虚拟环境

```bash
# 在项目根目录下

# 方法1: 使用uv（推荐，速度更快）
uv venv

# 方法2: 使用传统方法
python3 -m venv .venv
```

### 步骤2: 激活虚拟环境

```bash
# macOS/Linux
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Windows (Command Prompt)
.venv\Scripts\activate.bat
```

激活成功后，命令行提示符通常会显示 `(.venv)`。

### 步骤3: 安装依赖

```bash
pip install -r requirements.txt
```

如果使用uv，可以更快：

```bash
uv pip install -r requirements.txt
```

### 步骤4: 测试连接

```bash
python src/reddit_mcp/test_connection.py
```

**预期输出**：

```
============================================================
🧪 Reddit MCP Server - 连接测试
============================================================

[1/4] 测试环境变量加载...
✅ 环境变量加载成功

[2/4] 测试Reddit客户端初始化...
✅ Reddit客户端初始化成功
   用户代理: script:reddit-mcp:1.0.0:your_username

[3/4] 测试API连接...
✅ API连接成功
   当前用户: your_username

[4/4] 获取用户详细信息...
   - 用户名: your_username
   - Link Karma: 1234
   - Comment Karma: 567
   - 总Karma: 1801
   - 注册时间: 1234567890 (Unix时间戳)
   - Gold用户: False
   - 已验证邮箱: True

============================================================
🎉 所有测试通过！Reddit API连接正常！
============================================================
```

### 步骤5: 运行示例（可选）

```bash
python examples/basic_usage.py
```

这个脚本会演示所有可用的功能。

---

## MCP客户端配置

### 配置Claude Desktop

要在Claude Desktop中使用这个MCP服务器：

#### macOS/Linux

1. 打开配置文件：
   ```
   ~/Library/Application Support/Claude/claude_desktop_config.json
   ```

2. 编辑文件，添加以下内容：

   ```json
   {
     "mcpServers": {
       "reddit": {
         "command": "python",
         "args": ["/absolute/path/to/reddit-mcp/src/reddit_mcp/server.py"],
         "env": {
           "REDDIT_CLIENT_ID": "your_client_id_here",
           "REDDIT_CLIENT_SECRET": "your_client_secret_here",
           "REDDIT_USER_AGENT": "script:reddit-mcp:1.0.0:your_username",
           "REDDIT_USERNAME": "your_username",
           "REDDIT_PASSWORD": "your_password"
         }
       }
     }
   }
   ```

   ⚠️ **注意**：
   - 将 `/absolute/path/to/reddit-mcp/` 替换为你的项目实际路径
   - 填入你从Reddit应用获取的凭证
   - 路径在macOS上可以使用绝对路径：`/Users/yourname/GitHub/reddit-mcp/src/reddit_mcp/server.py`

3. 保存文件并重启Claude Desktop

#### Windows

1. 打开配置文件：
   ```
   %APPDATA%\Claude\claude_desktop_config.json
   ```

2. 编辑文件（内容同上，但路径使用Windows格式）：
   ```json
   {
     "mcpServers": {
       "reddit": {
         "command": "python",
         "args": ["C:\\Users\\yourname\\GitHub\\reddit-mcp\\src\\reddit_mcp\\server.py"],
         "env": {
           "REDDIT_CLIENT_ID": "your_client_id_here",
           "REDDIT_CLIENT_SECRET": "your_client_secret_here",
           "REDDIT_USER_AGENT": "script:reddit-mcp:1.0.0:your_username",
           "REDDIT_USERNAME": "your_username",
           "REDDIT_PASSWORD": "your_password"
         }
       }
     }
   }
   ```

3. 保存文件并重启Claude Desktop

### 配置其他MCP客户端

如果你使用其他支持MCP的客户端，配置方式类似：
- 确保指定正确的Python解释器路径
- 提供所有必需的环境变量
- 使用 `server.py` 作为入口点

---

## 常见问题

### ❌ 问题1: 认证失败 (401 Unauthorized)

**错误消息**：
```
认证失败：401 Unauthorized
```

**可能原因**：
1. Client ID或Client Secret错误
2. 用户名或密码错误
3. Reddit应用类型不是 `script`
4. 环境变量中有额外的空格

**解决方案**：
1. 检查Reddit应用类型，确保选择的是 `script` 而不是 `web` 或其他类型
2. 重新创建Reddit应用并复制凭证（确保没有复制空格）
3. 检查用户名和密码是否正确（区分大小写）
4. 检查 `.env` 文件，确保没有多余空格或引号

### ❌ 问题2: 找不到模块错误

**错误消息**：
```
ModuleNotFoundError: No module named 'mcp'
```

**解决方案**：
1. 确保已激活虚拟环境：
   ```bash
   source .venv/bin/activate  # macOS/Linux
   .venv\Scripts\activate      # Windows
   ```

2. 重新安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

3. 确认使用正确的Python解释器：
   ```bash
   which python  # macOS/Linux
   where python  # Windows
   ```

### ❌ 问题3: 环境变量错误

**错误消息**：
```
缺少必需的环境变量: REDDIT_CLIENT_ID
```

**解决方案**：
1. 确认 `.env` 文件存在于项目根目录
2. 检查文件名是否正确（`.env` 不是 `.env.example`）
3. 确认所有必需的环境变量都已配置

### ❌ 问题4: 网络连接错误

**错误消息**：
```
网络连接错误
```

**解决方案**：
1. 检查网络连接是否正常
2. 尝试访问 https://www.reddit.com 确保可以连接
3. 检查防火墙或代理设置
4. 如果使用VPN，尝试切换服务器或关闭VPN

### ❌ 问题5: Claude Desktop无法连接MCP服务器

**解决方案**：
1. 检查配置文件路径是否正确
2. 确认Python路径正确（使用完整路径）
3. 检查环境变量是否正确配置
4. 重启Claude Desktop
5. 查看Claude Desktop的日志文件以获取详细错误信息

### ⚠️ 问题6: Reddit API速率限制

**错误消息**：
```
请求太频繁，已达到Reddit API速率限制
```

**说明**：
Reddit API有速率限制（通常为60秒内最多600次请求）。

**解决方案**：
1. 不需要手动处理，PRAW会自动等待并重试
2. 如果频繁遇到，考虑减少请求频率
3. 使用分页而非一次性获取大量数据

---

## 下一步

配置完成后，你可以：

1. **运行测试**：验证所有功能正常
   ```bash
   python src/reddit_mcp/test_connection.py
   python examples/basic_usage.py
   ```

2. **在Claude Desktop中使用**：
   - 打开Claude Desktop
   - 尝试询问关于Reddit的问题
   - 例如："获取r/python的热门帖子"或"搜索关于AI的帖子"

3. **探索MCP工具**：
   - `check_connection` - 检查连接状态
   - `get_current_user` - 获取当前用户信息
   - `get_subreddit_posts` - 获取子版块帖子
   - `search_posts` - 搜索帖子
   - 等等...

---

## 📚 更多资源

- [Reddit API文档](https://www.reddit.com/dev/api/)
- [PRAW文档](https://praw.readthedocs.io/)
- [MCP协议文档](https://modelcontextprotocol.io/)
- [项目GitHub仓库](https://github.com/yourusername/reddit-mcp)

---

## 🆘 需要帮助？

如果遇到问题：
1. 查看本指南的"常见问题"部分
2. 检查项目的 [GitHub Issues](https://github.com/yourusername/reddit-mcp/issues)
3. 提交新的Issue，附上详细的错误信息

祝使用愉快！🎉
