from flask import Flask, request, render_template, jsonify
from werkzeug.utils import secure_filename
import pandas as pd
import os
import json
from datetime import datetime
import zipfile
import io
import base64

# Flaskアプリの初期化 - Vercel用の最小構成
app = Flask(__name__)

# 基本設定
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# 動的にパスを設定（Vercel環境対応）
def setup_paths():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        
        template_dir = os.path.join(project_root, 'templates')
        static_dir = os.path.join(project_root, 'static')
        
        # パスが存在する場合のみ設定
        if os.path.exists(template_dir):
            app.template_folder = template_dir
        if os.path.exists(static_dir):
            app.static_folder = static_dir
            
        return template_dir, static_dir
    except Exception as e:
        # エラーが発生した場合はデフォルト設定を使用
        return None, None

# パス設定を実行
template_dir, static_dir = setup_paths()

ALLOWED_EXTENSIONS = {'xlsx', 'xls'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/health')
def health():
    """ヘルスチェック用エンドポイント - Vercelでの動作確認"""
    return jsonify({
        'status': 'ok',
        'message': 'Flask app is running',
        'template_dir': app.template_folder,
        'static_dir': app.static_folder
    })

@app.route('/')
def index():
    """メインページ"""
    try:
        return render_template('index.html')
    except Exception as e:
        # テンプレートが見つからない場合のフォールバック
        return f"""
        <!DOCTYPE html>
        <html>
        <head><title>Excel同期ツール</title></head>
        <body>
            <h1>Excel ファイル同期ツール</h1>
            <p>テンプレートファイルの読み込みに問題があります。</p>
            <p>エラー: {str(e)}</p>
            <p>テンプレートディレクトリ: {app.template_folder}</p>
        </body>
        </html>
        """, 200

@app.route('/static/<path:filename>')
def static_files(filename):
    """静的ファイル配信"""
    try:
        from flask import send_from_directory
        return send_from_directory(static_dir, filename)
    except Exception as e:
        return jsonify({'error': f'Static file not found: {filename}'}), 404

@app.route('/upload', methods=['POST'])
def upload_files():
    try:
        if 'file1' not in request.files or 'file2' not in request.files:
            return jsonify({'error': '2つのファイルが必要です'}), 400
        
        file1 = request.files['file1']
        file2 = request.files['file2']
        
        if file1.filename == '' or file2.filename == '':
            return jsonify({'error': 'ファイルが選択されていません'}), 400
        
        if not (allowed_file(file1.filename) and allowed_file(file2.filename)):
            return jsonify({'error': 'Excelファイル（.xlsx, .xls）のみアップロード可能です'}), 400
        
        # メモリ内でファイルを処理（Vercelのサーバーレス環境対応）
        sync_result = sync_excel_files_memory(file1, file2)
        
        return jsonify(sync_result)
    
    except Exception as e:
        return jsonify({'error': f'エラーが発生しました: {str(e)}'}), 500

def sync_excel_files_memory(file1, file2):
    """メモリ内で2つのExcelファイルを同期する（Vercel対応）"""
    try:
        # Excelファイルをメモリ内で読み込み
        df1 = pd.read_excel(file1)
        df2 = pd.read_excel(file2)
        
        # データフレームの基本情報を取得
        info1 = {
            'filename': file1.filename,
            'rows': len(df1),
            'columns': len(df1.columns),
            'column_names': df1.columns.tolist()
        }
        
        info2 = {
            'filename': file2.filename,
            'rows': len(df2),
            'columns': len(df2.columns),
            'column_names': df2.columns.tolist()
        }
        
        # 共通のカラムを見つける
        common_columns = set(df1.columns) & set(df2.columns)
        
        if not common_columns:
            return {
                'success': False,
                'error': '共通のカラムが見つかりません。同期できません。',
                'file1_info': info1,
                'file2_info': info2
            }
        
        # 同期されたデータフレームを作成
        synced_df1, synced_df2, operations = perform_sync(df1, df2, list(common_columns))
        
        # メモリ内でExcelファイルを作成
        excel1_buffer = io.BytesIO()
        excel2_buffer = io.BytesIO()
        
        synced_df1.to_excel(excel1_buffer, index=False, engine='openpyxl')
        synced_df2.to_excel(excel2_buffer, index=False, engine='openpyxl')
        
        # ZIPファイルをメモリ内で作成
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
            excel1_buffer.seek(0)
            excel2_buffer.seek(0)
            zipf.writestr(f'synced_{file1.filename}', excel1_buffer.getvalue())
            zipf.writestr(f'synced_{file2.filename}', excel2_buffer.getvalue())
        
        zip_buffer.seek(0)
        zip_base64 = base64.b64encode(zip_buffer.getvalue()).decode('utf-8')
        
        return {
            'success': True,
            'message': 'ファイルの同期が完了しました',
            'file1_info': info1,
            'file2_info': info2,
            'common_columns': list(common_columns),
            'sync_operations': operations,
            'download_data': zip_base64,
            'download_filename': f'synced_files_{datetime.now().strftime("%Y%m%d_%H%M%S")}.zip'
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': f'同期処理中にエラーが発生しました: {str(e)}'
        }

def perform_sync(df1, df2, common_columns):
    """実際の同期処理を実行"""
    operations = []
    
    # データフレームのコピーを作成
    synced_df1 = df1.copy()
    synced_df2 = df2.copy()
    
    # 共通カラムでの同期処理
    # df1にあってdf2にないデータをdf2に追加
    for index, row in synced_df1.iterrows():
        # 共通カラムの値で一致する行を検索
        matching_rows = synced_df2
        for col in common_columns:
            if col in row and pd.notna(row[col]):
                matching_rows = matching_rows[matching_rows[col] == row[col]]
        
        if matching_rows.empty:
            # 一致する行がない場合、新しい行として追加
            new_row = {}
            for col in synced_df2.columns:
                if col in row:
                    new_row[col] = row[col]
                else:
                    new_row[col] = None
            
            synced_df2 = pd.concat([synced_df2, pd.DataFrame([new_row])], ignore_index=True)
            operations.append(f"ファイル2に新しい行を追加: {str(new_row)[:100]}...")
    
    # df2にあってdf1にないデータをdf1に追加
    for index, row in df2.iterrows():
        # 共通カラムの値で一致する行を検索
        matching_rows = synced_df1
        for col in common_columns:
            if col in row and pd.notna(row[col]):
                matching_rows = matching_rows[matching_rows[col] == row[col]]
        
        if matching_rows.empty:
            # 一致する行がない場合、新しい行として追加
            new_row = {}
            for col in synced_df1.columns:
                if col in row:
                    new_row[col] = row[col]
                else:
                    new_row[col] = None
            
            synced_df1 = pd.concat([synced_df1, pd.DataFrame([new_row])], ignore_index=True)
            operations.append(f"ファイル1に新しい行を追加: {str(new_row)[:100]}...")
    
    return synced_df1, synced_df2, operations

# Vercel用のエクスポート
if __name__ == '__main__':
    app.run(debug=True)