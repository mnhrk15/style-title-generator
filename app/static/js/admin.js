/**
 * 管理画面JavaScript - 特集キーワード管理
 */

// グローバル変数
let features = [];
let currentFeatureId = null;
let deleteTargetId = null;

// DOM要素
const elements = {
    loadingIndicator: document.getElementById('loadingIndicator'),
    featuresContainer: document.getElementById('featuresContainer'),
    emptyState: document.getElementById('emptyState'),
    alertContainer: document.getElementById('alertContainer'),

    // ボタン
    createButton: document.getElementById('createButton'),
    cancelButton: document.getElementById('cancelButton'),
    cancelDeleteButton: document.getElementById('cancelDeleteButton'),
    confirmDeleteButton: document.getElementById('confirmDeleteButton'),

    // モーダル
    featureModal: document.getElementById('featureModal'),
    deleteModal: document.getElementById('deleteModal'),
    modalTitle: document.getElementById('modalTitle'),

    // フォーム
    featureForm: document.getElementById('featureForm'),
    featureId: document.getElementById('featureId'),
    featureName: document.getElementById('featureName'),
    featureKeyword: document.getElementById('featureKeyword'),
    featureGender: document.getElementById('featureGender'),
    featureCondition: document.getElementById('featureCondition'),
    featureEnabled: document.getElementById('featureEnabled'),
};

/**
 * API呼び出しヘルパー関数（HTTP Basic認証対応）
 */
async function apiCall(url, options = {}) {
    // HTTP Basic認証のヘッダーを追加
    // ブラウザが自動的に認証情報を送信するため、
    // credentials: 'include' を設定
    const defaultOptions = {
        credentials: 'include',
        headers: {
            'Content-Type': 'application/json',
            ...options.headers,
        },
    };

    const response = await fetch(url, { ...defaultOptions, ...options });

    // 401エラーの場合、認証が必要
    if (response.status === 401) {
        showAlert('認証が必要です。ページをリロードして再度ログインしてください。', 'error');
        throw new Error('Unauthorized');
    }

    if (!response.ok) {
        const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
    }

    // 204 No Contentの場合はnullを返す
    if (response.status === 204) {
        return null;
    }

    return response.json();
}

/**
 * アラート表示
 */
function showAlert(message, type = 'success') {
    const alertColors = {
        success: 'bg-green-50 text-green-800 border-green-200',
        error: 'bg-red-50 text-red-800 border-red-200',
        info: 'bg-blue-50 text-blue-800 border-blue-200',
    };

    const alert = document.createElement('div');
    alert.className = `p-4 rounded-md border ${alertColors[type]} text-medium mb-4`;
    alert.textContent = message;

    elements.alertContainer.innerHTML = '';
    elements.alertContainer.appendChild(alert);

    // 5秒後に自動削除
    setTimeout(() => {
        alert.remove();
    }, 5000);
}

/**
 * ローディング表示切り替え
 */
function setLoading(isLoading) {
    if (isLoading) {
        elements.loadingIndicator.classList.remove('hidden');
        elements.featuresContainer.classList.add('hidden');
        elements.emptyState.classList.add('hidden');
    } else {
        elements.loadingIndicator.classList.add('hidden');
    }
}

/**
 * 特集キーワード一覧取得
 */
async function loadFeatures() {
    try {
        setLoading(true);
        const data = await apiCall('/admin/features');

        features = data.data.features;
        renderFeatures();

    } catch (error) {
        console.error('Error loading features:', error);
        showAlert(`特集キーワードの読み込みに失敗しました: ${error.message}`, 'error');
    } finally {
        setLoading(false);
    }
}

/**
 * 特集キーワード一覧表示
 */
function renderFeatures() {
    elements.featuresContainer.innerHTML = '';

    if (features.length === 0) {
        elements.emptyState.classList.remove('hidden');
        elements.featuresContainer.classList.add('hidden');
        return;
    }

    elements.emptyState.classList.add('hidden');
    elements.featuresContainer.classList.remove('hidden');

    features.forEach(feature => {
        const card = createFeatureCard(feature);
        elements.featuresContainer.appendChild(card);
    });
}

/**
 * 特集キーワードカード作成
 */
function createFeatureCard(feature) {
    const card = document.createElement('div');
    card.className = 'bg-white rounded-lg p-8 shadow-card';

    const genderLabels = {
        ladies: 'レディース',
        mens: 'メンズ',
        both: '両方',
    };

    card.innerHTML = `
        <div class="flex items-start justify-between mb-6">
            <div class="flex-1">
                <div class="flex items-center gap-3 mb-2">
                    <h3 class="text-large text-gray-900">${escapeHtml(feature.name)}</h3>
                    <span class="px-3 py-1 text-small rounded-full ${feature.enabled ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-600'}">
                        ${feature.enabled ? '有効' : '無効'}
                    </span>
                </div>
                <div class="flex items-center gap-4 text-small text-gray-600">
                    <span>キーワード: ${escapeHtml(feature.keyword)}</span>
                    <span>性別: ${genderLabels[feature.gender]}</span>
                </div>
            </div>
            <div class="flex gap-2 ml-4">
                <button
                    onclick="openEditModal('${feature.id}')"
                    class="px-4 py-2 text-small text-brand hover:text-brand-hover font-medium transition-smooth"
                >
                    編集
                </button>
                <button
                    onclick="openDeleteModal('${feature.id}')"
                    class="px-4 py-2 text-small text-red-600 hover:text-red-700 font-medium transition-smooth"
                >
                    削除
                </button>
            </div>
        </div>
        <div class="pt-6 border-t border-gray-100">
            <p class="text-small font-medium text-gray-900 mb-2">条件:</p>
            <p class="text-medium text-gray-600 whitespace-pre-wrap">${escapeHtml(feature.condition)}</p>
        </div>
        <div class="mt-4 text-caption text-gray-500">
            作成日時: ${formatDate(feature.created_at)} | 更新日時: ${formatDate(feature.updated_at)}
        </div>
    `;

    return card;
}

/**
 * 新規作成モーダルを開く
 */
function openCreateModal() {
    currentFeatureId = null;
    elements.modalTitle.textContent = '新規作成';
    elements.featureForm.reset();
    elements.featureEnabled.checked = true;
    elements.featureModal.classList.remove('hidden');
}

/**
 * 編集モーダルを開く
 */
function openEditModal(featureId) {
    const feature = features.find(f => f.id === featureId);
    if (!feature) return;

    currentFeatureId = featureId;
    elements.modalTitle.textContent = '編集';
    elements.featureId.value = feature.id;
    elements.featureName.value = feature.name;
    elements.featureKeyword.value = feature.keyword;
    elements.featureGender.value = feature.gender;
    elements.featureCondition.value = feature.condition;
    elements.featureEnabled.checked = feature.enabled;
    elements.featureModal.classList.remove('hidden');
}

/**
 * モーダルを閉じる
 */
function closeFeatureModal() {
    elements.featureModal.classList.add('hidden');
    elements.featureForm.reset();
    currentFeatureId = null;
}

/**
 * 削除確認モーダルを開く
 */
function openDeleteModal(featureId) {
    deleteTargetId = featureId;
    elements.deleteModal.classList.remove('hidden');
}

/**
 * 削除確認モーダルを閉じる
 */
function closeDeleteModal() {
    elements.deleteModal.classList.add('hidden');
    deleteTargetId = null;
}

/**
 * 特集キーワード保存（新規作成/更新）
 */
async function saveFeature(event) {
    event.preventDefault();

    const featureData = {
        name: elements.featureName.value.trim(),
        keyword: elements.featureKeyword.value.trim(),
        gender: elements.featureGender.value,
        condition: elements.featureCondition.value.trim(),
        enabled: elements.featureEnabled.checked,
    };

    try {
        if (currentFeatureId) {
            // 更新
            await apiCall(`/admin/features/${currentFeatureId}`, {
                method: 'PUT',
                body: JSON.stringify(featureData),
            });
            showAlert('特集キーワードを更新しました', 'success');
        } else {
            // 新規作成
            await apiCall('/admin/features', {
                method: 'POST',
                body: JSON.stringify(featureData),
            });
            showAlert('特集キーワードを作成しました', 'success');
        }

        closeFeatureModal();
        await loadFeatures();

    } catch (error) {
        console.error('Error saving feature:', error);
        showAlert(`保存に失敗しました: ${error.message}`, 'error');
    }
}

/**
 * 特集キーワード削除
 */
async function deleteFeature() {
    if (!deleteTargetId) return;

    try {
        await apiCall(`/admin/features/${deleteTargetId}`, {
            method: 'DELETE',
        });

        showAlert('特集キーワードを削除しました', 'success');
        closeDeleteModal();
        await loadFeatures();

    } catch (error) {
        console.error('Error deleting feature:', error);
        showAlert(`削除に失敗しました: ${error.message}`, 'error');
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
 * 日時フォーマット
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('ja-JP', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
    });
}

/**
 * イベントリスナー設定
 */
function setupEventListeners() {
    // 新規作成ボタン
    elements.createButton.addEventListener('click', openCreateModal);

    // キャンセルボタン
    elements.cancelButton.addEventListener('click', closeFeatureModal);

    // 削除キャンセルボタン
    elements.cancelDeleteButton.addEventListener('click', closeDeleteModal);

    // 削除確定ボタン
    elements.confirmDeleteButton.addEventListener('click', deleteFeature);

    // フォーム送信
    elements.featureForm.addEventListener('submit', saveFeature);

    // モーダル外クリックで閉じる
    elements.featureModal.addEventListener('click', (e) => {
        if (e.target === elements.featureModal) {
            closeFeatureModal();
        }
    });

    elements.deleteModal.addEventListener('click', (e) => {
        if (e.target === elements.deleteModal) {
            closeDeleteModal();
        }
    });

    // ESCキーでモーダルを閉じる
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            if (!elements.featureModal.classList.contains('hidden')) {
                closeFeatureModal();
            }
            if (!elements.deleteModal.classList.contains('hidden')) {
                closeDeleteModal();
            }
        }
    });
}

/**
 * 初期化
 */
function init() {
    setupEventListeners();
    loadFeatures();
}

// ページ読み込み完了後に初期化
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
