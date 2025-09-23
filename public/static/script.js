// DOM要素の取得
const uploadForm = document.getElementById('uploadForm');
const progressSection = document.getElementById('progressSection');
const resultSection = document.getElementById('resultSection');
const successResult = document.getElementById('successResult');
const errorResult = document.getElementById('errorResult');
const file1Input = document.getElementById('file1');
const file2Input = document.getElementById('file2');

// フォーム送信イベント
uploadForm.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    // バリデーション
    if (!file1Input.files[0] || !file2Input.files[0]) {
        showError('2つのファイルを選択してください。');
        return;
    }
    
    // ファイル形式チェック
    const allowedExtensions = ['.xlsx', '.xls'];
    const file1Extension = getFileExtension(file1Input.files[0].name);
    const file2Extension = getFileExtension(file2Input.files[0].name);
    
    if (!allowedExtensions.includes(file1Extension) || !allowedExtensions.includes(file2Extension)) {
        showError('Excelファイル（.xlsx, .xls）のみアップロード可能です。');
        return;
    }
    
    // ファイルサイズチェック（16MB制限）
    const maxSize = 16 * 1024 * 1024; // 16MB
    if (file1Input.files[0].size > maxSize || file2Input.files[0].size > maxSize) {
        showError('ファイルサイズは16MB以下にしてください。');
        return;
    }
    
    // アップロード開始
    showProgress();
    
    try {
        const formData = new FormData();
        formData.append('file1', file1Input.files[0]);
        formData.append('file2', file2Input.files[0]);
        
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            showSuccess(result);
        } else {
            showError(result.error || '不明なエラーが発生しました。');
        }
        
    } catch (error) {
        console.error('Upload error:', error);
        showError('アップロード中にエラーが発生しました。ネットワーク接続を確認してください。');
    }
});

// ファイル選択時のプレビュー
file1Input.addEventListener('change', function() {
    updateFilePreview('file1', this.files[0]);
});

file2Input.addEventListener('change', function() {
    updateFilePreview('file2', this.files[0]);
});

// ドラッグ&ドロップ機能
setupDragAndDrop();

// 関数定義
function showProgress() {
    hideAllSections();
    progressSection.style.display = 'block';
    progressSection.classList.add('fade-in');
}

function showSuccess(result) {
    hideAllSections();
    
    // ファイル情報を表示
    displayFileInfo('file1Info', result.file1_info);
    displayFileInfo('file2Info', result.file2_info);
    
    // 共通カラムを表示
    displayCommonColumns(result.common_columns);
    
    // 同期操作を表示
    displaySyncOperations(result.sync_operations);
    
    // ダウンロードリンクを設定
    const downloadLink = document.getElementById('downloadLink');
    if (result.download_data) {
        // Base64データからBlobを作成してダウンロードリンクを設定
        const binaryString = atob(result.download_data);
        const bytes = new Uint8Array(binaryString.length);
        for (let i = 0; i < binaryString.length; i++) {
            bytes[i] = binaryString.charCodeAt(i);
        }
        const blob = new Blob([bytes], { type: 'application/zip' });
        const url = URL.createObjectURL(blob);
        downloadLink.href = url;
        downloadLink.download = result.download_filename || 'synced_files.zip';
    } else if (result.download_url) {
        downloadLink.href = result.download_url;
    }
    
    resultSection.style.display = 'block';
    successResult.style.display = 'block';
    resultSection.classList.add('fade-in');
}

function showError(message) {
    hideAllSections();
    
    const errorMessage = document.getElementById('errorMessage');
    errorMessage.textContent = message;
    
    resultSection.style.display = 'block';
    errorResult.style.display = 'block';
    resultSection.classList.add('fade-in');
}

function hideAllSections() {
    progressSection.style.display = 'none';
    resultSection.style.display = 'none';
    successResult.style.display = 'none';
    errorResult.style.display = 'none';
    
    // アニメーションクラスを削除
    progressSection.classList.remove('fade-in');
    resultSection.classList.remove('fade-in');
}

function displayFileInfo(elementId, fileInfo) {
    const element = document.getElementById(elementId);
    element.innerHTML = `
        <div class="file-info">
            <div class="info-item">
                <span class="info-label">ファイル名:</span>
                <span class="info-value">${fileInfo.filename}</span>
            </div>
            <div class="info-item">
                <span class="info-label">行数:</span>
                <span class="info-value">${fileInfo.rows.toLocaleString()}</span>
            </div>
            <div class="info-item">
                <span class="info-label">列数:</span>
                <span class="info-value">${fileInfo.columns}</span>
            </div>
            <div class="info-item">
                <span class="info-label">カラム:</span>
                <div class="info-value">
                    ${fileInfo.column_names.map(col => `<span class="column-badge">${col}</span>`).join('')}
                </div>
            </div>
        </div>
    `;
}

function displayCommonColumns(columns) {
    const element = document.getElementById('commonColumns');
    if (columns && columns.length > 0) {
        element.innerHTML = columns.map(col => `<span class="column-badge">${col}</span>`).join('');
    } else {
        element.innerHTML = '<span class="text-muted">共通カラムが見つかりませんでした</span>';
    }
}

function displaySyncOperations(operations) {
    const element = document.getElementById('syncOperations');
    if (operations && operations.length > 0) {
        element.innerHTML = operations.map(op => `<div class="operation-item">${op}</div>`).join('');
    } else {
        element.innerHTML = '<div class="text-muted">同期操作は実行されませんでした</div>';
    }
}

function updateFilePreview(inputId, file) {
    if (!file) return;
    
    const input = document.getElementById(inputId);
    const label = input.previousElementSibling;
    
    // ファイル名を表示
    const fileName = file.name;
    const fileSize = formatFileSize(file.size);
    
    // ラベルを更新
    label.innerHTML = `
        <i class="fas fa-file-excel text-success me-2"></i>
        ${fileName} (${fileSize})
    `;
}

function getFileExtension(filename) {
    return filename.toLowerCase().substring(filename.lastIndexOf('.'));
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function resetForm() {
    uploadForm.reset();
    hideAllSections();
    
    // ラベルをリセット
    document.querySelector('label[for="file1"]').innerHTML = `
        <i class="fas fa-file-excel text-success me-2"></i>
        Excelファイル 1
    `;
    document.querySelector('label[for="file2"]').innerHTML = `
        <i class="fas fa-file-excel text-success me-2"></i>
        Excelファイル 2
    `;
}

function setupDragAndDrop() {
    // ドラッグ&ドロップイベントの設定
    [file1Input, file2Input].forEach(input => {
        const parent = input.parentElement;
        
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            parent.addEventListener(eventName, preventDefaults, false);
        });
        
        ['dragenter', 'dragover'].forEach(eventName => {
            parent.addEventListener(eventName, () => parent.classList.add('dragover'), false);
        });
        
        ['dragleave', 'drop'].forEach(eventName => {
            parent.addEventListener(eventName, () => parent.classList.remove('dragover'), false);
        });
        
        parent.addEventListener('drop', (e) => handleDrop(e, input), false);
    });
}

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

function handleDrop(e, input) {
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        input.files = files;
        updateFilePreview(input.id, files[0]);
    }
}

// ページ読み込み時の初期化
document.addEventListener('DOMContentLoaded', function() {
    // ツールチップの初期化（Bootstrap）
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    console.log('Excel同期ツールが初期化されました');
});
