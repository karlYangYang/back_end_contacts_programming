# Contact Management System - Backend

通讯录管理系统后端 API 服务

## 项目简介

这是一个基于 Flask 开发的 RESTful API 后端服务，为通讯录管理系统提供完整的数据接口支持。系统支持用户认证、联系人管理、分组管理和搜索功能。

## 主要功能

- **用户认证**
  - 用户注册
  - 用户登录/登出
  - Session 会话管理
  - 密码加密存储

- **联系人管理**
  - 添加联系人
  - 查询联系人列表
  - 更新联系人信息
  - 删除联系人
  - 搜索联系人（支持姓名、电话、职务）

- **分组管理**
  - 查询分组列表
  - 添加自定义分组
  - 删除分组（联系人自动移至"未分组"）
  - 统计每个分组的联系人数量

## 技术栈

- **Web 框架**: Flask 2.x
- **数据库**: MySQL 8.0
- **数据库驱动**: PyMySQL
- **跨域处理**: Flask-CORS
- **密码加密**: Werkzeug Security
- **Python 版本**: Python 3.7+

## 项目结构

```
Back-end/
├── app.py              # 主应用程序入口
└── README.md           # 项目文档
```

## 环境要求

- Python 3.7 或更高版本
- MySQL 8.0 或更高版本
- pip (Python 包管理器)

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd Back-end
```

### 2. 创建虚拟环境（推荐）

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

### 3. 安装依赖

```bash
pip install flask flask-cors pymysql werkzeug
```

或者创建 `requirements.txt` 文件：

```txt
Flask==2.3.0
flask-cors==4.0.0
PyMySQL==1.1.0
Werkzeug==2.3.0
```

然后安装：

```bash
pip install -r requirements.txt
```

### 4. 配置数据库

在 MySQL 中创建数据库：

```sql
CREATE DATABASE contacts_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

修改 `app.py` 中的数据库配置：

```python
DB_USER = "root"           # 你的 MySQL 用户名
DB_PASSWORD = "your_password"  # 你的 MySQL 密码
DB_HOST = "localhost"
DB_PORT = 3306
DB_NAME = "contacts_db"
```

### 5. 启动服务

```bash
python app.py
```

服务将在 `http://localhost:5000` 启动。首次运行会自动创建数据库表并初始化默认分组。

## API 文档

### 基础信息

- **Base URL**: `http://localhost:5000/api`
- **Content-Type**: `application/json`
- **跨域支持**: 已启用 CORS

### 用户认证接口

#### 注册用户

```http
POST /api/register
Content-Type: application/json

{
  "username": "testuser",
  "password": "password123"
}
```

**响应**：
```json
{
  "message": "注册成功！",
  "username": "testuser"
}
```

#### 用户登录

```http
POST /api/login
Content-Type: application/json

{
  "username": "testuser",
  "password": "password123"
}
```

**响应**：
```json
{
  "message": "登录成功！",
  "username": "testuser"
}
```

#### 用户登出

```http
POST /api/logout
```

#### 检查登录状态

```http
GET /api/check-auth
```

**响应**：
```json
{
  "authenticated": true,
  "username": "testuser"
}
```

### 联系人管理接口

#### 获取联系人列表

```http
GET /api/contacts
GET /api/contacts?group_name=家人
```

**响应**：
```json
{
  "contacts": [
    {
      "id": 1,
      "name": "张三",
      "phone": "13800138000",
      "position": "经理",
      "group_name": "同事"
    }
  ]
}
```

#### 添加联系人

```http
POST /api/contacts
Content-Type: application/json

{
  "name": "张三",
  "phone": "13800138000",
  "position": "经理",
  "group_name": "同事"
}
```

#### 更新联系人

```http
PUT /api/contacts/{contact_id}
Content-Type: application/json

{
  "name": "张三",
  "phone": "13800138001",
  "position": "总经理",
  "group_name": "同事"
}
```

#### 删除联系人

```http
DELETE /api/contacts/{contact_id}
```

#### 搜索联系人

```http
GET /api/contacts/search?keyword=张
GET /api/contacts/search?keyword=138&group_name=同事
```

**响应**：
```json
{
  "contacts": [...],
  "count": 5
}
```

### 分组管理接口

#### 获取分组列表

```http
GET /api/groups
```

**响应**：
```json
{
  "groups": [
    {
      "id": 1,
      "name": "未分组",
      "count": 5,
      "created_at": "2024-01-01 00:00:00"
    }
  ]
}
```

#### 添加分组

```http
POST /api/groups
Content-Type: application/json

{
  "name": "客户"
}
```

#### 删除分组

```http
DELETE /api/groups/{group_id}
```

注意："未分组" 不能被删除。删除分组时，该分组下的所有联系人将自动移至"未分组"。

## 数据库表结构

### users 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键，自增 |
| username | VARCHAR(50) | 用户名，唯一 |
| password_hash | VARCHAR(255) | 加密后的密码 |
| created_at | TIMESTAMP | 创建时间 |

### contact 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键，自增 |
| name | VARCHAR(80) | 联系人姓名 |
| phone | VARCHAR(50) | 电话号码 |
| position | VARCHAR(100) | 职务 |
| group_name | VARCHAR(50) | 分组名称 |

### contact_group 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键，自增 |
| name | VARCHAR(50) | 分组名称，唯一 |
| created_at | TIMESTAMP | 创建时间 |

## 安全性

- 密码使用 Werkzeug 的 `generate_password_hash` 进行加密存储
- Session 使用随机生成的 secret_key
- 所有 API 接口已启用 CORS，支持跨域请求
- 使用 PyMySQL 参数化查询防止 SQL 注入

## 错误处理

API 返回标准的 HTTP 状态码：

- `200` - 请求成功
- `201` - 创建成功
- `400` - 请求参数错误
- `401` - 未授权/认证失败
- `404` - 资源不存在
- `500` - 服务器内部错误

错误响应格式：
```json
{
  "error": "错误信息描述"
}
```

## 开发建议

### 调试模式

开发时，Flask 已配置为 debug 模式：
```python
app.run(debug=True, port=5000)
```

生产环境部署时，建议：
- 设置 `debug=False`
- 使用 Gunicorn 或 uWSGI 等 WSGI 服务器
- 配置环境变量管理敏感信息

### 数据库连接池

当前使用简单的连接方式，生产环境建议使用连接池：
```python
from DBUtils.PooledDB import PooledDB
```

## 故障排查

### 常见问题

1. **数据库连接失败**
   - 检查 MySQL 是否正在运行
   - 验证数据库配置信息是否正确
   - 确认数据库用户权限

2. **端口被占用**
   - 修改 `app.run()` 中的 port 参数
   - 或停止占用 5000 端口的其他进程

3. **跨域请求失败**
   - 检查前端请求是否携带 `withCredentials: true`
   - 确认 CORS 配置正确

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue。

