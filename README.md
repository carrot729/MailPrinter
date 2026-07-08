# Epson Connect Virtual Printer Bridge

CUPS 虚拟打印机 Docker 容器，通过 IPP 协议接收打印任务，自动转发到 Epson Connect 远程打印机。

## 架构

```
客户端 --[IPP]--> CUPS (port 631) --> ghostscript (PS→PDF) --> Epson Connect API --> 打印机
```

## 前置条件

### 1. 注册 Epson Connect 开发者账号

1. 访问 https://developer.epsonconnect.com 注册开发者账号
2. 创建应用，获取以下凭证：
   - `client_id`
   - `client_secret`
   - `api_key`
3. 设置 redirect URI 为 `http://localhost:8080/callback`
4. 在 Epson Connect 中注册你的打印机

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填入凭证：

```bash
cp .env.example .env
# 编辑 .env 填入你的凭证
```

## 快速开始

### 使用 Dummy 环境测试（无需真实打印机）

```bash
# 使用 Epson 提供的 dummy API 服务器
EPSON_CLIENT_ID=test EPSON_CLIENT_SECRET=test EPSON_API_KEY=test \
EPSON_API_BASE=https://dummy-api.epsonconnect.com/api/2 \
docker compose up --build
```

### 使用真实环境

```bash
# 填入真实凭证后
docker compose up --build
```

## 首次授权

首次启动时，容器会打印授权 URL：

```
============================================================
EPSON CONNECT AUTHORIZATION REQUIRED
============================================================

Open this URL in your browser:

  https://auth.epsonconnect.com/auth/authorize?response_type=code&client_id=YOUR_CLIENT_ID&redirect_uri=http://localhost:8080/callback&scope=device

Waiting for callback on port 8080...
```

在浏览器中打开该 URL，登录 Epson 账户并授权。授权完成后，token 会自动保存到 Docker volume 中，后续启动无需重复授权。

## 使用方式

### 命令行打印

```bash
# 打印 PDF 文件
lp -d EpsonConnect test.pdf

# 指定打印参数
lp -d EpsonConnect \
   -o media=a4 \
   -o ColorModel=Gray \
   -o Copies=2 \
   -o sides=two-sided-long-edge \
   document.pdf
```

### 从其他应用打印

在应用的打印设置中添加网络打印机：
- 协议：IPP
- 地址：`ipp://<容器IP>:631/printers/EpsonConnect`

## 支持的 IPP 打印参数

| IPP 选项 | 示例值 | 说明 |
|---------|--------|------|
| `media` | `a4`, `a3`, `letter` | 纸张大小 |
| `ColorModel` | `RGB`, `Gray` | 彩色/灰度 |
| `Copies` | `1`-`99` | 打印份数 |
| `sides` | `one-sided`, `two-sided-long-edge` | 单/双面 |
| `MediaType` | `Plain`, `Photo` | 纸张类型 |
| `Resolution` | `300dpi`, `600dpi` | 打印质量 |

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `EPSON_CLIENT_ID` | OAuth2 Client ID | (必填) |
| `EPSON_CLIENT_SECRET` | OAuth2 Client Secret | (必填) |
| `EPSON_API_KEY` | API Key | (必填) |
| `EPSON_API_BASE` | API 地址 | `https://api.epsonconnect.com/api/2` |
| `EPSON_AUTH_URL` | 认证地址 | `https://auth.epsonconnect.com/auth` |
| `UPLOAD_BASE` | 上传地址 | `https://upload.epsonconnect.com` |
| `REDIRECT_URI` | OAuth 回调地址 | `http://localhost:8080/callback` |
| `DEFAULT_PRINT_MODE` | 默认打印模式 | `document` |
| `DEFAULT_PAPER_SIZE` | 默认纸张 | `ps_a4` |
| `DEFAULT_COLOR_MODE` | 默认颜色 | `color` |

## Epson Connect API 流程

1. **创建打印作业** — `POST /printing/jobs` → 获取 jobId + uploadUri
2. **上传文件** — `POST https://upload.epsonconnect.com/data?Key=xxx&File=1.pdf`
3. **触发打印** — `POST /printing/jobs/{jobId}/print`

支持的文件格式：PDF, JPEG, PNG（最大 20MB）

## 目录结构

```
MailPrinter/
├── Dockerfile
├── docker-compose.yml
├── cups/cupsd.conf              # CUPS 配置
├── ppd/EpsonConnect.ppd         # 虚拟打印机 PPD
├── backend/epson-bridge         # CUPS 自定义 backend
├── app/
│   ├── config.py                # 配置管理
│   ├── auth.py                  # OAuth2 认证
│   ├── epson_api.py             # Epson Connect API 客户端
│   └── upload.py                # 打印任务处理
├── scripts/
│   ├── start.sh                 # 容器启动脚本
│   └── setup_printer.sh         # 打印机注册脚本
└── README.md
```

## 故障排查

```bash
# 查看容器日志
docker compose logs -f

# 检查 CUPS 状态
docker compose exec epson-bridge lpstat -p EpsonConnect -l

# 检查 token 状态
docker compose exec epson-bridge cat /data/tokens.json

# 手动测试打印
docker compose exec epson-bridge lp -d EpsonConnect /path/to/test.pdf
```
