// Frontend Interactive Controller for Smart Lexical Analyzer

document.addEventListener("DOMContentLoaded", () => {
    const sourceInput = document.getElementById("sourceCodeInput");
    const lineNumbers = document.getElementById("lineNumbers");
    const editorCursorInfo = document.getElementById("editorCursorInfo");
    const analyzeBtn = document.getElementById("analyzeCodeBtn");
    const clearBtn = document.getElementById("clearCodeBtn");
    const tokenFilterInput = document.getElementById("tokenFilterInput");
    const alertContainer = document.getElementById("alertContainer");

    let currentTokens = [];

    function updateLineNumbers() {
        if (!sourceInput || !lineNumbers) return;
        const text = sourceInput.value;
        const lines = text.split("\n").length;
        let nums = "";
        for (let i = 1; i <= lines; i++) {
            nums += i + "<br>";
        }
        lineNumbers.innerHTML = nums;
        if (editorCursorInfo) {
            editorCursorInfo.textContent = `Lines: ${lines} | Characters: ${text.length}`;
        }
    }

    if (sourceInput) {
        updateLineNumbers();
        sourceInput.addEventListener("input", updateLineNumbers);
        sourceInput.addEventListener("scroll", () => {
            if (lineNumbers) lineNumbers.scrollTop = sourceInput.scrollTop;
        });
    }

    function showAlert(message, type = "success") {
        if (!alertContainer) return;
        alertContainer.innerHTML = `
            <div class="alert alert-${type} alert-dismissible fade show shadow-sm" role="alert">
                <i class="bi ${type === "success" ? "bi-check-circle-fill" : "bi-exclamation-triangle-fill"} me-2"></i>
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
    }

    function escapeHtml(str) {
        return String(str)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;");
    }

    function getBadgeStyle(tokenType) {
        if (tokenType === "Keyword") return "bg-primary-subtle text-primary border border-primary-subtle";
        if (tokenType === "Identifier") return "bg-info-subtle text-dark border border-info-subtle";
        if (tokenType.includes("Constant") || tokenType.includes("Literal")) return "bg-success-subtle text-success border border-success-subtle";
        if (tokenType.includes("Operator")) return "bg-warning-subtle text-dark border border-warning-subtle";
        if (tokenType.includes("Comment")) return "bg-secondary-subtle text-secondary border border-secondary-subtle";
        return "bg-light text-dark border";
    }

    function renderTokens(tokens) {
        const tbody = document.getElementById("tokenTableBody");
        const badge = document.getElementById("tokenCountBadge");
        if (!tbody) return;
        badge.textContent = `${tokens.length} Tokens`;

        if (tokens.length === 0) {
            tbody.innerHTML = `<tr><td colspan="5" class="text-center text-muted py-4">No matching tokens found.</td></tr>`;
            return;
        }

        tbody.innerHTML = tokens.map(t => `
            <tr>
                <td class="text-muted fw-semibold">${t.token_number}</td>
                <td><code class="text-dark fw-semibold">${escapeHtml(t.lexeme)}</code></td>
                <td><span class="badge token-badge ${getBadgeStyle(t.token_type)}">${escapeHtml(t.token_type)}</span></td>
                <td>${t.line_number}</td>
                <td>${t.column_number}</td>
            </tr>
        `).join("");
    }

    function renderSymbolTable(symbols) {
        const tbody = document.getElementById("symbolTableBody");
        const badge = document.getElementById("symbolCountBadge");
        if (!tbody) return;
        badge.textContent = `${symbols.length} Symbols`;

        if (symbols.length === 0) {
            tbody.innerHTML = `<tr><td colspan="6" class="text-center text-muted py-4">No identifiers recorded in symbol table.</td></tr>`;
            return;
        }

        tbody.innerHTML = symbols.map(s => `
            <tr>
                <td class="fw-bold">${s.symbol_number}</td>
                <td><code class="text-primary fw-bold">${escapeHtml(s.identifier_name)}</code></td>
                <td><span class="badge bg-light text-dark border">${escapeHtml(s.data_type)}</span></td>
                <td>${s.first_occurrence}</td>
                <td><span class="badge bg-info-subtle text-dark">${s.occurrence_count}</span></td>
                <td><small class="text-muted">${escapeHtml(s.scope)}</small></td>
            </tr>
        `).join("");
    }

    function renderErrors(errors) {
        const tbody = document.getElementById("lexicalErrorsBody");
        const badge = document.getElementById("errorCountBadge");
        if (!tbody) return;

        if (errors.length === 0) {
            badge.className = "badge bg-success";
            badge.textContent = "0 Errors (Clean)";
            tbody.innerHTML = `
                <tr class="table-success">
                    <td colspan="4" class="text-center text-success fw-medium py-3">
                        <i class="bi bi-check-circle-fill me-1"></i> Zero lexical errors detected. Source code is lexically valid.
                    </td>
                </tr>
            `;
            return;
        }

        badge.className = "badge bg-danger";
        badge.textContent = `${errors.length} Error(s)`;
        tbody.innerHTML = errors.map(err => `
            <tr class="table-danger">
                <td class="fw-bold text-danger">#${err.error_number}</td>
                <td class="fw-medium">${escapeHtml(err.error_description)}</td>
                <td>Line ${err.line_number}</td>
                <td>Col ${err.column_number}</td>
            </tr>
        `).join("");
    }

    function updateStatistics(stats) {
        document.getElementById("statTotalTokens").textContent = stats.total_tokens;
        document.getElementById("statKeywords").textContent = stats.total_keywords;
        document.getElementById("statIdentifiers").textContent = stats.total_identifiers;
        document.getElementById("statConstants").textContent = stats.total_constants;
        document.getElementById("statOperators").textContent = stats.total_operators;
        document.getElementById("statSpecialSymbols").textContent = stats.total_special_symbols;
        document.getElementById("statComments").textContent = stats.total_comments;
        document.getElementById("statErrors").textContent = stats.total_lexical_errors;
    }

    if (analyzeBtn) {
        analyzeBtn.addEventListener("click", async () => {
            const code = sourceInput.value;
            if (!code.trim()) {
                showAlert("Please enter C-like source code before clicking Analyze Code.", "warning");
                return;
            }

            analyzeBtn.disabled = true;
            analyzeBtn.innerHTML = `<span class="spinner-border spinner-border-sm me-1"></span> Analyzing...`;

            try {
                const resp = await fetch("/api/analyze", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ source_code: code })
                });
                const result = await resp.json();

                if (!resp.ok || !result.success) {
                    showAlert(result.error || "Analysis failed.", "danger");
                    return;
                }

                currentTokens = result.data.tokens;
                updateStatistics(result.data.statistics);
                renderTokens(currentTokens);
                renderSymbolTable(result.data.symbol_table);
                renderErrors(result.data.lexical_errors);

                if (result.db_saved) {
                    showAlert(result.message, "success");
                    const savedBadge = document.getElementById("lastSavedBadge");
                    if (savedBadge) {
                        savedBadge.innerHTML = `<i class="bi bi-check2-all"></i> Saved as Analysis #${result.analysis_id}`;
                    }
                } else {
                    showAlert(result.warning, "warning");
                }
            } catch (err) {
                showAlert("Network or server error while analyzing source code: " + err.message, "danger");
            } finally {
                analyzeBtn.disabled = false;
                analyzeBtn.innerHTML = `<i class="bi bi-play-fill me-1"></i> Analyze Code`;
            }
        });
    }

    if (clearBtn) {
        clearBtn.addEventListener("click", () => {
            sourceInput.value = "";
            updateLineNumbers();
            currentTokens = [];
            renderTokens([]);
            renderSymbolTable([]);
            document.getElementById("lexicalErrorsBody").innerHTML =
                `<tr><td colspan="4" class="text-center text-muted py-3">Editor cleared. Enter code and click Analyze Code.</td></tr>`;
            document.getElementById("errorCountBadge").className = "badge bg-secondary";
            document.getElementById("errorCountBadge").textContent = "0 Errors";
            updateStatistics({
                total_tokens: 0, total_keywords: 0, total_identifiers: 0,
                total_constants: 0, total_operators: 0, total_special_symbols: 0,
                total_comments: 0, total_lexical_errors: 0
            });
            alertContainer.innerHTML = "";
        });
    }

    if (tokenFilterInput) {
        tokenFilterInput.addEventListener("input", () => {
            const q = tokenFilterInput.value.toLowerCase();
            const filtered = currentTokens.filter(
                t => t.lexeme.toLowerCase().includes(q) || t.token_type.toLowerCase().includes(q)
            );
            renderTokens(filtered);
        });
    }

    document.querySelectorAll(".sample-select").forEach(item => {
        item.addEventListener("click", async (e) => {
            e.preventDefault();
            const fname = item.getAttribute("data-sample");
            try {
                const resp = await fetch(`/api/samples/${fname}`);
                const data = await resp.json();
                if (data.success) {
                    sourceInput.value = data.source_code;
                    updateLineNumbers();
                    showAlert(`Loaded <strong>${fname}</strong> into editor. Click <strong>Analyze Code</strong> to run.`, "info");
                }
            } catch (err) {
                showAlert("Could not load sample file: " + err.message, "danger");
            }
        });
    });
});
