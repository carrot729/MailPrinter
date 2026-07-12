# Mail Printer — 邮件打印桥

CUPS 虚拟打印机 Docker 容器，通过 IPP 协议接收打印任务，将 PDF 文件作为邮件附件发送到打印机邮箱。

## 架构

```
客户端 --[IPP]--> CUPS (port 631) --> ghostscript (PS→PDF) --> SMTP 邮件 --> 打印机邮箱
```

## 适用场景

支持**邮件打印**的打印机，例如：
- **Epson Connect 打印机** — 将 PDF 发送到 `xxxxx@epsonconnect.com`
- **HP ePrint 打印机** — 将 PDF 发送到 `xxxxx@hpeprint.com`
- **Brother iPrint&Label** — 将 PDF 发送到打印机专用邮箱
- 其他支持邮件打印的打印机

## 前置条件

### 1. 准备发件邮箱

需要提供一个 SMTP 发件邮箱，推荐使用：

| 邮箱服务 | SMTP 服务器 | 端口 | 备注 |
|---------|------------|------|------|
| Gmail | `smtp.gmail.com` | 587 | 需开启两步验证并使用[应用专用密码](https://support.google.com/accounts/answer/185833) |
| Outlook | `smtp.office365.com` | 587 | 需使用应用专用密码 |
| QQ邮箱 | `smtp.qq.com` | 587 | 需开启 SMTP 服务获取授权码 |
| 163邮箱 | `smtp.163.com` | 587 | 需开启 SMTP 服务获取授权码 |

### 2. 获取打印机邮箱

登录打印机厂商的打印服务门户，找到分配给打印机的专用邮箱地址。

### 3. 配置环境变量

复制 `.env.example` 为 `.env` 并填入配置：

```bash
cp .env.example .env
# 编辑 .env 填入你的邮箱和打印机邮箱信息
```

## 快速开始

```bash
docker compose up --build
```

启动后，容器会自动验证 SMTP 连接是否正常。

## 使用方式

### 命令行打印

```bash
# 打印 PDF 文件
lp -d MailPrinter test.pdf

# 指定打印参数
lp -d MailPrinter \
   -o media=a4 \
   -o ColorModel=Gray \
   -o sides=two-sided-long-edge \
   document.pdf
```

### 从其他应用打印

在应用的打印设置中添加网络打印机：
- 协议：IPP
- 地址：`ipp://localhost:631/printers/MailPrinter`

## 支持的 IPP 打印参数

| IPP 选项 | 示例值 | 说明 |
|---------|--------|------|
| `media` | `a4`, `a3`, `letter` | 纸张大小 |
| `ColorModel` | `RGB`, `Gray` | 彩色/灰度 |
| `Copies` | `1`-`99` | 打印份数 |
| `sides` | `one-sided`, `two-sided-long-edge` | 单/双面 |

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `SMTP_HOST` | SMTP 服务器地址 | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP 端口 | `587` |
| `SMTP_USER` | SMTP 用户名（发件邮箱地址） | (必填) |
| `SMTP_PASS` | SMTP 密码/应用专用密码 | (必填) |
| `SMTP_USE_TLS` | 是否使用 TLS | `true` |
| `FROM_EMAIL` | 发件人邮箱地址 | (必填) |
| `TO_EMAIL` | 打印机邮箱地址 | (必填) |
| `SUBJECT_PREFIX` | 邮件主题前缀 | `[Print]` |

## 目录结构

```
MailPrinter/
├── Dockerfile
├── docker-compose.yml
├── cups/cupsd.conf              # CUPS 配置
├── ppd/MailPrinter.ppd          # 虚拟打印机 PPD
├── backend/mail-printer         # CUPS 自定义 backend
├── app/
│   ├── config.py                # 配置管理
│   ├── auth.py                  # SMTP 凭据验证
│   ├── email_sender.py          # 邮件发送模块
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
docker compose exec mail-printer lpstat -p MailPrinter -l

# 手动测试打印
docker compose exec mail-printer lp -d MailPrinter /path/to/test.pdf
```