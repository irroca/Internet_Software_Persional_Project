# 部署文件夹

本文件夹包含项目的 Docker 容器化部署配置。

## 📁 文件结构

```
deploy/
├── docker-compose.yml    # Docker Compose 编排文件
├── Dockerfile.backend    # 后端 Dockerfile (Spring Boot)
├── Dockerfile.frontend   # 前端 Dockerfile (Vue + Nginx)
├── nginx.conf            # Nginx 配置文件
├── deploy.sh             # Linux/Mac 一键部署脚本
├── deploy.bat            # Windows 一键部署脚本
├── init-db/              # 数据库初始化脚本
│   ├── 01-schema.sql     # 表结构
│   └── 02-data.sql       # 初始数据
└── README.md             # 本说明文件
```

## 🚀 一键部署

### 前置条件

1. **必须**：获取阿里云百炼 API Key
   - 访问 https://dashscope.console.aliyun.com/
   - 创建 API Key

2. 设置环境变量：
   ```bash
   # Windows PowerShell
   $env:DASHSCOPE_API_KEY="sk-your-api-key-here"
   
   # Linux/Mac
   export DASHSCOPE_API_KEY="sk-your-api-key-here"
   ```

### Windows 用户

```powershell
cd deploy
$env:DASHSCOPE_API_KEY="sk-your-api-key"
docker-compose up -d --build
```

### Linux/Mac 用户

```bash
cd deploy
export DASHSCOPE_API_KEY="sk-your-api-key"
chmod +x deploy.sh
./deploy.sh
```

## 🌐 服务访问

部署完成后，可通过以下地址访问：

| 服务 | 地址 | 说明 |
|------|------|------|
| 前端 | http://localhost | Vue 应用 (Nginx) |
| 后端 API | http://localhost:8080/api | Spring Boot (用户认证/智能体CRUD) |
| AI 服务 | http://localhost:8001/api/ai | FastAPI (Qwen 模型调用) |
| phpMyAdmin | http://localhost:8081 | 数据库管理 |

## 👤 测试账号

| 用户名 | 密码 |
|--------|------|
| admin | 123456 |
| test | 123456 |
| demo | 123456 |

## 📝 常用命令

```bash
# 进入 deploy 目录
cd deploy

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f ai-service
docker-compose logs -f frontend
docker-compose logs -f mysql

# 重启服务
docker-compose restart

# 停止服务
docker-compose down

# 停止并删除数据卷（慎用，会清除数据库数据）
docker-compose down -v

# 重新构建镜像
docker-compose build --no-cache

# 重新部署
docker-compose down && docker-compose up -d --build
```

## ⚙️ 配置说明

### 环境变量

#### AI 服务（必须配置）

| 变量 | 说明 |
|------|------|
| `DASHSCOPE_API_KEY` | **必填** 阿里云百炼 API Key |

#### 后端服务

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `SPRING_DATASOURCE_URL` | - | 数据库连接地址 |
| `SPRING_DATASOURCE_USERNAME` | demo_user | 数据库用户名 |
| `SPRING_DATASOURCE_PASSWORD` | demo_pass_123 | 数据库密码 |
| `JWT_SECRET` | - | JWT 签名密钥 |
| `JWT_EXPIRATION` | 86400000 | Token 过期时间（毫秒）|

### 端口映射

| 服务 | 容器端口 | 主机端口 |
|------|----------|----------|
| 前端 (Nginx) | 80 | 80 |
| 后端 (Spring Boot) | 8080 | 8080 |
| AI 服务 (FastAPI) | 8001 | 8001 |
| MySQL | 3306 | 3306 |
| phpMyAdmin | 80 | 8081 |

如端口冲突，请修改 `docker-compose.yml` 中的端口映射。

## 🔧 故障排查

### 端口被占用

```bash
# Windows - 查看端口占用
netstat -ano | findstr :80
netstat -ano | findstr :8080
netstat -ano | findstr :8001
netstat -ano | findstr :3306

# Linux/Mac - 查看端口占用
lsof -i :80
lsof -i :8080
lsof -i :8001
lsof -i :3306
```

### 容器启动失败

```bash
# 查看详细日志
docker-compose logs backend
docker-compose logs ai-service
docker-compose logs mysql

# 进入容器调试
docker-compose exec backend sh
docker-compose exec ai-service sh
docker-compose exec mysql bash
```

### AI 服务调用失败

1. 确认 `DASHSCOPE_API_KEY` 已正确设置
2. 检查 AI 服务日志：`docker-compose logs ai-service`
3. 测试健康检查：`curl http://localhost:8001/health`

### 数据库连接失败

确保 MySQL 容器完全启动后再启动后端。可以查看 MySQL 健康状态：

```bash
docker-compose ps
# 确认 mysql 状态为 healthy
```

## 🏗️ 架构图

```
                    ┌─────────────────┐
                    │   用户浏览器     │
                    └────────┬────────┘
                             │
                             ▼ :80
                    ┌─────────────────┐
                    │     Nginx       │
                    │   (前端容器)     │
                    └────────┬────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
         ▼                   ▼                   ▼
   静态文件请求         /api/* 请求        /api/ai/* 请求
         │                   │                   │
         │                   ▼ :8080             ▼ :8001
         │          ┌─────────────────┐  ┌─────────────────┐
         │          │  Spring Boot   │  │    FastAPI      │
         │          │ (用户认证/CRUD) │  │  (AI对话服务)    │
         │          └────────┬────────┘  └────────┬────────┘
         │                   │                   │
         │                   └─────────┬─────────┘
         │                             │
         │                             ▼ :3306
         │                    ┌─────────────────┐
         │                    │     MySQL      │
         │                    │   (数据库)     │
         │                    └─────────────────┘
         │                             │
         │                             ▼
         │                    ┌─────────────────┐
         │                    │  Qwen API      │
         │                    │ (阿里云百炼)    │
         │                    └─────────────────┘
         │
         └─────────────────────────────────────────
```
