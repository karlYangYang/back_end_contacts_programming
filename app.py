import pymysql
from flask import Flask, request, jsonify, session
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

# 数据库配置
DB_USER = "root"
DB_PASSWORD = "200312ABcd#"
DB_HOST = "localhost"
DB_PORT = 3306 
DB_NAME = "contacts_db"

# 初始化Flask应用
app = Flask(__name__)
# 使用固定的密钥，避免服务器重启后session失效
# 生产环境应该从环境变量读取
app.secret_key = 'your-secret-key-here-change-in-production'
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

# 连接数据库
def get_db_connection():
    connection = pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )
    return connection

# 初始化数据库表
def init_database():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS contact (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(80) NOT NULL,
            phone VARCHAR(50) NOT NULL,
            position VARCHAR(100) DEFAULT '',
            group_name VARCHAR(50) DEFAULT '未分组'
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)
        
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS contact_group (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(50) NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)
        
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)
        
        cursor.execute("SHOW COLUMNS FROM contact LIKE 'group_name'")
        if not cursor.fetchone():
            cursor.execute("ALTER TABLE contact ADD COLUMN group_name VARCHAR(50) DEFAULT '未分组'")
        
        default_groups = ['未分组', '家人', '同事', '朋友']
        for group in default_groups:
            cursor.execute("INSERT IGNORE INTO contact_group (name) VALUES (%s)", (group,))
        
        conn.commit()
        print("数据库初始化成功")
    except Exception as e:
        print(f"数据库初始化失败: {e}")
    finally:
        cursor.close()
        conn.close()

# 用户注册
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({'error': '缺少用户名或密码'}), 400
    
    username = data['username'].strip()
    password = data['password']
    
    if len(username) < 3:
        return jsonify({'error': '用户名至少需要3个字符'}), 400
    if len(password) < 6:
        return jsonify({'error': '密码至少需要6个字符'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            return jsonify({'error': '用户名已存在'}), 400
        
        password_hash = generate_password_hash(password)
        cursor.execute("INSERT INTO users (username, password_hash) VALUES (%s, %s)", 
                      (username, password_hash))
        conn.commit()
        
        return jsonify({'message': '注册成功！', 'username': username}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({'error': f'注册失败: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

# 用户登录
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({'error': '缺少用户名或密码'}), 400
    
    username = data['username']
    password = data['password']
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        
        if not user or not check_password_hash(user['password_hash'], password):
            return jsonify({'error': '用户名或密码错误'}), 401
        
        session['user_id'] = user['id']
        session['username'] = user['username']
        
        return jsonify({'message': '登录成功！', 'username': user['username']}), 200
    except Exception as e:
        return jsonify({'error': f'登录失败: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

# 用户登出
@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': '登出成功'}), 200

# 检查登录状态
@app.route('/api/check-auth', methods=['GET'])
def check_auth():
    if 'user_id' in session:
        return jsonify({'authenticated': True, 'username': session.get('username')}), 200
    return jsonify({'authenticated': False}), 200

# 添加联系人
@app.route('/api/contacts', methods=['POST'])
def add_contact():
    data = request.get_json()
    
    if not data or 'name' not in data or 'phone' not in data:
        return jsonify({'error': '缺少姓名或电话'}), 400
    
    name = data['name']
    phone = data['phone']
    position = data.get('position', '')
    group_name = data.get('group_name', '未分组')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("INSERT INTO contact (name, phone, position, group_name) VALUES (%s, %s, %s, %s)",
                      (name, phone, position, group_name))
        conn.commit()
        
        return jsonify({
            'message': '联系人添加成功',
            'contact': {'id': cursor.lastrowid, 'name': name, 'phone': phone, 
                       'position': position, 'group_name': group_name}
        }), 201
    except Exception as e:
        conn.rollback()
        return jsonify({'error': f'添加失败: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

# 获取所有联系人
@app.route('/api/contacts', methods=['GET'])
def get_all_contacts():
    group_name = request.args.get('group_name')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        if group_name:
            cursor.execute("SELECT * FROM contact WHERE group_name = %s ORDER BY id DESC", (group_name,))
        else:
            cursor.execute("SELECT * FROM contact ORDER BY id DESC")
        
        contacts = cursor.fetchall()
        return jsonify({'contacts': contacts}), 200
    except Exception as e:
        return jsonify({'error': f'查询失败: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

# 更新联系人
@app.route('/api/contacts/<int:contact_id>', methods=['PUT'])
def update_contact(contact_id):
    data = request.get_json()
    
    if not data:
        return jsonify({'error': '没有提供更新数据'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM contact WHERE id = %s", (contact_id,))
        contact = cursor.fetchone()
        
        if not contact:
            return jsonify({'error': '联系人不存在'}), 404
        
        name = data.get('name', contact['name'])
        phone = data.get('phone', contact['phone'])
        position = data.get('position', contact.get('position', ''))
        group_name = data.get('group_name', contact.get('group_name', '未分组'))
        
        cursor.execute("UPDATE contact SET name=%s, phone=%s, position=%s, group_name=%s WHERE id=%s",
                      (name, phone, position, group_name, contact_id))
        conn.commit()
        
        return jsonify({
            'message': '联系人更新成功',
            'contact': {'id': contact_id, 'name': name, 'phone': phone, 
                       'position': position, 'group_name': group_name}
        }), 200
    except Exception as e:
        conn.rollback()
        return jsonify({'error': f'更新失败: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

# 删除联系人
@app.route('/api/contacts/<int:contact_id>', methods=['DELETE'])
def delete_contact(contact_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM contact WHERE id = %s", (contact_id,))
        if not cursor.fetchone():
            return jsonify({'error': '联系人不存在'}), 404
        
        cursor.execute("DELETE FROM contact WHERE id = %s", (contact_id,))
        conn.commit()
        
        return jsonify({'message': '联系人删除成功'}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({'error': f'删除失败: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

# 搜索联系人
@app.route('/api/contacts/search', methods=['GET'])
def search_contacts():
    keyword = request.args.get('keyword', '').strip()
    group_name = request.args.get('group_name')
    
    if not keyword:
        return jsonify({'error': '搜索关键词不能为空'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        pattern = f"%{keyword}%"
        
        if group_name:
            cursor.execute("""SELECT * FROM contact 
                            WHERE (name LIKE %s OR phone LIKE %s OR position LIKE %s) 
                            AND group_name = %s ORDER BY id DESC""",
                         (pattern, pattern, pattern, group_name))
        else:
            cursor.execute("""SELECT * FROM contact 
                            WHERE name LIKE %s OR phone LIKE %s OR position LIKE %s 
                            ORDER BY id DESC""",
                         (pattern, pattern, pattern))
        
        contacts = cursor.fetchall()
        return jsonify({'contacts': contacts, 'count': len(contacts)}), 200
    except Exception as e:
        return jsonify({'error': f'搜索失败: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

# 获取所有分组
@app.route('/api/groups', methods=['GET'])
def get_all_groups():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT g.id, g.name, COUNT(c.id) as count
            FROM contact_group g
            LEFT JOIN contact c ON g.name = c.group_name
            GROUP BY g.id, g.name
            ORDER BY g.id ASC
        """)
        groups = cursor.fetchall()
        return jsonify({'groups': groups}), 200
    except Exception as e:
        return jsonify({'error': f'查询失败: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

# 添加分组
@app.route('/api/groups', methods=['POST'])
def add_group():
    data = request.get_json()
    
    if not data or 'name' not in data:
        return jsonify({'error': '缺少分组名称'}), 400
    
    name = data['name'].strip()
    
    if not name:
        return jsonify({'error': '分组名不能为空'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM contact_group WHERE name = %s", (name,))
        if cursor.fetchone():
            return jsonify({'error': '分组已存在'}), 400
        
        cursor.execute("INSERT INTO contact_group (name) VALUES (%s)", (name,))
        conn.commit()
        
        return jsonify({
            'message': '分组添加成功',
            'group': {'id': cursor.lastrowid, 'name': name, 'count': 0}
        }), 201
    except Exception as e:
        conn.rollback()
        return jsonify({'error': f'添加失败: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

# 删除分组
@app.route('/api/groups/<int:group_id>', methods=['DELETE'])
def delete_group(group_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM contact_group WHERE id = %s", (group_id,))
        group = cursor.fetchone()
        
        if not group:
            return jsonify({'error': '分组不存在'}), 404
        
        if group['name'] == '未分组':
            return jsonify({'error': '不能删除"未分组"'}), 400
        
        cursor.execute("UPDATE contact SET group_name = '未分组' WHERE group_name = %s", (group['name'],))
        cursor.execute("DELETE FROM contact_group WHERE id = %s", (group_id,))
        conn.commit()
        
        return jsonify({'message': '分组删除成功'}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({'error': f'删除失败: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    init_database()
    print("服务器启动在 http://localhost:5000")
    app.run(debug=True, port=5000)

