from flask import Flask, render_template, request, jsonify
from search_engine import SearchEngine
from database import init_db
import os

app = Flask(__name__)

# 初始化搜索引擎
search_engine = SearchEngine()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search():
    query = request.json.get('query', '')
    results = search_engine.search(query)
    return jsonify(results)

@app.route('/api/index', methods=['POST'])
def index_document():
    document = request.json.get('document', '')
    title = request.json.get('title', '')
    search_engine.index_document(title, document)
    return jsonify({'status': 'success', 'message': 'Document indexed successfully'})

if __name__ == '__main__':
    # 创建数据库表
    init_db()
    
    # 确保 templates 文件夹存在
    if not os.path.exists('templates'):
        os.makedirs('templates')
        with open('templates/index.html', 'w') as f:
            f.write('''
<!DOCTYPE html>
<html>
<head>
    <title>Mini Search Engine</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
        h1 { color: #333; }
        .search-container { margin: 20px 0; }
        input[type="text"] { padding: 10px; width: 70%; }
        button { padding: 10px; }
        .results { margin-top: 20px; }
        .result { border-bottom: 1px solid #ddd; padding: 10px 0; }
        .result h3 { margin: 0; }
        .result p { color: #666; }
    </style>
</head>
<body>
    <h1>Mini Search Engine</h1>
    <div class="search-container">
        <input type="text" id="query" placeholder="Enter your search query...">
        <button onclick="search()">Search</button>
    </div>
    <div id="results" class="results"></div>
    
    <script>
        function search() {
            const query = document.getElementById('query').value;
            if (!query) return;
            
            fetch('/search', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: query })
            })
            .then(response => response.json())
            .then(results => {
                const resultsDiv = document.getElementById('results');
                resultsDiv.innerHTML = '';
                
                if (results.length === 0) {
                    resultsDiv.innerHTML = '<p>No results found.</p>';
                    return;
                }
                
                results.forEach(result => {
                    const resultDiv = document.createElement('div');
                    resultDiv.className = 'result';
                    resultDiv.innerHTML = `
                        <h3>${result.title}</h3>
                        <p>${result.snippet}</p>
                        <small>Score: ${result.score.toFixed(4)}</small>
                    `;
                    resultsDiv.appendChild(resultDiv);
                });
            });
        }
        
        // 支持按回车键搜索
        document.getElementById('query').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                search();
            }
        });
    </script>
</body>
</html>
            ''')
    
    app.run(debug=True)