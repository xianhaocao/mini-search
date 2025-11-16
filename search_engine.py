import re
import math
from database import (
    add_document, update_inverted_index, update_document_stats,
    get_all_documents, get_document_by_id, get_inverted_index,
    get_document_stats, get_total_documents
)

# 尝试导入 NLTK，如果失败则使用基本的字符串处理
try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    NLTK_AVAILABLE = True
    
    # 下载 NLTK 资源
    try:
        stopwords.words('english')
    except LookupError:
        try:
            nltk.download('punkt')
            nltk.download('stopwords')
        except Exception as e:
            print(f"Warning: Failed to download NLTK resources: {e}")
            NLTK_AVAILABLE = False
except ImportError:
    print("Warning: NLTK not available, using basic text processing instead")
    NLTK_AVAILABLE = False

# 基本的英文停用词列表
BASIC_STOP_WORDS = set([
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', "you're", "you've",
    "you'll", "you'd", 'your', 'yours', 'yourself', 'yourselves', 'he', 'him', 'his',
    'himself', 'she', "she's", 'her', 'hers', 'herself', 'it', "it's", 'its', 'itself',
    'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which', 'who', 'whom',
    'this', 'that', "that'll", 'these', 'those', 'am', 'is', 'are', 'was', 'were',
    'be', 'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did',
    'doing', 'a', 'an', 'the', 'and', 'but', 'if', 'or', 'because', 'as', 'until',
    'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against', 'between', 'into',
    'through', 'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up',
    'down', 'in', 'out', 'on', 'off', 'over', 'under', 'again', 'further', 'then',
    'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 'any', 'both',
    'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not',
    'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 'can', 'will',
    'just', 'don', "don't", 'should', "should've", 'now', 'd', 'll', 'm', 'o', 're',
    've', 'y', 'ain', 'aren', "aren't", 'couldn', "couldn't", 'didn', "didn't",
    'doesn', "doesn't", 'hadn', "hadn't", 'hasn', "hasn't", 'haven', "haven't",
    'isn', "isn't", 'ma', 'mightn', "mightn't", 'mustn', "mustn't", 'needn',
    "needn't", 'shan', "shan't", 'shouldn', "shouldn't", 'wasn', "wasn't",
    'weren', "weren't", 'won', "won't", 'wouldn', "wouldn't"])

class SearchEngine:
    def __init__(self):
        # 根据是否有 NLTK 选择停用词来源
        if NLTK_AVAILABLE:
            try:
                self.stop_words = set(stopwords.words('english'))
            except Exception:
                self.stop_words = BASIC_STOP_WORDS
        else:
            self.stop_words = BASIC_STOP_WORDS
        self.total_docs = 0
        self._update_total_docs()
    
    def _update_total_docs(self):
        """更新文档总数"""
        self.total_docs = get_total_documents()
    
    def _preprocess_text(self, text):
        """预处理文本：分词、小写化、过滤停用词和非字母字符"""
        # 转换为小写
        text = text.lower()
        
        # 移除特殊字符，只保留字母和数字
        text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
        
        # 根据是否有 NLTK 选择分词方法
        if NLTK_AVAILABLE:
            try:
                tokens = word_tokenize(text)
            except Exception:
                # 如果 NLTK 分词失败，使用基本分词
                tokens = text.split()
        else:
            # 基本分词（按空格分割）
            tokens = text.split()
        
        # 过滤停用词和太短的词
        tokens = [token for token in tokens if token not in self.stop_words and len(token) > 1]
        
        return tokens
    
    def _calculate_tf(self, tokens):
        """计算词频 (Term Frequency)"""
        tf = {}
        total_terms = len(tokens)
        
        for token in tokens:
            if token in tf:
                tf[token] += 1
            else:
                tf[token] = 1
        
        # 归一化 TF
        for token in tf:
            tf[token] = tf[token] / total_terms
        
        return tf, total_terms, len(tf)
    
    def _calculate_idf(self, document_frequency):
        """计算逆文档频率 (Inverse Document Frequency)"""
        if document_frequency == 0 or self.total_docs == 0:
            return 0
        return math.log(self.total_docs / document_frequency)
    
    def index_document(self, title, content):
        """索引新文档"""
        # 预处理文本
        tokens = self._preprocess_text(content)
        
        # 计算词频
        tf, total_terms, unique_terms = self._calculate_tf(tokens)
        
        # 存储文档到数据库
        doc = add_document(title, content)
        
        # 更新倒排索引
        for term, frequency in tf.items():
            update_inverted_index(term, doc["id"], frequency)
        
        # 更新文档统计信息
        update_document_stats(doc["id"], total_terms, unique_terms)
        
        # 更新文档总数
        self._update_total_docs()
        
        return doc["id"]
    
    def search(self, query, top_k=10):
        """搜索查询并返回相关文档"""
        # 预处理查询
        query_tokens = self._preprocess_text(query)
        
        # 如果查询没有有效词，返回空结果
        if not query_tokens:
            return []
        
        # 计算查询词的 TF-IDF
        query_tf, _, _ = self._calculate_tf(query_tokens)
        
        # 初始化文档评分
        doc_scores = {}
        
        # 计算每个文档的相关性得分
        for term, query_tf_value in query_tf.items():
            # 获取词汇的倒排索引
            index = get_inverted_index(term)
            if not index:
                continue
            
            # 计算 IDF
            idf = self._calculate_idf(index['document_frequencies'])
            
            # 计算 TF-IDF 权重
            tf_idf_weight = query_tf_value * idf
            
            # 获取包含该词的文档及其词频
            doc_ids = index['get_doc_ids']()
            term_frequencies = index['get_term_frequencies']()
            
            # 对每个包含该词的文档计算得分
            for doc_id in doc_ids:
                doc_id_str = str(doc_id)
                if doc_id_str in term_frequencies:
                    doc_tf = term_frequencies[doc_id_str]
                    # 使用余弦相似度计算文档得分
                    if doc_id not in doc_scores:
                        doc_scores[doc_id] = 0
                    doc_scores[doc_id] += doc_tf * idf * tf_idf_weight
        
        # 对文档评分进行归一化
        for doc_id in doc_scores:
            doc_stats = get_document_stats(doc_id)
            if doc_stats and 'total_terms' in doc_stats and doc_stats['total_terms'] > 0:
                # 归一化得分
                doc_scores[doc_id] = min(doc_scores[doc_id], 1.0)
        
        # 按评分排序并获取前 k 个结果
        sorted_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        # 构建返回结果
        results = []
        for doc_id, score in sorted_docs:
            doc = get_document_by_id(doc_id)
            if doc:
                # 生成文档摘要
                snippet = self._generate_snippet(doc['content'], query_tokens)
                results.append({
                    'id': doc['id'],
                    'title': doc['title'],
                    'snippet': snippet,
                    'score': score
                })
        
        return results
    
    def _generate_snippet(self, content, query_tokens, max_length=200):
        """为搜索结果生成摘要，突出显示查询词"""
        # 简单实现：取前 max_length 个字符作为摘要
        snippet = content[:max_length]
        
        # 如果内容较长，添加省略号
        if len(content) > max_length:
            snippet += '...'
        
        return snippet
    
    def rebuild_index(self):
        """重建整个索引（用于更新或修复）"""
        # 获取所有文档
        documents = get_all_documents()
        
        # 重新索引每个文档
        for doc in documents:
            self.index_document(doc['title'], doc['content'])
        
        return f"Reindexed {len(documents)} documents"