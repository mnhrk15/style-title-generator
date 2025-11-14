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
            <label class="block text-small font-medium text-gray-900 mb-3">
                特集キーワード
            </label>
            <div class="flex flex-wrap gap-3">
                ${filtered.map(f => `
                    <button
                        type="button"
                        class="feature-keyword-btn px-4 py-2 bg-gray-100 text-gray-900 rounded-md text-small hover:bg-gray-200 transition-smooth font-medium"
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
        <div class="bg-white rounded-lg p-8 sm:p-10 fade-in shadow-card">
            <div class="flex justify-between items-center mb-6">
                <h3 class="text-lg font-semibold text-gray-900">テンプレート #${index}</h3>
                <button class="copy-card-btn px-4 py-2 bg-gray-100 text-gray-900 rounded-md hover:bg-gray-200 transition-smooth text-small font-medium">
                    カードごとコピー
                </button>
            </div>

            <div class="space-y-6">
                <!-- タイトル -->
                <div>
                    <div class="flex justify-between items-center mb-3">
                        <label class="block text-small font-medium text-gray-900">
                            タイトル <span class="text-caption text-gray-500">(${template.title.length}/30)</span>
                        </label>
                        <button class="copy-field-btn text-brand hover:text-brand-hover text-small font-medium transition-smooth" data-text="${escapeHtml(template.title)}">
                            コピー
                        </button>
                    </div>
                    <textarea
                        class="w-full px-4 py-3 border border-gray-200 rounded-md resize-y text-medium bg-white"
                        rows="2"
                        readonly
                    >${template.title}</textarea>
                </div>

                <!-- メニュー -->
                <div>
                    <div class="flex justify-between items-center mb-3">
                        <label class="block text-small font-medium text-gray-900">
                            メニュー <span class="text-caption text-gray-500">(${template.menu.length}/50)</span>
                        </label>
                        <button class="copy-field-btn text-brand hover:text-brand-hover text-small font-medium transition-smooth" data-text="${escapeHtml(template.menu)}">
                            コピー
                        </button>
                    </div>
                    <textarea
                        class="w-full px-4 py-3 border border-gray-200 rounded-md resize-y text-medium bg-white"
                        rows="2"
                        readonly
                    >${template.menu}</textarea>
                </div>

                <!-- コメント -->
                <div>
                    <div class="flex justify-between items-center mb-3">
                        <label class="block text-small font-medium text-gray-900">
                            コメント <span class="text-caption text-gray-500">(${template.comment.length}/120)</span>
                        </label>
                        <button class="copy-field-btn text-brand hover:text-brand-hover text-small font-medium transition-smooth" data-text="${escapeHtml(template.comment)}">
                            コピー
                        </button>
                    </div>
                    <textarea
                        class="w-full px-4 py-3 border border-gray-200 rounded-md resize-y text-medium bg-white"
                        rows="3"
                        readonly
                    >${template.comment}</textarea>
                </div>

                <!-- ハッシュタグ -->
                <div>
                    <div class="flex justify-between items-center mb-3">
                        <label class="block text-small font-medium text-gray-900">
                            ハッシュタグ <span class="text-caption text-gray-500">(${template.hashtag.length}個)</span>
                        </label>
                        <button class="copy-field-btn text-brand hover:text-brand-hover text-small font-medium transition-smooth" data-text="${escapeHtml(template.hashtag.map(t => '#' + t).join(' '))}">
                            コピー
                        </button>
                    </div>
                    <div class="flex flex-wrap gap-2">
                        ${template.hashtag.map(tag => `
                            <span class="px-3 py-1 bg-gray-100 text-gray-900 rounded-md text-small">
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
                class="px-4 py-2 border border-gray-200 rounded-md text-small font-medium ${state.currentPage === 1 ? 'opacity-50 cursor-not-allowed text-gray-400' : 'text-gray-900 hover:bg-gray-100 transition-smooth'}"
                ${state.currentPage === 1 ? 'disabled' : ''}
                onclick="changePage(${state.currentPage - 1})"
            >
                &lt;
            </button>

            ${pages.map(page => `
                <button
                    class="px-4 py-2 border rounded-md text-small font-medium transition-smooth ${page === state.currentPage ? 'bg-brand text-white border-brand' : 'border-gray-200 text-gray-900 hover:bg-gray-100'}"
                    onclick="changePage(${page})"
                >
                    ${page}
                </button>
            `).join('')}

            <button
                class="px-4 py-2 border border-gray-200 rounded-md text-small font-medium ${state.currentPage === totalPages ? 'opacity-50 cursor-not-allowed text-gray-400' : 'text-gray-900 hover:bg-gray-100 transition-smooth'}"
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
    toast.className = 'fixed bottom-6 right-6 bg-gray-900 text-white px-6 py-4 rounded-md shadow-card z-50 text-small fade-in';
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
