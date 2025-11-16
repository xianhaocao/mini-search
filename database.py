import sqlite3
import json
import datetime

# 数据库连接函数
def get_connection():
    """获取数据库连接"""
    conn = sqlite3.connect('search_engine.db')
    conn.row_factory = sqlite3.Row  # 允许通过列名访问
    return conn

def init_db():
    """初始化数据库，创建所有必要的表"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # 创建文档表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS document (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # 创建倒排索引表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS inverted_index (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        term TEXT NOT NULL,
        doc_ids TEXT NOT NULL,
        term_frequencies TEXT NOT NULL,
        document_frequencies INTEGER DEFAULT 0
    )
    ''')
    
    # 创建文档统计表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS document_stats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        doc_id INTEGER NOT NULL UNIQUE,
        total_terms INTEGER DEFAULT 0,
        unique_terms INTEGER DEFAULT 0,
        FOREIGN KEY (doc_id) REFERENCES document (id)
    )
    ''')
    
    # 创建索引以加速查询
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_inverted_term ON inverted_index (term)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_document_id ON document (id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_stats_doc_id ON document_stats (doc_id)')
    
    conn.commit()
    conn.close()
    print("Database tables created successfully")

# 获取数据库会话（保持原有函数接口以减少代码更改）
def get_session():
    # 为兼容性保留此函数，实际使用 get_connection
    return None

# 初始化数据库
init_db()

# 获取所有文档
def get_all_documents():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT * FROM document')
        documents = []
        for row in cursor.fetchall():
            # 将结果转换为类似对象的字典，方便现有代码使用
            document = dict(row)
            documents.append(document)
        return documents
    finally:
        conn.close()

# 根据 ID 获取文档
def get_document_by_id(doc_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT * FROM document WHERE id = ?', (doc_id,))
        row = cursor.fetchone()
        if row:
            # 将结果转换为类似对象的字典，方便现有代码使用
            return dict(row)
        return None
    finally:
        conn.close()

# 添加文档
def add_document(title, content):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'INSERT INTO document (title, content) VALUES (?, ?)',
            (title, content)
        )
        conn.commit()
        doc_id = cursor.lastrowid
        # 创建一个类似原始Document对象的字典返回
        return {"id": doc_id, "title": title, "content": content}
    finally:
        conn.close()

# 更新倒排索引
def update_inverted_index(term, doc_id, term_frequency):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # 查询是否已存在该词项的索引
        cursor.execute('SELECT * FROM inverted_index WHERE term = ?', (term,))
        row = cursor.fetchone()
        
        if not row:
            # 创建新的索引条目
            doc_ids = json.dumps([doc_id])
            term_frequencies = json.dumps({str(doc_id): term_frequency})
            cursor.execute(
                'INSERT INTO inverted_index (term, doc_ids, term_frequencies, document_frequencies) VALUES (?, ?, ?, ?)',
                (term, doc_ids, term_frequencies, 1)
            )
        else:
            # 更新现有索引条目
            doc_ids = json.loads(row['doc_ids'])
            term_frequencies = json.loads(row['term_frequencies'])
            
            if doc_id not in doc_ids:
                doc_ids.append(doc_id)
                new_document_frequencies = row['document_frequencies'] + 1
            else:
                new_document_frequencies = row['document_frequencies']
            
            term_frequencies[str(doc_id)] = term_frequency
            
            cursor.execute(
                'UPDATE inverted_index SET doc_ids = ?, term_frequencies = ?, document_frequencies = ? WHERE term = ?',
                (json.dumps(doc_ids), json.dumps(term_frequencies), new_document_frequencies, term)
            )
        
        conn.commit()
        
        # 返回更新后的索引信息
        cursor.execute('SELECT * FROM inverted_index WHERE term = ?', (term,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None
    finally:
        conn.close()

# 更新文档统计信息
def update_document_stats(doc_id, total_terms, unique_terms):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # 检查是否已存在统计信息
        cursor.execute('SELECT * FROM document_stats WHERE doc_id = ?', (doc_id,))
        row = cursor.fetchone()
        
        if row:
            # 更新现有记录
            cursor.execute(
                'UPDATE document_stats SET total_terms = ?, unique_terms = ? WHERE doc_id = ?',
                (total_terms, unique_terms, doc_id)
            )
        else:
            # 创建新记录
            cursor.execute(
                'INSERT INTO document_stats (doc_id, total_terms, unique_terms) VALUES (?, ?, ?)',
                (doc_id, total_terms, unique_terms)
            )
        conn.commit()
        
        # 返回更新后的统计信息
        cursor.execute('SELECT * FROM document_stats WHERE doc_id = ?', (doc_id,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None
    finally:
        conn.close()

# 获取词汇的倒排索引
def get_inverted_index(term):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT * FROM inverted_index WHERE term = ?', (term,))
        row = cursor.fetchone()
        if row:
            # 将结果转换为类似对象的字典
            result = dict(row)
            # 添加类似原始类的方法
            result['get_doc_ids'] = lambda: json.loads(result['doc_ids'])
            result['get_term_frequencies'] = lambda: json.loads(result['term_frequencies'])
            return result
        return None
    finally:
        conn.close()

# 获取文档统计信息
def get_document_stats(doc_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT * FROM document_stats WHERE doc_id = ?', (doc_id,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None
    finally:
        conn.close()

# 获取文档总数
def get_total_documents():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT COUNT(*) FROM document')
        return cursor.fetchone()[0]
    finally:
        conn.close()