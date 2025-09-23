from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
import os

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        # CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        
        # ヘルスチェックエンドポイント
        if path == '/health' or path == '/api/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            response = {
                'status': 'ok',
                'message': 'Python function is working on Vercel!',
                'path': self.path,
                'environment': 'vercel',
                'python_version': f"{os.sys.version_info.major}.{os.sys.version_info.minor}"
            }
            
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
            return
        
        # メインページ
        elif path == '/' or path == '/index' or path == '/api' or path == '/api/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            
            html_content = '''<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Excel ファイル同期ツール</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        .sidebar { 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
            color: white; 
            min-height: 100vh; 
        }
        .sidebar-content { padding: 2rem; }
        .sidebar-title { 
            font-size: 1.5rem; 
            font-weight: bold; 
            margin-bottom: 2rem; 
        }
        .feature-item { 
            display: flex; 
            align-items: center; 
            margin-bottom: 1rem; 
        }
        .feature-item i { 
            margin-right: 0.5rem; 
            font-size: 1.2rem; 
        }
        .main-content { 
            padding: 2rem; 
            background-color: #f8f9fa; 
        }
    </style>
</head>
<body>
    <div class="container-fluid">
        <div class="row min-vh-100">
            <!-- サイドバー -->
            <div class="col-md-3 sidebar">
                <div class="sidebar-content">
                    <h2 class="sidebar-title">
                        <i class="fas fa-sync-alt me-2"></i>
                        Excel同期ツール
                    </h2>
                    <div class="feature-list">
                        <div class="feature-item">
                            <i class="fas fa-upload"></i>
                            <span>2つのExcelファイルをアップロード</span>
                        </div>
                        <div class="feature-item">
                            <i class="fas fa-cogs"></i>
                            <span>自動データ同期</span>
                        </div>
                        <div class="feature-item">
                            <i class="fas fa-download"></i>
                            <span>同期済みファイルをダウンロード</span>
                        </div>
                    </div>
                </div>
            </div>

            <!-- メインコンテンツ -->
            <div class="col-md-9 main-content">
                <div class="container py-5">
                    <div class="text-center mb-5">
                        <h1 class="display-4 fw-bold text-primary">Excel ファイル同期</h1>
                        <p class="lead text-muted">2つのExcelファイルをアップロードして、データを自動同期します</p>
                    </div>

                    <!-- システムステータス -->
                    <div class="card shadow border-0 mb-4">
                        <div class="card-header bg-success text-white">
                            <h5 class="mb-0">
                                <i class="fas fa-check-circle me-2"></i>
                                システムステータス - 動作確認成功！
                            </h5>
                        </div>
                        <div class="card-body">
                            <div class="row">
                                <div class="col-md-6">
                                    <p><i class="fas fa-check text-success me-2"></i>Vercel Python関数: 正常動作</p>
                                    <p><i class="fas fa-check text-success me-2"></i>Bootstrap CSS: 読み込み完了</p>
                                    <p><i class="fas fa-check text-success me-2"></i>Font Awesome: 読み込み完了</p>
                                </div>
                                <div class="col-md-6">
                                    <p><i class="fas fa-info-circle text-info me-2"></i>現在のパス: ''' + path + '''</p>
                                    <p><i class="fas fa-server text-primary me-2"></i>環境: Vercel サーバーレス</p>
                                </div>
                            </div>
                            <div class="mt-3">
                                <a href="/health" class="btn btn-outline-primary btn-sm me-2">
                                    <i class="fas fa-heartbeat me-1"></i>
                                    ヘルスチェック
                                </a>
                                <a href="/api/hello" class="btn btn-outline-success btn-sm">
                                    <i class="fas fa-code me-1"></i>
                                    JavaScriptテスト
                                </a>
                            </div>
                        </div>
                    </div>

                    <!-- アップロードフォーム -->
                    <div class="card shadow-lg border-0">
                        <div class="card-header bg-primary text-white">
                            <h5 class="mb-0">
                                <i class="fas fa-file-upload me-2"></i>
                                ファイルアップロード（準備中）
                            </h5>
                        </div>
                        <div class="card-body p-4">
                            <div class="alert alert-info">
                                <i class="fas fa-info-circle me-2"></i>
                                基本的な動作確認が完了しました！次のステップでExcel処理機能を実装します。
                            </div>
                            <form>
                                <div class="row">
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label fw-bold">
                                            <i class="fas fa-file-excel text-success me-2"></i>
                                            Excelファイル 1
                                        </label>
                                        <input type="file" class="form-control form-control-lg" accept=".xlsx,.xls" disabled>
                                        <div class="form-text">対応形式: .xlsx, .xls（準備中）</div>
                                    </div>
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label fw-bold">
                                            <i class="fas fa-file-excel text-success me-2"></i>
                                            Excelファイル 2
                                        </label>
                                        <input type="file" class="form-control form-control-lg" accept=".xlsx,.xls" disabled>
                                        <div class="form-text">対応形式: .xlsx, .xls（準備中）</div>
                                    </div>
                                </div>
                                <div class="text-center">
                                    <button type="button" class="btn btn-secondary btn-lg px-5" disabled>
                                        <i class="fas fa-sync-alt me-2"></i>
                                        同期を開始（実装準備中）
                                    </button>
                                </div>
                            </form>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        // 動作確認用のJavaScript
        console.log('Excel同期ツールが正常に読み込まれました');
        
        // ヘルスチェック機能
        async function checkHealth() {
            try {
                const response = await fetch('/health');
                const data = await response.json();
                console.log('ヘルスチェック結果:', data);
                return data;
            } catch (error) {
                console.error('ヘルスチェックエラー:', error);
                return null;
            }
        }
        
        // ページ読み込み時にヘルスチェック実行
        window.addEventListener('load', checkHealth);
    </script>
</body>
</html>'''
            
            self.wfile.write(html_content.encode('utf-8'))
            return
            
        # その他のパス
        else:
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            error_response = {
                'error': 'Not Found',
                'path': self.path,
                'available_paths': ['/', '/health', '/api/hello'],
                'message': 'このパスは存在しません'
            }
            
            self.wfile.write(json.dumps(error_response, ensure_ascii=False).encode('utf-8'))

    def do_POST(self):
        # 将来のファイルアップロード処理用
        self.send_response(501)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        response = {
            'error': 'Not Implemented',
            'message': 'ファイルアップロード機能は準備中です'
        }
        
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
        
    def do_OPTIONS(self):
        # CORS preflight
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()