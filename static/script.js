(() => {
    'use strict';

    // ===== PARTICLE SYSTEM =====
    function spawnParticles() {
        const container = document.getElementById('particles');
        if (!container) return;
        const count = 30;
        for (let i = 0; i < count; i++) {
            const p = document.createElement('div');
            p.className = 'particle';
            p.style.left = Math.random() * 100 + '%';
            p.style.animationDuration = (8 + Math.random() * 12) + 's';
            p.style.animationDelay = (Math.random() * 15) + 's';
            p.style.width = p.style.height = (2 + Math.random() * 3) + 'px';
            p.style.opacity = (0.15 + Math.random() * 0.35).toString();
            container.appendChild(p);
        }
    }

    // ===== DOM REFERENCES =====
    const tabBtns = document.querySelectorAll('.tab');
    const tabPanels = document.querySelectorAll('.tab-panel');
    const analyzeBtn = document.getElementById('analyze-btn');
    const errorBanner = document.getElementById('error-banner');
    const errorText = document.getElementById('error-text');
    const appLayout = document.getElementById('app-layout');
    const resultsPanel = document.getElementById('results-panel');

    // Inputs
    const codeInput = document.getElementById('code-input');
    const githubInput = document.getElementById('github-input');

    // File upload
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('file-input');
    const browseBtn = document.getElementById('browse-btn');
    const uploadFilename = document.getElementById('upload-filename');
    let uploadedFileContent = '';
    let uploadedFileName = '';

    // Score
    const scoreFill = document.getElementById('score-fill');
    const scoreNumber = document.getElementById('score-number');
    const scoreBadge = document.getElementById('score-badge');
    const scoreFilename = document.getElementById('score-filename');

    // Metrics
    const mTotalLines = document.getElementById('m-total-lines');
    const mCodeLines = document.getElementById('m-code-lines');
    const mCommentRatio = document.getElementById('m-comment-ratio');
    const mFunctions = document.getElementById('m-functions');
    const mClasses = document.getElementById('m-classes');

    // Issues & Charts
    const issuesList = document.getElementById('issues-list');
    const chartBar = document.getElementById('chart-bar');
    const chartHeatmap = document.getElementById('chart-heatmap');

    let currentTab = 'paste';

    // ===== TAB SWITCHING =====
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tab = btn.dataset.tab;
            if (tab === currentTab) return;

            tabBtns.forEach(b => b.classList.remove('active'));
            tabPanels.forEach(p => p.classList.remove('active'));

            btn.classList.add('active');
            document.getElementById(`panel-${tab}`).classList.add('active');
            currentTab = tab;
        });
    });

    // ===== FILE UPLOAD (drag & drop + browse) =====
    function handleFile(file) {
        if (!file) return;
        if (!file.name.toLowerCase().endsWith('.py')) {
            showError('Only .py files are supported.');
            return;
        }
        const reader = new FileReader();
        reader.onload = (e) => {
            uploadedFileContent = e.target.result;
            uploadedFileName = file.name;
            uploadFilename.textContent = `✓ ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
        };
        reader.onerror = () => showError('Failed to read file.');
        reader.readAsText(file);
    }

    dropzone.addEventListener('click', (e) => {
        if (e.target === browseBtn || e.target.closest('.browse-link')) return;
        fileInput.click();
    });
    browseBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        fileInput.click();
    });
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length) handleFile(fileInput.files[0]);
    });

    // Drag events
    ['dragenter', 'dragover'].forEach(evt => {
        dropzone.addEventListener(evt, (e) => {
            e.preventDefault();
            dropzone.classList.add('dragover');
        });
    });
    ['dragleave', 'drop'].forEach(evt => {
        dropzone.addEventListener(evt, (e) => {
            e.preventDefault();
            dropzone.classList.remove('dragover');
        });
    });
    dropzone.addEventListener('drop', (e) => {
        e.preventDefault();
        if (e.dataTransfer.files.length) handleFile(e.dataTransfer.files[0]);
    });

    // ===== HELPERS =====
    function setLoading(on) {
        analyzeBtn.classList.toggle('loading', on);
        analyzeBtn.disabled = on;
    }

    function showError(msg) {
        errorText.textContent = msg;
        errorBanner.classList.add('visible');
        setTimeout(() => errorBanner.classList.remove('visible'), 6000);
    }

    function hideError() {
        errorBanner.classList.remove('visible');
    }

    function getInput() {
        if (currentTab === 'paste') return codeInput.value;
        if (currentTab === 'upload') return uploadedFileContent;
        if (currentTab === 'github') return githubInput.value;
        return '';
    }

    // ===== ANIMATED COUNTER =====
    function animateCounter(el, target, duration = 800) {
        const start = parseInt(el.textContent) || 0;
        const diff = target - start;
        if (diff === 0) { el.textContent = target; return; }
        const startTime = performance.now();

        function step(now) {
            const elapsed = now - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
            el.textContent = Math.round(start + diff * eased);
            if (progress < 1) requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
    }

    // ===== RENDER RESULTS =====
    function renderResults(data) {
        // Show results panel
        resultsPanel.classList.add('visible');

        const summary = data.summary;

        // Score ring
        const score = summary.quality_score;
        const circumference = 2 * Math.PI * 52; // r=52
        const offset = circumference - (score / 100) * circumference;

        // Color based on score  
        let strokeColor, glowColor, badgeBg, badgeBorder;
        if (score >= 80) {
            strokeColor = '#22c55e';
            glowColor = 'rgba(34,197,94,0.5)';
            badgeBg = 'rgba(34,197,94,0.15)';
            badgeBorder = 'rgba(34,197,94,0.3)';
        } else if (score >= 50) {
            strokeColor = '#eab308';
            glowColor = 'rgba(234,179,8,0.5)';
            badgeBg = 'rgba(234,179,8,0.15)';
            badgeBorder = 'rgba(234,179,8,0.3)';
        } else {
            strokeColor = '#ef4444';
            glowColor = 'rgba(239,68,68,0.5)';
            badgeBg = 'rgba(239,68,68,0.15)';
            badgeBorder = 'rgba(239,68,68,0.3)';
        }

        scoreFill.style.stroke = strokeColor;
        scoreFill.style.filter = `drop-shadow(0 0 10px ${glowColor})`;

        // Animate the ring
        requestAnimationFrame(() => {
            scoreFill.style.strokeDashoffset = offset;
        });

        // Animate score number
        animateCounter(scoreNumber, score, 1200);

        // Badge
        scoreBadge.textContent = summary.quality_label;
        scoreBadge.style.background = badgeBg;
        scoreBadge.style.color = strokeColor;
        scoreBadge.style.borderColor = badgeBorder;

        // Filename
        scoreFilename.textContent = data.source_name || 'Analyzed';

        // Metrics
        animateCounter(mTotalLines, summary.total_lines);
        animateCounter(mCodeLines, summary.code_lines);
        mCommentRatio.textContent = summary.comment_ratio + '%';
        animateCounter(mFunctions, summary.functions_found);
        animateCounter(mClasses, summary.classes_found);

        // Issues
        issuesList.innerHTML = '';
        if (data.issues && data.issues.length > 0) {
            data.issues.forEach(issue => {
                const li = document.createElement('li');
                li.innerHTML = `<span class="issue-icon">⚠️</span><span>${escapeHtml(issue)}</span>`;
                issuesList.appendChild(li);
            });
        } else {
            const li = document.createElement('li');
            li.className = 'clean';
            li.innerHTML = `<span class="issue-icon">✅</span><span>No major issues detected — great job!</span>`;
            issuesList.appendChild(li);
        }

        // Charts
        const barWrap = chartBar.querySelector('.chart-img-wrap');
        const heatWrap = chartHeatmap.querySelector('.chart-img-wrap');
        barWrap.innerHTML = '';
        heatWrap.innerHTML = '';

        if (data.charts) {
            if (data.charts.complexity_bar) {
                const img = document.createElement('img');
                img.src = `data:image/png;base64,${data.charts.complexity_bar}`;
                img.alt = 'Cyclomatic Complexity Bar Chart';
                barWrap.appendChild(img);
                chartBar.style.display = 'block';
            } else {
                chartBar.style.display = 'none';
            }
            if (data.charts.metrics_heatmap) {
                const img = document.createElement('img');
                img.src = `data:image/png;base64,${data.charts.metrics_heatmap}`;
                img.alt = 'Metrics Heatmap';
                heatWrap.appendChild(img);
                chartHeatmap.style.display = 'block';
            } else {
                chartHeatmap.style.display = 'none';
            }
        }

        // Scroll to results on mobile
        if (window.innerWidth < 1000) {
            setTimeout(() => {
                resultsPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }, 300);
        }
    }

    function escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    // ===== ANALYZE =====
    analyzeBtn.addEventListener('click', async () => {
        hideError();
        const content = getInput();

        if (!content.trim()) {
            const msgs = {
                paste: 'Paste some Python code first.',
                upload: 'Upload a .py file first.',
                github: 'Enter a GitHub URL first.'
            };
            showError(msgs[currentTab] || 'Please provide some input.');
            return;
        }

        setLoading(true);

        try {
            // Upload tab reads file client-side, so send as paste with filename
            const sendType = currentTab === 'upload' ? 'paste' : currentTab;
            const sendName = currentTab === 'upload' ? uploadedFileName : '';

            const res = await fetch('/api/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ type: sendType, content, filename: sendName })
            });

            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.error || 'Analysis failed');
            }

            renderResults(data);
        } catch (err) {
            showError(err.message);
        } finally {
            setLoading(false);
        }
    });

    // Keyboard shortcut: Ctrl/Cmd + Enter
    document.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            e.preventDefault();
            analyzeBtn.click();
        }
    });

    // ===== INIT =====
    spawnParticles();
})();
