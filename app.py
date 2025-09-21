from flask import Flask, request, render_template, jsonify, send_file
from werkzeug.utils import secure_filename
import pandas as pd
import os
import json
from datetime import datetime
import tempfile
import zipfile

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# アップロードフォルダが存在しない場合は作成
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

ALLOWED_EXTENSIONS = {'xlsx', 'xls'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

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
        
        # ファイルを保存
        filename1 = secure_filename(file1.filename)
        filename2 = secure_filename(file2.filename)
        
        filepath1 = os.path.join(app.config['UPLOAD_FOLDER'], filename1)
        filepath2 = os.path.join(app.config['UPLOAD_FOLDER'], filename2)
        
        file1.save(filepath1)
        file2.save(filepath2)
        
        # Excelファイルを読み込み、同期処理を実行
        sync_result = sync_excel_files(filepath1, filepath2, filename1, filename2)
        
        return jsonify(sync_result)
    
    except Exception as e:
        return jsonify({'error': f'エラーが発生しました: {str(e)}'}), 500

def sync_excel_files(filepath1, filepath2, filename1, filename2):
    """2つのExcelファイルを同期する"""
    try:
        # Excelファイルを読み込み
        df1 = pd.read_excel(filepath1)
        df2 = pd.read_excel(filepath2)
        
        # データフレームの基本情報を取得
        info1 = {
            'filename': filename1,
            'rows': len(df1),
            'columns': len(df1.columns),
            'column_names': df1.columns.tolist()
        }
        
        info2 = {
            'filename': filename2,
            'rows': len(df2),
            'columns': len(df2.columns),
            'column_names': df2.columns.tolist()
        }
        
        # 同期処理の実行
        sync_operations = []
        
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
        
        # 同期されたファイルを保存
        synced_filepath1 = os.path.join(app.config['UPLOAD_FOLDER'], f'synced_{filename1}')
        synced_filepath2 = os.path.join(app.config['UPLOAD_FOLDER'], f'synced_{filename2}')
        
        synced_df1.to_excel(synced_filepath1, index=False)
        synced_df2.to_excel(synced_filepath2, index=False)
        
        # ZIPファイルを作成
        zip_filepath = create_zip_file([synced_filepath1, synced_filepath2])
        
        return {
            'success': True,
            'message': 'ファイルの同期が完了しました',
            'file1_info': info1,
            'file2_info': info2,
            'common_columns': list(common_columns),
            'sync_operations': operations,
            'download_url': f'/download/{os.path.basename(zip_filepath)}'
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
    # ここでは簡単な例として、片方にあって片方にないデータを追加する
    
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
            operations.append(f"ファイル2に新しい行を追加: {new_row}")
    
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
            operations.append(f"ファイル1に新しい行を追加: {new_row}")
    
    return synced_df1, synced_df2, operations

def create_zip_file(filepaths):
    """複数のファイルをZIPファイルにまとめる"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_filename = f'synced_files_{timestamp}.zip'
    zip_filepath = os.path.join(app.config['UPLOAD_FOLDER'], zip_filename)
    
    with zipfile.ZipFile(zip_filepath, 'w') as zipf:
        for filepath in filepaths:
            zipf.write(filepath, os.path.basename(filepath))
    
    return zip_filepath

@app.route('/download/<filename>')
def download_file(filename):
    """同期されたファイルをダウンロード"""
    try:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(filepath):
            return send_file(filepath, as_attachment=True)
        else:
            return jsonify({'error': 'ファイルが見つかりません'}), 404
    except Exception as e:
        return jsonify({'error': f'ダウンロードエラー: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)
