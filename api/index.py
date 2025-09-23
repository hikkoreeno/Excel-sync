from http.server import BaseHTTPRequestHandler
import json

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # ヘルスチェックエンドポイント
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            response = {
                'status': 'ok',
                'message': 'Python function is working!',
                'path': self.path
            }
            
            self.wfile.write(json.dumps(response).encode())
            return
        
        # メインページ
        elif self.path == '/' or self.path == '/index':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html_content = '''
            <!DOCTYPE html>
            <html lang="ja">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Excel ファイル同期ツール</title>
                <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
                <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
                <style>
                    .sidebar { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; min-height: 100vh; }
                    .sidebar-content { padding: 2rem; }
                    .sidebar-title { font-size: 1.5rem; font-weight: bold; margin-bottom: 2rem; }
                    .feature-item { display: flex; align-items: center; margin-bottom: 1rem; }
                    .feature-item i { margin-right: 0.5rem; font-size: 1.2rem; }
                    .main-content { padding: 2rem; background-color: #f8f9fa; }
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

                                <!-- アップロードフォーム -->
                                <div class="card shadow-lg border-0 mb-4">
                                    <div class="card-header bg-primary text-white">
                                        <h5 class="mb-0">
                                            <i class="fas fa-file-upload me-2"></i>
                                            ファイルアップロード
                                        </h5>
                                    </div>
                                    <div class="card-body p-4">
                                        <div class="alert alert-info">
                                            <i class="fas fa-info-circle me-2"></i>
                                            現在、基本的な表示テスト中です。ファイルアップロード機能は後で実装されます。
                                        </div>
                                        <form id="uploadForm" enctype="multipart/form-data">
                                            <div class="row">
                                                <div class="col-md-6 mb-3">
                                                    <label for="file1" class="form-label fw-bold">
                                                        <i class="fas fa-file-excel text-success me-2"></i>
                                                        Excelファイル 1
                                                    </label>
                                                    <input type="file" class="form-control form-control-lg" id="file1" name="file1" accept=".xlsx,.xls" required>
                                                    <div class="form-text">対応形式: .xlsx, .xls</div>
                                                </div>
                                                <div class="col-md-6 mb-3">
                                                    <label for="file2" class="form-label fw-bold">
                                                        <i class="fas fa-file-excel text-success me-2"></i>
                                                        Excelファイル 2
                                                    </label>
                                                    <input type="file" class="form-control form-control-lg" id="file2" name="file2" accept=".xlsx,.xls" required>
                                                    <div class="form-text">対応形式: .xlsx, .xls</div>
                                                </div>
                                            </div>
                                            <div class="text-center">
                                                <button type="submit" class="btn btn-primary btn-lg px-5" disabled>
                                                    <i class="fas fa-sync-alt me-2"></i>
                                                    同期を開始（準備中）
                                                </button>
                                            </div>
                                        </form>
                                    </div>
                                </div>
                                
                                <!-- ステータス情報 -->
                                <div class="card shadow border-0">
                                    <div class="card-header bg-success text-white">
                                        <h5 class="mb-0">
                                            <i class="fas fa-check-circle me-2"></i>
                                            システムステータス
                                        </h5>
                                    </div>
                                    <div class="card-body">
                                        <p><i class="fas fa-check text-success me-2"></i>基本的なWebページ表示: 正常</p>
                                        <p><i class="fas fa-check text-success me-2"></i>Bootstrap CSS: 読み込み完了</p>
                                        <p><i class="fas fa-check text-success me-2"></i>Font Awesome アイコン: 読み込み完了</p>
                                        <p class="mb-0">
                                            <a href="/health" class="btn btn-outline-primary btn-sm">
                                                <i class="fas fa-heartbeat me-1"></i>
                                                ヘルスチェック
                                            </a>
                                        </p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            '''
            
            self.wfile.write(html_content.encode())
            return
            
        # その他のパス
        else:
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            error_response = {
                'error': 'Not Found',
                'path': self.path,
                'available_paths': ['/', '/health']
            }
            
            self.wfile.write(json.dumps(error_response).encode())

    def do_POST(self):
        # 将来的にファイルアップロード処理を実装予定
        self.send_response(501)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        
        response = {
            'error': 'Not Implemented',
            'message': 'File upload functionality will be implemented soon'
        }
        
        self.wfile.write(json.dumps(response).encode())