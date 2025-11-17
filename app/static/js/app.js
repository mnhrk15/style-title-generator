/**
 * メインアプリケーション
 */

// 状態管理
const state = {
    templates: [],
    currentPage: 1,
    itemsPerPage: 6,
    features: [],
    toastQueue: []
};

/**
 * アプリケーション初期化
 */
async function init() {
    console.log('Initializing application...');

    // イベントリスナー設定
    setupEventListeners();

    // リップルエフェクトを初期ボタンに適用
    addRippleEffect();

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

    // 性別タブ切り替え
    document.querySelectorAll('.gender-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            const gender = tab.dataset.gender;

            // タブの状態を更新
            document.querySelectorAll('.gender-tab').forEach(t => {
                t.classList.remove('active', 'bg-brand', 'text-white');
                t.classList.add('bg-white', 'text-gray-900');
                t.setAttribute('aria-pressed', 'false');
            });
            tab.classList.add('active', 'bg-brand', 'text-white');
            tab.classList.remove('bg-white', 'text-gray-900');
            tab.setAttribute('aria-pressed', 'true');

            // hidden inputの値を更新
            document.getElementById('gender').value = gender;

            // 特集キーワードを更新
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
    const gender = document.getElementById('gender').value;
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
        <div class="flex flex-wrap gap-3">
            ${filtered.map(f => `
                <button
                    type="button"
                    class="feature-keyword-btn ripple px-4 py-2 bg-gray-100 text-gray-900 rounded-md text-small hover:bg-gray-200 transition-smooth font-medium"
                    data-keyword="${f.keyword}"
                    data-gender="${f.gender}"
                    aria-label="${f.name}を選択"
                >
                    ${f.name}
                </button>
            `).join('')}
        </div>
    `;

    // 特集キーワードボタンのイベントリスナー
    container.querySelectorAll('.feature-keyword-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const keyword = btn.dataset.keyword;
            const keywordGender = btn.dataset.gender;

            document.getElementById('keyword').value = keyword;

            if (keywordGender !== 'both') {
                // タブを切り替え
                const targetTab = document.querySelector(`[data-gender="${keywordGender}"]`);
                if (targetTab) {
                    targetTab.click();
                }
            }

            showToast('キーワードを設定しました', 'info', 2000);
        });
    });

    // リップルエフェクトを適用
    addRippleEffect();
}

/**
 * 生成処理
 */
async function handleGenerate(e) {
    e.preventDefault();

    const formData = {
        keyword: document.getElementById('keyword').value.trim(),
        gender: document.getElementById('gender').value,
        season: document.getElementById('season').value || null,
        count: parseInt(document.getElementById('count').value)
    };

    // バリデーション
    if (!formData.keyword) {
        showToast('キーワードを入力してください', 'error');
        return;
    }

    console.log('[DEBUG] フォームデータ:', formData);

    // UI更新
    showLoading();
    hideResults();

    try {
        // プログレスバー更新
        updateProgress(30, 'スクレイピング中...');

        console.log('[DEBUG] API呼び出し開始:', '/api/generate');

        // API呼び出し
        const response = await fetch('/api/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        console.log('[DEBUG] APIレスポンス受信:', {
            status: response.status,
            statusText: response.statusText,
            ok: response.ok
        });

        updateProgress(60, 'AI生成中...');

        const data = await response.json();

        console.log('[DEBUG] レスポンスデータ:', {
            status: data.status,
            hasTemplates: !!data.data?.templates,
            templateCount: data.data?.templates?.length,
            error: data.error
        });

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

            console.log(`[SUCCESS] Generated ${state.templates.length} templates in ${data.data.generation_time.toFixed(2)}s`);
        } else {
            throw new Error(data.error?.message || '生成に失敗しました');
        }

    } catch (error) {
        console.error('[ERROR] Generation error:', error);
        console.error('[ERROR] Stack trace:', error.stack);
        hideLoading();

        // より詳細なエラーメッセージを表示
        let errorMessage = '生成に失敗しました';
        if (error.message) {
            errorMessage += `: ${error.message}`;
        }
        showToast(errorMessage, 'error', 5000);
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
            showToast('コピーしました', 'success');
        });
    });

    // リップルエフェクトを適用
    addRippleEffect();

    // ページネーション
    renderPagination();
}

/**
 * テンプレートカード作成
 */
function createTemplateCard(template, index) {
    return `
        <div class="bg-white rounded-lg p-8 sm:p-10 fade-in-stagger shadow-card card-hover">
            <div class="flex justify-between items-center mb-6">
                <h3 class="text-lg font-semibold text-gray-900">テンプレート #${index}</h3>
                <button class="copy-card-btn ripple px-4 py-2 bg-gray-100 text-gray-900 rounded-md hover:bg-gray-200 transition-smooth text-small font-medium" aria-label="テンプレート #${index} をコピー">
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
    enhanceProgressBar();
}

/**
 * ローディング非表示
 */
function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
    document.getElementById('generateBtn').disabled = false;

    // プログレスバーをリセット
    const progressBar = document.getElementById('progressBar');
    if (progressBar) {
        progressBar.style.width = '0%';
        progressBar.classList.remove('progress-shimmer');
    }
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
    const progressBar = document.getElementById('progressBar');
    progressBar.style.width = `${percent}%`;
    progressBar.setAttribute('aria-valuenow', percent);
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
    showToast('テンプレートをコピーしました', 'success', 2000);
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
    showToast(`${state.templates.length}件のテンプレートをコピーしました`, 'success', 2000);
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
    showToast('CSVファイルをダウンロードしました', 'success', 2000);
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
    showToast('TXTファイルをダウンロードしました', 'success', 2000);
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
 * トースト表示（改善版）
 * @param {string} message - 表示するメッセージ
 * @param {string} type - トーストタイプ: 'success', 'error', 'info'
 * @param {number} duration - 表示時間（ミリ秒）
 */
function showToast(message, type = 'success', duration = 3000) {
    // トーストコンテナを取得または作成
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'fixed bottom-6 right-6 z-50 space-y-3';
        container.setAttribute('aria-live', 'polite');
        container.setAttribute('aria-atomic', 'true');
        document.body.appendChild(container);
    }

    // アイコンマッピング
    const icons = {
        success: `<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>
        </svg>`,
        error: `<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
        </svg>`,
        info: `<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
        </svg>`
    };

    // 背景色マッピング
    const bgColors = {
        success: 'bg-gray-900',
        error: 'bg-red-600',
        info: 'bg-blue-600'
    };

    // トースト要素作成
    const toast = document.createElement('div');
    toast.className = `${bgColors[type]} text-white px-5 py-3 rounded-md shadow-card text-small toast-enter flex items-center gap-3 min-w-[280px] max-w-md`;
    toast.setAttribute('role', 'alert');

    toast.innerHTML = `
        <div class="flex-shrink-0">
            ${icons[type]}
        </div>
        <div class="flex-1">${escapeHtml(message)}</div>
        <button class="flex-shrink-0 hover:opacity-75 transition-opacity" onclick="this.parentElement.remove()" aria-label="閉じる">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
            </svg>
        </button>
    `;

    container.appendChild(toast);

    // 自動削除
    setTimeout(() => {
        if (toast.parentElement) {
            toast.classList.remove('toast-enter');
            toast.classList.add('toast-exit');
            setTimeout(() => {
                toast.remove();

                // コンテナが空になったら削除
                if (container && container.children.length === 0) {
                    container.remove();
                }
            }, 300);
        }
    }, duration);

    // 最大表示数制限（5個まで）
    while (container.children.length > 5) {
        container.firstChild.remove();
    }
}

/**
 * HTMLエスケープ
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * リップルエフェクト追加
 */
function addRippleEffect() {
    document.querySelectorAll('.ripple').forEach(button => {
        // 既にリスナーが追加されている場合はスキップ
        if (button.dataset.rippleAdded) return;
        button.dataset.rippleAdded = 'true';

        button.addEventListener('click', function(e) {
            // ボタンの位置とサイズを取得
            const rect = this.getBoundingClientRect();
            const ripple = document.createElement('span');
            const size = Math.max(rect.width, rect.height);
            const x = e.clientX - rect.left - size / 2;
            const y = e.clientY - rect.top - size / 2;

            ripple.style.width = ripple.style.height = size + 'px';
            ripple.style.left = x + 'px';
            ripple.style.top = y + 'px';
            ripple.className = 'ripple-effect';

            this.appendChild(ripple);

            setTimeout(() => {
                ripple.remove();
            }, 600);
        });
    });
}

/**
 * プログレスバーにシマー効果を追加
 */
function enhanceProgressBar() {
    const progressBar = document.getElementById('progressBar');
    if (progressBar) {
        progressBar.classList.add('progress-shimmer');
    }
}

/**
 * ローディングボタン状態の切り替え
 */
function toggleButtonLoading(buttonId, isLoading) {
    const button = document.getElementById(buttonId);
    if (!button) return;

    if (isLoading) {
        button.classList.add('btn-loading');
        button.disabled = true;
        button.setAttribute('aria-busy', 'true');
    } else {
        button.classList.remove('btn-loading');
        button.disabled = false;
        button.setAttribute('aria-busy', 'false');
    }
}

// グローバルに公開（ページネーション用）
window.changePage = changePage;

// アプリケーション起動
document.addEventListener('DOMContentLoaded', init);
