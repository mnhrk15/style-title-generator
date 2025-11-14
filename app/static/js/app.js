/**
 * メインアプリケーション
 */

// 状態管理
const state = {
    templates: [],
    currentPage: 1,
    itemsPerPage: 6,
    features: []
};

/**
 * アプリケーション初期化
 */
async function init() {
    console.log('Initializing application...');

    // イベントリスナー設定
    setupEventListeners();

    // 特集キーワード読み込み
    await loadFeatureKeywords();

    console.log('Application initialized');
}

/**
 * イベントリスナー設定
 */
function setupEventListeners() {
    // 生成フォーム
    document.getElementById('generateForm').addEventListener('submit', handleGenerate);

    // 性別変更時に特集キーワードを更新
    document.querySelectorAll('input[name="gender"]').forEach(radio => {
        radio.addEventListener('change', () => {
            updateFeatureKeywordsDisplay();
        });
    });

    // エクスポートボタン
    document.getElementById('copyAllBtn')?.addEventListener('click', copyAllTemplates);
    document.getElementById('exportCsvBtn')?.addEventListener('click', exportToCsv);
    document.getElementById('exportTxtBtn')?.addEventListener('click', exportToTxt);
}

/**
 * 特集キーワード読み込み
 */
async function loadFeatureKeywords() {
    try {
        const response = await fetch('/admin/features');
        const data = await response.json();

        if (data.status === 'success') {
            state.features = data.data.features.filter(f => f.enabled);
            updateFeatureKeywordsDisplay();
        }
    } catch (error) {
        console.error('Failed to load feature keywords:', error);
    }
}

/**
 * 特集キーワード表示更新
 */
function updateFeatureKeywordsDisplay() {
    const gender = document.querySelector('input[name="gender"]:checked').value;
    const container = document.getElementById('featureKeywords');

    // 性別に合致する特集キーワードをフィルタ
    const filtered = state.features.filter(f =>
        f.gender === gender || f.gender === 'both'
    );

    if (filtered.length === 0) {
        container.innerHTML = '';
        return;
    }

    container.innerHTML = `
        <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">
                特集キーワード
            </label>
            <div class="flex flex-wrap gap-2">
                ${filtered.map(f => `
                    <button
                        type="button"
                        class="feature-keyword-btn px-3 py-1 bg-purple-100 text-purple-700 rounded-full text-sm hover:bg-purple-200 transition duration-200"
                        data-keyword="${f.keyword}"
                        data-gender="${f.gender}"
                    >
                        ${f.name}
                    </button>
                `).join('')}
            </div>
        </div>
    `;

    // 特集キーワードボタンのイベントリスナー
    container.querySelectorAll('.feature-keyword-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const keyword = btn.dataset.keyword;
            const gender = btn.dataset.gender;

            document.getElementById('keyword').value = keyword;

            if (gender !== 'both') {
                document.querySelector(`input[name="gender"][value="${gender}"]`).checked = true;
            }
        });
    });
}

/**
 * 生成処理
 */
async function handleGenerate(e) {
    e.preventDefault();

    const formData = {
        keyword: document.getElementById('keyword').value.trim(),
        gender: document.querySelector('input[name="gender"]:checked').value,
        season: document.getElementById('season').value || null,
        count: parseInt(document.getElementById('count').value)
    };

    // バリデーション
    if (!formData.keyword) {
        alert('キーワードを入力してください');
        return;
    }

    // UI更新
    showLoading();
    hideResults();

    try {
        // プログレスバー更新
        updateProgress(30, 'スクレイピング中...');

        // API呼び出し
        const response = await fetch('/api/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        updateProgress(60, 'AI生成中...');

        const data = await response.json();

        updateProgress(90, '完了処理中...');

        if (data.status === 'success') {
            state.templates = data.data.templates;
            state.currentPage = 1;

            updateProgress(100, '完了！');

            setTimeout(() => {
                hideLoading();
                showResults();
                renderTemplates();
            }, 500);

            console.log(`Generated ${state.templates.length} templates in ${data.data.generation_time.toFixed(2)}s`);
        } else {
            throw new Error(data.error?.message || '生成に失敗しました');
        }

    } catch (error) {
        console.error('Generation error:', error);
        hideLoading();
        alert(`生成に失敗しました: ${error.message}`);
    }
}

/**
 * テンプレート表示
 */
function renderTemplates() {
    const container = document.getElementById('templateCards');
    const start = (state.currentPage - 1) * state.itemsPerPage;
    const end = start + state.itemsPerPage;
    const pageTemplates = state.templates.slice(start, end);

    container.innerHTML = pageTemplates.map((template, index) => {
        const globalIndex = start + index;
        return createTemplateCard(template, globalIndex + 1);
    }).join('');

    // カードごとのコピーボタン
    container.querySelectorAll('.copy-card-btn').forEach((btn, i) => {
        const globalIndex = start + i;
        btn.addEventListener('click', () => copyTemplate(state.templates[globalIndex]));
    });

    // フィールドごとのコピーボタン
    container.querySelectorAll('.copy-field-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const text = btn.dataset.text;
            copyToClipboard(text);
            showToast('コピーしました');
        });
    });

    // ページネーション
    renderPagination();
}

/**
 * テンプレートカード作成
 */
function createTemplateCard(template, index) {
    return `
        <div class="bg-white shadow rounded-lg p-6 fade-in">
            <div class="flex justify-between items-center mb-4">
                <h3 class="text-lg font-semibold">テンプレート #${index}</h3>
                <button class="copy-card-btn px-3 py-1 bg-green-500 text-white rounded hover:bg-green-600 transition duration-200 text-sm">
                    📋 カードごとコピー
                </button>
            </div>

            <div class="space-y-4">
                <!-- タイトル -->
                <div>
                    <div class="flex justify-between items-center mb-2">
                        <label class="block text-sm font-medium text-gray-700">
                            タイトル <span class="text-gray-500">(${template.title.length}/30)</span>
                        </label>
                        <button class="copy-field-btn text-blue-600 hover:text-blue-800 text-sm" data-text="${escapeHtml(template.title)}">
                            📋 コピー
                        </button>
                    </div>
                    <textarea
                        class="w-full px-3 py-2 border border-gray-300 rounded-md resize-y"
                        rows="2"
                        readonly
                    >${template.title}</textarea>
                </div>

                <!-- メニュー -->
                <div>
                    <div class="flex justify-between items-center mb-2">
                        <label class="block text-sm font-medium text-gray-700">
                            メニュー <span class="text-gray-500">(${template.menu.length}/50)</span>
                        </label>
                        <button class="copy-field-btn text-blue-600 hover:text-blue-800 text-sm" data-text="${escapeHtml(template.menu)}">
                            📋 コピー
                        </button>
                    </div>
                    <textarea
                        class="w-full px-3 py-2 border border-gray-300 rounded-md resize-y"
                        rows="2"
                        readonly
                    >${template.menu}</textarea>
                </div>

                <!-- コメント -->
                <div>
                    <div class="flex justify-between items-center mb-2">
                        <label class="block text-sm font-medium text-gray-700">
                            コメント <span class="text-gray-500">(${template.comment.length}/120)</span>
                        </label>
                        <button class="copy-field-btn text-blue-600 hover:text-blue-800 text-sm" data-text="${escapeHtml(template.comment)}">
                            📋 コピー
                        </button>
                    </div>
                    <textarea
                        class="w-full px-3 py-2 border border-gray-300 rounded-md resize-y"
                        rows="3"
                        readonly
                    >${template.comment}</textarea>
                </div>

                <!-- ハッシュタグ -->
                <div>
                    <div class="flex justify-between items-center mb-2">
                        <label class="block text-sm font-medium text-gray-700">
                            ハッシュタグ <span class="text-gray-500">(${template.hashtag.length}個)</span>
                        </label>
                        <button class="copy-field-btn text-blue-600 hover:text-blue-800 text-sm" data-text="${escapeHtml(template.hashtag.map(t => '#' + t).join(' '))}">
                            📋 コピー
                        </button>
                    </div>
                    <div class="flex flex-wrap gap-2">
                        ${template.hashtag.map(tag => `
                            <span class="px-2 py-1 bg-blue-100 text-blue-800 rounded text-sm">
                                #${tag}
                            </span>
                        `).join('')}
                    </div>
                </div>
            </div>
        </div>
    `;
}

/**
 * ページネーション表示
 */
function renderPagination() {
    const container = document.getElementById('pagination');
    const totalPages = Math.ceil(state.templates.length / state.itemsPerPage);

    if (totalPages <= 1) {
        container.innerHTML = '';
        return;
    }

    const pages = [];
    for (let i = 1; i <= totalPages; i++) {
        pages.push(i);
    }

    container.innerHTML = `
        <div class="flex gap-2">
            <button
                class="px-3 py-1 border rounded ${state.currentPage === 1 ? 'opacity-50 cursor-not-allowed' : 'hover:bg-gray-100'}"
                ${state.currentPage === 1 ? 'disabled' : ''}
                onclick="changePage(${state.currentPage - 1})"
            >
                &lt;
            </button>

            ${pages.map(page => `
                <button
                    class="px-3 py-1 border rounded ${page === state.currentPage ? 'bg-blue-600 text-white' : 'hover:bg-gray-100'}"
                    onclick="changePage(${page})"
                >
                    ${page}
                </button>
            `).join('')}

            <button
                class="px-3 py-1 border rounded ${state.currentPage === totalPages ? 'opacity-50 cursor-not-allowed' : 'hover:bg-gray-100'}"
                ${state.currentPage === totalPages ? 'disabled' : ''}
                onclick="changePage(${state.currentPage + 1})"
            >
                &gt;
            </button>
        </div>
    `;
}

/**
 * ページ変更
 */
function changePage(page) {
    state.currentPage = page;
    renderTemplates();
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

/**
 * ローディング表示
 */
function showLoading() {
    document.getElementById('loading').classList.remove('hidden');
    document.getElementById('generateBtn').disabled = true;
}

/**
 * ローディング非表示
 */
function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
    document.getElementById('generateBtn').disabled = false;
}

/**
 * 結果表示
 */
function showResults() {
    document.getElementById('results').classList.remove('hidden');
}

/**
 * 結果非表示
 */
function hideResults() {
    document.getElementById('results').classList.add('hidden');
}

/**
 * プログレスバー更新
 */
function updateProgress(percent, message) {
    document.getElementById('progressBar').style.width = `${percent}%`;
    document.getElementById('loadingStatus').textContent = message;
}

/**
 * テンプレートコピー
 */
function copyTemplate(template) {
    const text = `タイトル: ${template.title}
メニュー: ${template.menu}
コメント: ${template.comment}
ハッシュタグ: ${template.hashtag.map(t => '#' + t).join(' ')}`;

    copyToClipboard(text);
    showToast('テンプレートをコピーしました');
}

/**
 * 全件コピー
 */
function copyAllTemplates() {
    const text = state.templates.map((template, index) => {
        return `=== テンプレート #${index + 1} ===
タイトル: ${template.title}
メニュー: ${template.menu}
コメント: ${template.comment}
ハッシュタグ: ${template.hashtag.map(t => '#' + t).join(' ')}`;
    }).join('\n\n---\n\n');

    copyToClipboard(text);
    showToast(`${state.templates.length}件のテンプレートをコピーしました`);
}

/**
 * CSVエクスポート
 */
function exportToCsv() {
    const headers = 'タイトル,メニュー,コメント,ハッシュタグ\n';
    const rows = state.templates.map(t =>
        `"${t.title}","${t.menu}","${t.comment}","${t.hashtag.map(tag => '#' + tag).join(' ')}"`
    ).join('\n');

    const csv = '\uFEFF' + headers + rows; // BOM付き
    downloadFile(csv, 'templates.csv', 'text/csv');
    showToast('CSVファイルをダウンロードしました');
}

/**
 * TXTエクスポート
 */
function exportToTxt() {
    const text = state.templates.map((template, index) => {
        return `=== テンプレート #${index + 1} ===
タイトル: ${template.title}
メニュー: ${template.menu}
コメント: ${template.comment}
ハッシュタグ: ${template.hashtag.map(t => '#' + t).join(' ')}`;
    }).join('\n\n---\n\n');

    downloadFile(text, 'templates.txt', 'text/plain');
    showToast('TXTファイルをダウンロードしました');
}

/**
 * クリップボードにコピー
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).catch(err => {
        console.error('Failed to copy:', err);
    });
}

/**
 * ファイルダウンロード
 */
function downloadFile(content, filename, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}

/**
 * トースト表示
 */
function showToast(message) {
    const toast = document.createElement('div');
    toast.className = 'fixed bottom-4 right-4 bg-gray-800 text-white px-6 py-3 rounded-lg shadow-lg z-50';
    toast.textContent = message;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 2000);
}

/**
 * HTMLエスケープ
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// グローバルに公開（ページネーション用）
window.changePage = changePage;

// アプリケーション起動
document.addEventListener('DOMContentLoaded', init);
