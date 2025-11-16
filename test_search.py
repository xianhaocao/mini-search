"""
测试脚本 - 用于测试 Mini Search Engine 的基本功能
"""

from app import app
from search_engine import SearchEngine
from database import db, init_db
import json

def setup_test_data():
    """设置测试数据"""
    with app.app_context():
        # 初始化搜索引擎
        search_engine = SearchEngine()
        
        # 添加测试文档
        documents = [
            ("Python Introduction", "Python is a high-level, interpreted, general-purpose programming language. Its design philosophy emphasizes code readability with the use of significant indentation.",),
            ("Flask Framework", "Flask is a micro web framework written in Python. It is classified as a microframework because it does not require particular tools or libraries.",),
            ("SQLite Database", "SQLite is a database engine written in the C language. It is not a standalone app but rather a library that software developers embed into their apps.",),
            ("TF-IDF Algorithm", "TF-IDF stands for term frequency-inverse document frequency. It is a numerical statistic that is intended to reflect how important a word is to a document in a collection or corpus.",),
            ("Natural Language Processing", "Natural language processing is a subfield of linguistics, computer science, and artificial intelligence concerned with the interactions between computers and human language.",)
        ]
        
        print("\nAdding test documents...")
        for title, content in documents:
            doc_id = search_engine.index_document(title, content)
            print(f"Added document '{title}' with ID {doc_id}")
        
        return search_engine

def test_search_functionality(search_engine):
    """测试搜索功能"""
    test_queries = [
        "python programming",
        "flask web framework",
        "database",
        "TF-IDF algorithm",
        "natural language processing"
    ]
    
    print("\nTesting search functionality...")
    for query in test_queries:
        print(f"\nSearch query: '{query}'")
        results = search_engine.search(query)
        
        if results:
            print(f"Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                print(f"{i}. {result['title']} (Score: {result['score']:.4f})")
                print(f"   Snippet: {result['snippet'][:100]}...")
        else:
            print("No results found.")

def test_api_functionality():
    """测试API功能"""
    print("\nTesting API functionality...")
    
    # 创建测试客户端
    client = app.test_client()
    
    # 测试搜索API
    search_response = client.post('/search', 
                                 data=json.dumps({'query': 'python flask'}),
                                 content_type='application/json')
    
    print(f"\nSearch API response status: {search_response.status_code}")
    print(f"Search API response data: {search_response.data.decode('utf-8')}")
    
    # 测试索引API
    index_response = client.post('/api/index',
                                data=json.dumps({
                                    'title': 'Test Document',
                                    'document': 'This is a test document for API testing.'
                                }),
                                content_type='application/json')
    
    print(f"\nIndex API response status: {index_response.status_code}")
    print(f"Index API response data: {index_response.data.decode('utf-8')}")

def main():
    """主测试函数"""
    print("=== Mini Search Engine Test Script ===")
    
    with app.app_context():
        # 初始化数据库
        print("Initializing database...")
        init_db()
        
        # 设置测试数据
        search_engine = setup_test_data()
        
        # 测试搜索功能
        test_search_functionality(search_engine)
        
        # 测试API功能
        test_api_functionality()
    
    print("\n=== Test completed ===")

if __name__ == '__main__':
    main()