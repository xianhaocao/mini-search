# Mini Search Engine

一个基于 Python、Flask、SQLite 和 TF-IDF 的简单搜索引擎实现。

## 技术栈

- **后端框架**: Flask 2.0.1
- **数据库**: SQLite（通过 SQLAlchemy ORM）
- **搜索引擎算法**: TF-IDF
- **自然语言处理**: NLTK
- **前端**: 简单 HTML/CSS/JavaScript

## 功能特性

- 文档索引功能
- 基于 TF-IDF 的全文搜索
- 搜索结果评分和排序
- Web 界面交互
- RESTful API 支持

## 安装与运行

### 1. 克隆项目

```bash
git clone <repository-url>
cd mini-search
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 运行应用

```bash
python app.py
```

应用将在 http://localhost:5000 启动。

## API 接口

### 搜索接口

```
POST /search
Content-Type: application/json

{
    "query": "your search query"
}
```

返回:
```json
[
    {
        "id": 1,
        "title": "Document Title",
        "snippet": "Document content snippet...",
        "score": 0.85
    }
]
```

### 索引文档接口

```
POST /api/index
Content-Type: application/json

{
    "title": "Document Title",
    "document": "Document content here..."
}
```

返回:
```json
{
    "status": "success",
    "message": "Document indexed successfully"
}
```

## 项目结构

```
mini-search/
├── app.py              # Flask 应用主入口
├── database.py         # 数据库模型和操作
├── search_engine.py    # TF-IDF 搜索引擎实现
├── requirements.txt    # 项目依赖
├── templates/
│   └── index.html      # 前端页面
└── search_engine.db    # SQLite 数据库文件（运行后生成）
```

## 搜索引擎原理

该搜索引擎使用 TF-IDF（Term Frequency-Inverse Document Frequency）算法计算文档与查询的相关性：

1. **词频 (TF)**: 衡量一个词在文档中出现的频率
2. **逆文档频率 (IDF)**: 衡量一个词对区分文档的重要性
3. **TF-IDF 分数**: TF × IDF，综合考虑词在当前文档中的重要性和在整个文档集合中的独特性

## 后续优化方向

- 添加文档上传功能
- 实现更高级的文本预处理（词干提取、词形还原等）
- 添加查询扩展功能
- 实现缓存机制提高搜索性能
- 优化前端界面和用户体验
- 添加分页功能

## 许可证

MIT License