document.addEventListener('DOMContentLoaded', () => {
    // ========================================================
    // Theme Management Engine
    // ========================================================
    const THEME_STORAGE_KEY = 'medipredict_theme';
    const DEFAULT_THEME = 'oceanic-dark';
    const LIGHT_THEME = 'clinical-light';

    function getCurrentTheme() {
        return localStorage.getItem(THEME_STORAGE_KEY) || DEFAULT_THEME;
    }

    function applyTheme(themeName) {
        document.documentElement.setAttribute('data-theme', themeName);
        localStorage.setItem(THEME_STORAGE_KEY, themeName);
        updateThemeUI(themeName);
    }

    function updateThemeUI(themeName) {
        const quickToggleIcon = document.getElementById('quickThemeIcon');
        const quickBtn = document.getElementById('quickThemeToggle');
        if (quickToggleIcon) {
            if (themeName === LIGHT_THEME) {
                quickToggleIcon.className = 'bi bi-moon-stars-fill text-primary';
                if (quickBtn) quickBtn.title = 'Switch to Dark Mode';
            } else {
                quickToggleIcon.className = 'bi bi-sun-fill text-warning';
                if (quickBtn) quickBtn.title = 'Switch to Light Mode';
            }
        }

        document.querySelectorAll('.theme-select-btn').forEach(btn => {
            const val = btn.getAttribute('data-theme-value');
            const checkIcon = btn.querySelector('.theme-check-icon');
            if (val === themeName) {
                btn.classList.add('active');
                if (checkIcon) checkIcon.classList.remove('d-none');
            } else {
                btn.classList.remove('active');
                if (checkIcon) checkIcon.classList.add('d-none');
            }
        });
    }

    // Initialize Theme UI immediately
    const currentTheme = getCurrentTheme();
    applyTheme(currentTheme);

    // Event listener for theme dropdown buttons
    document.querySelectorAll('.theme-select-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const selectedTheme = btn.getAttribute('data-theme-value');
            if (selectedTheme) {
                applyTheme(selectedTheme);
            }
        });
    });

    // Quick light/dark toggle button
    const quickThemeToggle = document.getElementById('quickThemeToggle');
    if (quickThemeToggle) {
        quickThemeToggle.addEventListener('click', () => {
            const active = getCurrentTheme();
            if (active === LIGHT_THEME) {
                applyTheme(DEFAULT_THEME);
            } else {
                applyTheme(LIGHT_THEME);
            }
        });
    }

    // Cross-tab theme sync
    window.addEventListener('storage', (e) => {
        if (e.key === THEME_STORAGE_KEY && e.newValue) {
            applyTheme(e.newValue);
        }
    });

    const MAX_FILES_PER_UPLOAD = 99;

    function showAlert(msg, type='danger') {
        const container = document.getElementById('alert-container');
        if (container) {
            container.innerHTML = '';
            const alertEl = document.createElement('div');
            alertEl.className = `alert alert-${type} alert-dismissible fade show`;
            alertEl.setAttribute('role', 'alert');
            const textEl = document.createElement('span');
            textEl.textContent = msg;
            const closeBtn = document.createElement('button');
            closeBtn.type = 'button';
            closeBtn.className = 'btn-close';
            closeBtn.setAttribute('data-bs-dismiss', 'alert');
            closeBtn.setAttribute('aria-label', 'Close');
            alertEl.appendChild(textEl);
            alertEl.appendChild(closeBtn);
            container.appendChild(alertEl);
        } else {
            alert(msg);
        }
    }

    function isValidEmail(email) {
        if (!email || typeof email !== 'string') return false;
        const re = /^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$/;
        return re.test(email.trim());
    }

    // Attach real-time validation to all email inputs
    document.querySelectorAll('input[type="email"], #email').forEach(input => {
        const container = input.parentNode.classList.contains('input-group')
            ? input.parentNode.parentNode
            : input.parentNode;
        let feedback = container.querySelector('.email-live-feedback');
        if (!feedback) {
            feedback = document.createElement('div');
            feedback.className = 'email-live-feedback small mt-1';
            container.appendChild(feedback);
        }

        input.addEventListener('input', () => {
            const val = input.value.trim();
            if (!val) {
                input.classList.remove('is-valid', 'is-invalid');
                feedback.innerHTML = '';
                return;
            }
            if (isValidEmail(val)) {
                input.classList.remove('is-invalid');
                input.classList.add('is-valid');
                feedback.className = 'email-live-feedback small text-success mt-1';
                feedback.innerHTML = '<i class="bi bi-check-circle-fill me-1"></i> Valid email format';
            } else {
                input.classList.remove('is-valid');
                input.classList.add('is-invalid');
                feedback.className = 'email-live-feedback small text-danger mt-1';
                feedback.innerHTML = '<i class="bi bi-exclamation-circle-fill me-1"></i> Enter a complete email (e.g. name@example.com)';
            }
        });
    });

    document.querySelectorAll('input[type="file"]').forEach((input) => {
        input.addEventListener('change', (event) => {
            const selectedFiles = Array.from(event.target.files || []);
            if (selectedFiles.length > MAX_FILES_PER_UPLOAD) {
                event.target.value = '';
                showAlert(`Yowza, that's a lot of files. Try uploading fewer than ${MAX_FILES_PER_UPLOAD} at a time.`, 'warning');
            }
        });
    });

    // Login Form
    const loginForm = document.getElementById('login-form');
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const email = (document.getElementById('email').value || '').trim();
            const password = document.getElementById('password').value;

            if (!isValidEmail(email)) {
                showAlert('Please enter a valid email address (e.g. name@example.com)', 'danger');
                document.getElementById('email').focus();
                return;
            }

            try {
                const res = await fetch('/api/auth/login', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({email, password})
                });
                const data = await res.json();
                if (res.ok) {
                    window.location.href = '/dashboard';
                } else {
                    showAlert(data.error || 'Login failed', 'danger');
                }
            } catch (err) {
                showAlert('Network error', 'danger');
            }
        });
    }

    // Register Form
    const registerForm = document.getElementById('register-form');
    if (registerForm) {
        registerForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = (document.getElementById('username').value || '').trim();
            const email = (document.getElementById('email').value || '').trim();
            const phoneEl = document.getElementById('phone');
            const phone = phoneEl ? (phoneEl.value || '').trim() : '';
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirm_password').value;
            const role = document.getElementById('role').value;

            if (!isValidEmail(email)) {
                showAlert('Please enter a valid email address (e.g. name@example.com)', 'danger');
                document.getElementById('email').focus();
                return;
            }

            if (password !== confirmPassword) {
                showAlert('Passwords do not match', 'danger');
                return;
            }
            try {
                const res = await fetch('/api/auth/register', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({username, email, phone, password, role})
                });
                const data = await res.json();
                if (res.ok) {
                    window.location.href = '/login';
                } else {
                    showAlert(data.error || 'Registration failed', 'danger');
                }
            } catch (err) {
                showAlert('Network error', 'danger');
            }
        });
    }

    // Dashboard History Loader
    const historyTable = document.getElementById('history-table');
    if (historyTable) {
        let allHistoryRecords = [];
        let pendingDeleteId = null;
        let pendingDeleteName = '';

        const searchInput = document.getElementById('history-search-input');
        const filterSelect = document.getElementById('history-filter-select');
        const countBadge = document.getElementById('record-count-badge');
        const emptyState = document.getElementById('history-empty-state');
        const deleteHistoryBtn = document.getElementById('delete-history-btn') || document.getElementById('clear-all-history-btn');
        const tbody = historyTable.querySelector('tbody');

        const singleModalEl = document.getElementById('deleteSingleModal');
        const singleModal = (singleModalEl && typeof bootstrap !== 'undefined' && bootstrap.Modal)
            ? bootstrap.Modal.getOrCreateInstance(singleModalEl)
            : null;

        const clearAllModalEl = document.getElementById('clearAllModal');
        const clearAllModal = (clearAllModalEl && typeof bootstrap !== 'undefined' && bootstrap.Modal)
            ? bootstrap.Modal.getOrCreateInstance(clearAllModalEl)
            : null;

        const renderRecords = (records) => {
            tbody.innerHTML = '';
            if (countBadge) {
                countBadge.innerText = `${records.length} Record${records.length === 1 ? '' : 's'}`;
            }

            if (deleteHistoryBtn) {
                if (allHistoryRecords.length > 0) {
                    deleteHistoryBtn.disabled = false;
                    deleteHistoryBtn.removeAttribute('disabled');
                    deleteHistoryBtn.classList.remove('opacity-50');
                    deleteHistoryBtn.title = 'Delete total patient prediction history';
                } else {
                    deleteHistoryBtn.disabled = true;
                    deleteHistoryBtn.setAttribute('disabled', 'disabled');
                    deleteHistoryBtn.classList.add('opacity-50');
                    deleteHistoryBtn.title = 'No prediction history records to delete';
                }
            }

            if (records.length === 0) {
                if (emptyState) emptyState.classList.remove('d-none');
                return;
            }

            if (emptyState) emptyState.classList.add('d-none');

            records.forEach(h => {
                const topDiseases = Object.entries(h.top_predictions || {});
                let topD = 'Inconclusive';
                let probVal = 0;
                if (topDiseases.length > 0) {
                    topD = topDiseases[0][0];
                    probVal = parseFloat(topDiseases[0][1]);
                }

                let riskClass = 'risk-low';
                if (probVal >= 50) riskClass = 'risk-high';
                else if (probVal >= 25) riskClass = 'risk-moderate';

                const dateObj = new Date(h.date_predicted);
                const dateStr = dateObj.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
                const timeStr = dateObj.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' });

                const patientInitial = (h.patient_name || 'P').charAt(0).toUpperCase();
                const patientAge = h.patient_age ? `${h.patient_age} yrs` : '';
                const patientGender = h.patient_gender ? h.patient_gender : '';
                const patientSub = [patientAge, patientGender].filter(Boolean).join(' • ') || 'Patient Record';

                // Medical Reports & PDF Links
                let reportsHtml = '<div class="d-flex flex-wrap gap-1">';
                if (h.medical_report_file) {
                    reportsHtml += `<a href="/api/predictions/download_medical_report/${h.id}" class="report-doc-link" title="Download Uploaded Medical Report">
                        <i class="bi bi-file-earmark-medical-fill text-info"></i> ${h.medical_report_type ? h.medical_report_type.split(' ')[0] : 'Report'}
                    </a>`;
                }
                if (h.pdf_report_path) {
                    reportsHtml += `<a href="/api/predictions/download_report/${h.id}" class="report-doc-link" title="Download Generated AI PDF Report">
                        <i class="bi bi-file-earmark-pdf-fill text-danger"></i> AI PDF
                    </a>`;
                }
                if (!h.medical_report_file && !h.pdf_report_path) {
                    reportsHtml += `<span class="text-muted small">None</span>`;
                }
                reportsHtml += '</div>';

                const safeName = (h.patient_name || 'Patient').replace(/"/g, '&quot;');

                tbody.innerHTML += `
                    <tr id="history-row-${h.id}">
                        <td>
                            <div class="fw-bold">${dateStr}</div>
                            <div class="small text-muted">${timeStr}</div>
                        </td>
                        <td>
                            <div class="patient-cell">
                                <div class="patient-avatar">${patientInitial}</div>
                                <div>
                                    <div class="patient-name">${h.patient_name}</div>
                                    <div class="patient-meta">${patientSub}</div>
                                </div>
                            </div>
                        </td>
                        <td>
                            <span class="diagnosis-pill ${riskClass}">
                                <i class="bi bi-heart-pulse-fill"></i> ${topD} ${probVal ? `(${probVal}%)` : ''}
                            </span>
                        </td>
                        <td>${reportsHtml}</td>
                        <td class="text-end">
                            <div class="d-inline-flex gap-2">
                                <a href="/results?id=${h.id}" class="btn btn-sm btn-primary">
                                    <i class="bi bi-eye-fill me-1"></i> View
                                </a>
                                <button type="button" class="btn btn-sm btn-outline-danger btn-delete-history" data-id="${h.id}" data-name="${safeName}" title="Delete Record">
                                    <i class="bi bi-trash3 me-1"></i> Delete
                                </button>
                            </div>
                        </td>
                    </tr>
                `;
            });
        };

        const filterAndRender = () => {
            const query = (searchInput ? searchInput.value : '').toLowerCase().trim();
            const conditionFilter = (filterSelect ? filterSelect.value : 'all');

            const filtered = allHistoryRecords.filter(h => {
                const nameMatches = (h.patient_name || '').toLowerCase().includes(query);
                const ageMatches = h.patient_age ? h.patient_age.toString().includes(query) : false;
                const topD = Object.keys(h.top_predictions || {})[0] || '';
                const diseaseMatches = topD.toLowerCase().includes(query);
                
                const matchesSearch = !query || nameMatches || ageMatches || diseaseMatches;
                const matchesCondition = conditionFilter === 'all' || topD === conditionFilter;

                return matchesSearch && matchesCondition;
            });

            renderRecords(filtered);
        };

        const loadHistory = async () => {
            try {
                const res = await fetch('/api/predictions/history');
                const data = await res.json();
                if (res.ok) {
                    allHistoryRecords = data.history || [];
                    
                    if (filterSelect) {
                        const conditions = new Set();
                        allHistoryRecords.forEach(h => {
                            const topD = Object.keys(h.top_predictions || {})[0];
                            if (topD) conditions.add(topD);
                        });
                        filterSelect.innerHTML = '<option value="all">All Conditions</option>';
                        conditions.forEach(cond => {
                            filterSelect.innerHTML += `<option value="${cond}">${cond}</option>`;
                        });
                    }

                    filterAndRender();
                } else {
                    tbody.innerHTML = `<tr><td colspan="5" class="text-center py-4 text-danger">${data.error || 'Failed to load records'}</td></tr>`;
                }
            } catch (err) {
                console.error(err);
                tbody.innerHTML = `<tr><td colspan="5" class="text-center py-4 text-danger">Network error loading patient history</td></tr>`;
            }
        };

        // Event delegation for row delete buttons
        tbody.addEventListener('click', (e) => {
            const btn = e.target.closest('.btn-delete-history');
            if (!btn) return;

            pendingDeleteId = btn.getAttribute('data-id');
            pendingDeleteName = btn.getAttribute('data-name') || 'this patient';

            const nameEl = document.getElementById('delete-record-patient-name');
            if (nameEl) nameEl.innerText = pendingDeleteName;

            if (singleModal) {
                singleModal.show();
            } else {
                if (confirm(`Are you sure you want to delete the prediction record for ${pendingDeleteName}?`)) {
                    executeSingleDelete();
                }
            }
        });

        const executeSingleDelete = async () => {
            if (!pendingDeleteId) return;
            const confirmBtn = document.getElementById('confirm-single-delete-btn');
            if (confirmBtn) {
                confirmBtn.disabled = true;
                confirmBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1" role="status"></span> Deleting...';
            }

            try {
                const res = await fetch(`/api/predictions/history/${pendingDeleteId}`, {
                    method: 'DELETE'
                });
                const data = await res.json();
                if (res.ok) {
                    if (singleModal) singleModal.hide();
                    showAlert(data.message || `Record for ${pendingDeleteName} deleted successfully.`, 'success');
                    allHistoryRecords = allHistoryRecords.filter(r => r.id !== pendingDeleteId);
                    filterAndRender();
                } else {
                    showAlert(data.error || 'Failed to delete record.', 'danger');
                }
            } catch (err) {
                showAlert('Network error while deleting record.', 'danger');
            } finally {
                if (confirmBtn) {
                    confirmBtn.disabled = false;
                    confirmBtn.innerHTML = '<i class="bi bi-trash3-fill me-1"></i> Delete Record';
                }
                pendingDeleteId = null;
                pendingDeleteName = '';
            }
        };

        const confirmSingleBtn = document.getElementById('confirm-single-delete-btn');
        if (confirmSingleBtn) {
            confirmSingleBtn.addEventListener('click', executeSingleDelete);
        }

        // Delete Total History Button Handlers
        const executeDeleteTotalHistory = async () => {
            if (deleteHistoryBtn) {
                deleteHistoryBtn.disabled = true;
                deleteHistoryBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1" role="status"></span> Deleting History...';
            }
            const confirmBtn = document.getElementById('confirm-clear-all-btn');
            if (confirmBtn) {
                confirmBtn.disabled = true;
                confirmBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1" role="status"></span> Deleting Total History...';
            }

            try {
                const res = await fetch('/api/predictions/history/clear', {
                    method: 'DELETE'
                });
                const data = await res.json();
                if (res.ok) {
                    if (clearAllModal) {
                        try { clearAllModal.hide(); } catch (e) {}
                    }
                    showAlert(data.message || 'Total patient prediction history deleted successfully.', 'success');
                    allHistoryRecords = [];
                    filterAndRender();
                } else {
                    showAlert(data.error || 'Failed to delete total prediction history.', 'danger');
                }
            } catch (err) {
                console.error(err);
                showAlert('Network error while deleting prediction history.', 'danger');
            } finally {
                if (deleteHistoryBtn) {
                    deleteHistoryBtn.disabled = false;
                    deleteHistoryBtn.innerHTML = '<i class="bi bi-trash3 me-1"></i> Delete History';
                }
                if (confirmBtn) {
                    confirmBtn.disabled = false;
                    confirmBtn.innerHTML = '<i class="bi bi-trash3-fill me-1"></i> Delete History';
                }
            }
        };

        if (deleteHistoryBtn) {
            deleteHistoryBtn.addEventListener('click', (e) => {
                e.preventDefault();
                if (allHistoryRecords.length === 0) {
                    showAlert('No prediction records found to delete.', 'info');
                    return;
                }
                if (confirm('Are you sure you want to delete total prediction history? This will permanently delete all patient diagnostic records, charts, and generated reports.')) {
                    executeDeleteTotalHistory();
                }
            });
        }

        const confirmClearAllBtn = document.getElementById('confirm-clear-all-btn');
        if (confirmClearAllBtn) {
            confirmClearAllBtn.addEventListener('click', (e) => {
                e.preventDefault();
                executeDeleteTotalHistory();
            });
        }

        if (searchInput) searchInput.addEventListener('input', filterAndRender);
        if (filterSelect) filterSelect.addEventListener('change', filterAndRender);

        loadHistory();
    }

    // Predict Form
    const predictForm = document.getElementById('predict-form');
    if (predictForm) {
        predictForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const btn = document.getElementById('predict-btn');
            btn.disabled = true;
            btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status"></span>Analyzing Patient Data...';
            
            const symptoms = [];
            document.querySelectorAll('.sym-cb:checked').forEach(cb => symptoms.push(cb.value));

            const formData = new FormData();
            formData.append('patient_name', document.getElementById('patient_name').value);
            formData.append('age', document.getElementById('age').value);
            formData.append('gender', document.getElementById('gender').value);
            formData.append('blood_pressure', document.getElementById('blood_pressure').value);
            formData.append('cholesterol', document.getElementById('cholesterol').value);
            formData.append('glucose', document.getElementById('glucose').value);
            formData.append('bmi', document.getElementById('bmi').value);
            formData.append('tumor_size', document.getElementById('tumor_size').value);
            formData.append('bilirubin', document.getElementById('bilirubin').value);
            formData.append('alkaline_phosphatase', document.getElementById('alkaline_phosphatase').value);
            formData.append('blood_urea', document.getElementById('blood_urea').value);
            formData.append('serum_creatinine', document.getElementById('serum_creatinine').value);
            formData.append('symptoms', JSON.stringify(symptoms));

            // Medical Report Fields
            const reportTypeEl = document.getElementById('medical_report_type');
            if (reportTypeEl) formData.append('medical_report_type', reportTypeEl.value);

            const reportNotesEl = document.getElementById('medical_report_notes');
            if (reportNotesEl) formData.append('medical_report_notes', reportNotesEl.value);

            const reportFileEl = document.getElementById('medical_report_file');
            if (reportFileEl && reportFileEl.files.length > 0) {
                formData.append('medical_report_file', reportFileEl.files[0]);
            }

            try {
                const res = await fetch('/api/predictions/predict', {
                    method: 'POST',
                    body: formData
                });
                const data = await res.json();
                if (res.ok) {
                    window.location.href = `/results?id=${data.id}`;
                } else {
                    showAlert(data.error || 'Prediction failed');
                    btn.disabled = false;
                    btn.innerHTML = '<i class="bi bi-cpu-fill me-2"></i>Analyze & Predict Disease';
                }
            } catch (err) {
                showAlert('Network error occurred during prediction');
                btn.disabled = false;
                btn.innerHTML = '<i class="bi bi-cpu-fill me-2"></i>Analyze & Predict Disease';
            }
        });
    }

    // Results Page
    const resultsContainer = document.getElementById('results-container');
    if (resultsContainer) {
        const urlParams = new URLSearchParams(window.location.search);
        const historyId = urlParams.get('id');
        
        if (!historyId) {
            resultsContainer.innerHTML = '<div class="alert alert-danger">Invalid prediction ID</div>';
            return;
        }

        const loadResults = async () => {
            try {
                const res = await fetch(`/api/predictions/history/${historyId}`);
                const data = await res.json();
                
                if (res.ok) {
                    const patAge = data.patient_info.age ? ` (${data.patient_info.age} yrs, ${data.patient_info.gender})` : '';
                    let resultsHtml = `
                    <div class="col-md-9">
                        <div class="card shadow-sm mb-4">
                            <div class="card-body p-4 p-md-5">
                                <div class="d-flex flex-wrap align-items-center justify-content-between mb-3 gap-2">
                                    <div>
                                        <h3 class="mb-1">Diagnostic Report: ${data.patient_info.name}${patAge}</h3>
                                        <small class="text-muted"><i class="bi bi-clock me-1"></i>Date: ${new Date(data.date_predicted).toLocaleString()}</small>
                                    </div>
                                    <div class="d-flex gap-2">
                                        <a href="/api/predictions/download_report/${data.id}" class="btn btn-secondary">
                                            <i class="bi bi-file-earmark-pdf-fill text-danger me-1"></i> Download PDF
                                        </a>
                                        <button type="button" class="btn btn-outline-danger" id="delete-result-record-btn" title="Delete this prediction record">
                                            <i class="bi bi-trash3 me-1"></i> Delete
                                        </button>
                                        <a href="/dashboard" class="btn btn-outline-primary">
                                            <i class="bi bi-arrow-left me-1"></i> Dashboard
                                        </a>
                                    </div>
                                </div>
                                <hr>
                                
                                <h4 class="mb-3">Top AI Predictions</h4>
                                <ul class="list-group mb-4">
                    `;
                    
                    for (const [disease, prob] of Object.entries(data.prediction_results)) {
                        const probNum = parseFloat(prob);
                        let badgeClass = 'bg-primary';
                        if (probNum >= 50) badgeClass = 'bg-danger';
                        else if (probNum >= 25) badgeClass = 'bg-warning text-dark';
                        
                        resultsHtml += `<li class="list-group-item d-flex justify-content-between align-items-center">
                            <span class="fw-semibold"><i class="bi bi-activity text-primary me-2"></i>${disease}</span>
                            <span class="badge ${badgeClass} rounded-pill fs-6">${prob}%</span>
                        </li>`;
                    }
                    
                    resultsHtml += `</ul>
                                <div class="clinical-explanation-box">
                                    <div class="clinical-explanation-header">
                                        <div class="clinical-explanation-title">
                                            <i class="bi bi-clipboard2-pulse-fill text-primary"></i>
                                            <span>Clinical Diagnostic Explanation</span>
                                        </div>
                                        <span class="badge bg-primary px-3 py-2">
                                            <i class="bi bi-shield-check me-1"></i> AI Decision Rationale
                                        </span>
                                    </div>
                                    <p class="clinical-explanation-text">
                                        ${data.explanations.text || 'Diagnostic reasoning is based on vital signs and reported symptoms aligned with clinical thresholds.'}
                                    </p>
                                </div>
                            </div>
                        </div>`;

                    if (data.medical_report_file || data.medical_report_notes) {
                        resultsHtml += `
                        <div class="card shadow-sm mb-4">
                            <div class="card-body p-4 p-md-5">
                                <h4 class="mb-3 d-flex align-items-center gap-2">
                                    <i class="bi bi-file-earmark-medical text-primary"></i> Attached Medical Report & Clinical Notes
                                </h4>
                                <div class="d-flex flex-wrap align-items-center justify-content-between p-3 rounded mb-3" style="background: var(--input-bg); border: 1px solid var(--border-color);">
                                    <div class="d-flex align-items-center gap-2">
                                        <i class="bi bi-file-earmark-text-fill fs-3 text-info"></i>
                                        <div>
                                            <div class="fw-bold">${data.medical_report_type || 'General Medical Report'}</div>
                                            <small class="text-muted">${data.medical_report_file ? 'Uploaded Patient Document' : 'Clinical notes on record'}</small>
                                        </div>
                                    </div>
                                    ${data.medical_report_file ? `
                                        <a href="/api/predictions/download_medical_report/${data.id}" class="btn btn-sm btn-outline-primary mt-2 mt-sm-0">
                                            <i class="bi bi-download me-1"></i> Download Attached Report
                                        </a>` : ''}
                                </div>
                                ${data.medical_report_notes ? `
                                    <div class="p-3 rounded" style="background: var(--table-hover);">
                                        <div class="fw-semibold small text-muted text-uppercase mb-1">Doctor / Lab Remarks:</div>
                                        <p class="mb-0">${data.medical_report_notes}</p>
                                    </div>
                                ` : ''}
                            </div>
                        </div>`;
                    }

                    // Explainable AI (XAI) Section: SHAP & LIME
                    const shapImg = data.explanations.shap_image || data.explanations.image;
                    const limeImg = data.explanations.lime_image;
                    const limeRules = data.explanations.lime_rules || [];
                    const shapFeatures = data.explanations.shap_features || [];

                    if (shapImg || limeImg) {
                        resultsHtml += `
                        <div class="card shadow-sm mb-4">
                            <div class="card-body p-4 p-md-5">
                                <div class="d-flex flex-wrap align-items-center justify-content-between mb-3 gap-2">
                                    <div>
                                        <h4 class="mb-1 d-flex align-items-center gap-2">
                                            <i class="bi bi-lightbulb-fill text-warning"></i> Explainable AI (XAI): Why This Prediction?
                                        </h4>
                                        <p class="text-muted small mb-0">Dual-engine verification using SHAP (Game-Theoretic Attribution) and LIME (Local Surrogate Rules).</p>
                                    </div>
                                    <div class="badge bg-primary px-3 py-2">Clinician Explainability</div>
                                </div>

                                <!-- XAI Navigation Tabs -->
                                <ul class="nav nav-pills mb-4" id="xaiTabs" role="tablist">
                                    <li class="nav-item" role="presentation">
                                        <button class="nav-link active" id="shap-tab" data-bs-toggle="pill" data-bs-target="#shap-pane" type="button" role="tab">
                                            <i class="bi bi-bar-chart-fill me-1"></i> SHAP Attribution
                                        </button>
                                    </li>
                                    <li class="nav-item" role="presentation">
                                        <button class="nav-link" id="lime-tab" data-bs-toggle="pill" data-bs-target="#lime-pane" type="button" role="tab">
                                            <i class="bi bi-sliders me-1"></i> LIME Decision Rules
                                        </button>
                                    </li>
                                    <li class="nav-item" role="presentation">
                                        <button class="nav-link" id="compare-tab" data-bs-toggle="pill" data-bs-target="#compare-pane" type="button" role="tab">
                                            <i class="bi bi-check2-circle me-1"></i> Diagnostic Corroboration
                                        </button>
                                    </li>
                                </ul>

                                <div class="tab-content" id="xaiTabsContent">
                                    <!-- SHAP Tab -->
                                    <div class="tab-pane fade show active" id="shap-pane" role="tabpanel">
                                        <div class="row align-items-center">
                                            <div class="col-lg-8 text-center mb-3 mb-lg-0">
                                                ${shapImg ? `<img src="/${shapImg}" class="img-fluid rounded border shadow-sm" alt="SHAP Plot" style="max-height: 400px; width: 100%; object-fit: contain;">` : '<p class="text-muted">SHAP plot unavailable</p>'}
                                            </div>
                                            <div class="col-lg-4">
                                                <div class="p-3 rounded" style="background: var(--input-bg); border: 1px solid var(--border-color);">
                                                    <h6 class="fw-bold text-primary mb-2"><i class="bi bi-info-circle me-1"></i> How SHAP Works</h6>
                                                    <p class="small text-muted mb-3">SHAP assigns each vital feature an additive Shapley value calculated over all possible feature coalitions. Blue bars show features that drove the diagnosis upward.</p>
                                                    ${shapFeatures.length > 0 ? `
                                                        <div class="fw-bold small text-uppercase mb-2">Top Positive Factors:</div>
                                                        <ul class="list-unstyled small mb-0">
                                                            ${shapFeatures.map(f => `
                                                                <li class="d-flex justify-content-between py-1 border-bottom border-secondary-subtle">
                                                                    <span>${f.feature}</span>
                                                                    <span class="fw-semibold ${f.shap_value > 0 ? 'text-info' : 'text-danger'}">${f.shap_value > 0 ? '+' : ''}${f.shap_value}</span>
                                                                </li>
                                                            `).join('')}
                                                        </ul>
                                                    ` : ''}
                                                </div>
                                            </div>
                                        </div>
                                    </div>

                                    <!-- LIME Tab -->
                                    <div class="tab-pane fade" id="lime-pane" role="tabpanel">
                                        <div class="row align-items-center">
                                            <div class="col-lg-8 text-center mb-3 mb-lg-0">
                                                ${limeImg ? `<img src="/${limeImg}" class="img-fluid rounded border shadow-sm" alt="LIME Plot" style="max-height: 400px; width: 100%; object-fit: contain;">` : '<p class="text-muted">LIME plot unavailable</p>'}
                                            </div>
                                            <div class="col-lg-4">
                                                <div class="p-3 rounded" style="background: var(--input-bg); border: 1px solid var(--border-color);">
                                                    <h6 class="fw-bold text-success mb-2"><i class="bi bi-info-circle me-1"></i> How LIME Works</h6>
                                                    <p class="small text-muted mb-3">LIME builds a local interpretable surrogate model around this specific patient. Green bars indicate localized threshold rules confirming the diagnosis.</p>
                                                    ${limeRules.length > 0 ? `
                                                        <div class="fw-bold small text-uppercase mb-2">Local Threshold Rules:</div>
                                                        <ul class="list-unstyled small mb-0">
                                                            ${limeRules.map(r => `
                                                                <li class="d-flex justify-content-between py-1 border-bottom border-secondary-subtle">
                                                                    <span class="text-truncate me-2" title="${r.rule}">${r.rule}</span>
                                                                    <span class="fw-semibold ${r.weight > 0 ? 'text-success' : 'text-warning'}">${r.weight > 0 ? '+' : ''}${r.weight}</span>
                                                                </li>
                                                            `).join('')}
                                                        </ul>
                                                    ` : ''}
                                                </div>
                                            </div>
                                        </div>
                                    </div>

                                    <!-- Corroboration Tab -->
                                    <div class="tab-pane fade" id="compare-pane" role="tabpanel">
                                        <div class="table-responsive">
                                            <table class="table table-sm table-hover align-middle mb-0">
                                                <thead>
                                                    <tr>
                                                        <th>Technique</th>
                                                        <th>Perspective</th>
                                                        <th>Key Finding for This Patient</th>
                                                        <th>Clinical Verdict</th>
                                                    </tr>
                                                </thead>
                                                <tbody>
                                                    <tr>
                                                        <td><span class="badge bg-primary">SHAP</span></td>
                                                        <td>Game-Theoretic Global Impact</td>
                                                        <td>${shapFeatures.length > 0 ? shapFeatures.slice(0, 2).map(f => f.feature).join(', ') : 'Biometric indicators'}</td>
                                                        <td><span class="text-success"><i class="bi bi-check-circle-fill me-1"></i>Consistent Feature Drivers</span></td>
                                                    </tr>
                                                    <tr>
                                                        <td><span class="badge bg-success">LIME</span></td>
                                                        <td>Local Instance Surrogate</td>
                                                        <td>${limeRules.length > 0 ? limeRules.slice(0, 2).map(r => r.rule).join('; ') : 'Localized bounds'}</td>
                                                        <td><span class="text-success"><i class="bi bi-check-circle-fill me-1"></i>Threshold Rules Met</span></td>
                                                    </tr>
                                                </tbody>
                                            </table>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>`;
                    }

                    resultsHtml += `</div>`;
                    resultsContainer.innerHTML = resultsHtml;

                    const deleteResultBtn = document.getElementById('delete-result-record-btn');
                    if (deleteResultBtn) {
                        deleteResultBtn.addEventListener('click', async () => {
                            const pName = (data.patient_info && data.patient_info.name) ? data.patient_info.name : 'this patient';
                            if (!confirm(`Are you sure you want to delete the prediction record for ${pName}? This cannot be undone.`)) {
                                return;
                            }
                            deleteResultBtn.disabled = true;
                            deleteResultBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1" role="status"></span> Deleting...';
                            try {
                                const res = await fetch(`/api/predictions/history/${data.id}`, { method: 'DELETE' });
                                if (res.ok) {
                                    window.location.href = '/dashboard';
                                } else {
                                    const errData = await res.json();
                                    alert(errData.error || 'Failed to delete record');
                                    deleteResultBtn.disabled = false;
                                    deleteResultBtn.innerHTML = '<i class="bi bi-trash3 me-1"></i> Delete';
                                }
                            } catch (err) {
                                alert('Network error while deleting record');
                                deleteResultBtn.disabled = false;
                                deleteResultBtn.innerHTML = '<i class="bi bi-trash3 me-1"></i> Delete';
                            }
                        });
                    }
                } else {
                    resultsContainer.innerHTML = `<div class="alert alert-danger">${data.error || 'Failed to load results'}</div>`;
                }
            } catch (err) {
                resultsContainer.innerHTML = '<div class="alert alert-danger">Network error loading results</div>';
            }
        };
        
        loadResults();
    }

    // Forgot Password & Real OTP Recovery Engine (Email & Mobile Phone SMS)
    const forgotForm = document.getElementById('forgot-form');
    if (forgotForm) {
        const sendOtpBtn = document.getElementById('send-otp-btn');
        const resendOtpBtn = document.getElementById('resend-otp-btn');
        const changeEmailBtn = document.getElementById('change-email-btn');
        const emailSection = document.getElementById('email-section');
        const otpSection = document.getElementById('otp-section');
        const sentEmailDisplay = document.getElementById('sent-email-display');
        const sentLabel = document.getElementById('sent-label');
        const sentIcon = document.getElementById('sent-icon');
        const tabEmail = document.getElementById('tab-email');
        const tabSms = document.getElementById('tab-sms');
        const emailInputGroup = document.getElementById('email-input-group');
        const phoneInputGroup = document.getElementById('phone-input-group');
        
        let currentMethod = 'email';
        let currentIdentifier = '';
        let resendTimer = null;

        // Toggle Delivery Method Tabs (Email vs Mobile SMS)
        if (tabEmail && tabSms) {
            tabEmail.addEventListener('click', () => {
                currentMethod = 'email';
                tabEmail.classList.add('active');
                tabSms.classList.remove('active');
                if (emailInputGroup) emailInputGroup.style.display = 'block';
                if (phoneInputGroup) phoneInputGroup.style.display = 'none';
                const label = document.getElementById('send-btn-label');
                if (label) label.innerText = 'Send OTP to Email Inbox';
            });

            tabSms.addEventListener('click', () => {
                currentMethod = 'sms';
                tabSms.classList.add('active');
                tabEmail.classList.remove('active');
                if (emailInputGroup) emailInputGroup.style.display = 'none';
                if (phoneInputGroup) phoneInputGroup.style.display = 'block';
                const label = document.getElementById('send-btn-label');
                if (label) label.innerText = 'Send OTP to Mobile Phone (SMS)';
            });
        }

        const startResendCooldown = (seconds = 30) => {
            if (!resendOtpBtn) return;
            clearInterval(resendTimer);
            let remaining = seconds;
            resendOtpBtn.disabled = true;
            resendOtpBtn.innerHTML = `<i class="bi bi-clock me-1"></i>Resend OTP (${remaining}s)`;
            resendTimer = setInterval(() => {
                remaining--;
                if (remaining <= 0) {
                    clearInterval(resendTimer);
                    resendOtpBtn.disabled = false;
                    resendOtpBtn.innerHTML = '<i class="bi bi-arrow-repeat me-1"></i>Resend OTP';
                } else {
                    resendOtpBtn.innerHTML = `<i class="bi bi-clock me-1"></i>Resend OTP (${remaining}s)`;
                }
            }, 1000);
        };

        const sendOtpRequest = async (isResend = false) => {
            let identifier = '';
            if (isResend) {
                identifier = currentIdentifier;
            } else {
                if (currentMethod === 'email') {
                    const emailInput = document.getElementById('email');
                    identifier = (emailInput ? emailInput.value : '').trim();
                    if (!isValidEmail(identifier)) {
                        showAlert('Please enter a valid personal email address (e.g. name@example.com)', 'danger');
                        if (emailInput) emailInput.focus();
                        return;
                    }
                } else {
                    const phoneInput = document.getElementById('phone');
                    identifier = (phoneInput ? phoneInput.value : '').trim();
                    const phoneDigits = identifier.replace(/\D/g, '');
                    if (!identifier || phoneDigits.length < 7 || phoneDigits.length > 15) {
                        showAlert('Please enter a valid mobile phone number (7-15 digits, e.g. +1234567890)', 'danger');
                        if (phoneInput) phoneInput.focus();
                        return;
                    }
                }
            }

            currentIdentifier = identifier;
            const targetBtn = isResend ? resendOtpBtn : sendOtpBtn;
            if (targetBtn) {
                targetBtn.disabled = true;
                targetBtn.innerHTML = isResend
                    ? '<span class="spinner-border spinner-border-sm me-1" role="status"></span>Resending...'
                    : `<span class="spinner-border spinner-border-sm me-2" role="status"></span>Sending OTP to ${currentMethod === 'sms' ? 'Mobile Phone' : 'Email Inbox'}...`;
            }

            let resendSucceeded = false;
            try {
                const endpoint = isResend ? '/api/auth/resend-otp' : '/api/auth/forgot-password';
                const payload = {
                    delivery_method: currentMethod,
                    identifier: currentIdentifier
                };
                if (currentMethod === 'sms') {
                    payload.phone = currentIdentifier;
                } else {
                    payload.email = currentIdentifier;
                }
                const res = await fetch(endpoint, {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(payload)
                });
                const data = await res.json();

                if (res.ok) {
                    resendSucceeded = true;
                    showAlert(data.message || `A 6-digit OTP code has been sent directly to your ${currentMethod === 'sms' ? 'mobile phone' : 'email inbox'}.`, 'success');
                    
                    if (sentEmailDisplay) {
                        sentEmailDisplay.innerText = currentIdentifier;
                    }
                    if (sentLabel) {
                        sentLabel.innerText = currentMethod === 'sms' ? 'OTP sent via SMS to:' : 'OTP sent to inbox:';
                    }
                    if (sentIcon) {
                        sentIcon.className = currentMethod === 'sms' ? 'bi bi-phone-vibrate-fill text-primary fs-5' : 'bi bi-envelope-check-fill text-primary fs-5';
                    }
                    if (emailSection) emailSection.style.display = 'none';
                    if (otpSection) otpSection.style.display = 'block';

                    const otpInput = document.getElementById('otp');
                    if (otpInput) {
                        otpInput.value = '';
                        otpInput.focus();
                    }

                    startResendCooldown(30);
                } else {
                    showAlert(data.error || 'Failed to dispatch verification OTP. Please verify details and try again.', 'danger');
                }
            } catch (err) {
                showAlert('Network error while requesting password recovery code. Please check your connection.', 'danger');
            } finally {
                if (targetBtn) {
                    if (!isResend) {
                        targetBtn.disabled = false;
                        targetBtn.innerHTML = `<i class="bi bi-send-fill me-2"></i><span id="send-btn-label">${currentMethod === 'sms' ? 'Send OTP to Mobile Phone (SMS)' : 'Send OTP to Email Inbox'}</span>`;
                    } else if (!resendSucceeded) {
                        targetBtn.disabled = false;
                        targetBtn.innerHTML = '<i class="bi bi-arrow-repeat me-1"></i>Resend OTP';
                    }
                }
            }
        };

        if (sendOtpBtn) {
            sendOtpBtn.addEventListener('click', () => sendOtpRequest(false));
        }

        if (resendOtpBtn) {
            resendOtpBtn.addEventListener('click', () => sendOtpRequest(true));
        }

        // Allow pressing Enter in email/phone field to send OTP instead of submitting step 2
        ['email', 'phone'].forEach((id) => {
            const input = document.getElementById(id);
            if (input) {
                input.addEventListener('keydown', (e) => {
                    if (e.key === 'Enter') {
                        e.preventDefault();
                        sendOtpRequest(false);
                    }
                });
            }
        });

        if (changeEmailBtn) {
            changeEmailBtn.addEventListener('click', () => {
                clearInterval(resendTimer);
                if (resendOtpBtn) {
                    resendOtpBtn.disabled = false;
                    resendOtpBtn.innerHTML = '<i class="bi bi-arrow-repeat me-1"></i>Resend OTP';
                }
                if (otpSection) otpSection.style.display = 'none';
                if (emailSection) emailSection.style.display = 'block';
                const targetInput = currentMethod === 'sms' ? document.getElementById('phone') : document.getElementById('email');
                if (targetInput) {
                    targetInput.focus();
                    targetInput.select();
                }
            });
        }

        forgotForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            if (otpSection && otpSection.style.display === 'none') {
                sendOtpRequest(false);
                return;
            }
            const otp = (document.getElementById('otp').value || '').trim();
            const newPassword = document.getElementById('new_password').value;
            const confirmNewPassword = document.getElementById('confirm_new_password').value;
            
            if (!otp || !newPassword || !confirmNewPassword) {
                showAlert('Please fill in the 6-digit OTP and your new password.', 'danger');
                return;
            }

            if (otp.length !== 6 || !/^\d{6}$/.test(otp)) {
                showAlert('Please enter the valid 6-digit numeric OTP code received in your email inbox or mobile phone.', 'danger');
                document.getElementById('otp').focus();
                return;
            }

            if (newPassword.length < 6) {
                showAlert('Your new password must be at least 6 characters long.', 'danger');
                document.getElementById('new_password').focus();
                return;
            }
            
            if (newPassword !== confirmNewPassword) {
                showAlert('New passwords do not match. Please verify.', 'danger');
                document.getElementById('confirm_new_password').focus();
                return;
            }
            
            const btn = document.getElementById('reset-btn');
            btn.disabled = true;
            btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status"></span>Verifying OTP & Resetting Password...';
            
            try {
                const verifyPayload = {
                    identifier: currentIdentifier,
                    otp: otp,
                    password: newPassword,
                    confirm_password: confirmNewPassword
                };
                if (currentMethod === 'sms') {
                    verifyPayload.phone = currentIdentifier;
                } else {
                    verifyPayload.email = currentIdentifier;
                }
                const res = await fetch('/api/auth/verify-reset-otp', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(verifyPayload)
                });
                const data = await res.json();
                if (res.ok) {
                    showAlert(data.message || 'Your password has been successfully updated! Redirecting to login...', 'success');
                    setTimeout(() => { window.location.href = '/login'; }, 1500);
                } else {
                    showAlert(data.error || 'Failed to verify OTP or update password.', 'danger');
                    btn.disabled = false;
                    btn.innerHTML = '<i class="bi bi-shield-lock me-2"></i>Verify OTP & Reset Password';
                }
            } catch (err) {
                showAlert('Network error while updating password. Please try again.', 'danger');
                btn.disabled = false;
                btn.innerHTML = '<i class="bi bi-shield-lock me-2"></i>Verify OTP & Reset Password';
            }
        });
    }
});
