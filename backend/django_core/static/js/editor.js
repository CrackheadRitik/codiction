/**
 * Codiction — Monaco Editor + Submit Handler
 * FIXED: Monaco is completely decoupled from Alpine.js to prevent CPU freezing.
 */

let monacoEditorInstance = null; // Global reference outside Alpine

const CODE_TEMPLATES = {
    python: `# Write your solution here\ndef solve():\n    pass\n\nif __name__ == "__main__":\n    solve()\n`,
    java: `import java.util.*;\npublic class Main {\n    public static void main(String[] args) {\n        // Write your code\n    }\n}\n`,
    cpp: `#include <bits/stdc++.h>\nusing namespace std;\nint main() {\n    // Write your code\n    return 0;\n}\n`,
    javascript: `// Write your code\nconst readline = require('readline');\nconst rl = readline.createInterface({input: process.stdin});\n`,
    go: `package main\nimport "fmt"\nfunc main() {\n    fmt.Println()\n}\n`,
};

// Initialize Monaco OUTSIDE of Alpine.js
require.config({ paths: { 'vs': 'https://cdn.jsdelivr.net/npm/monaco-editor@0.45.0/min/vs' }});
require(['vs/editor/editor.main'], function() {
    const container = document.getElementById('editor');
    if (container) {
        monacoEditorInstance = monaco.editor.create(container, {
            value: CODE_TEMPLATES['python'],
            language: 'python',
            theme: 'vs-dark',
            automaticLayout: false, // ABSOLUTELY CRITICAL
            minimap: { enabled: false },
            fontSize: 14,
            fontFamily: 'JetBrains Mono, monospace',
            scrollBeyondLastLine: false,
            padding: { top: 16, bottom: 16 },
        });
        console.log('✅ Monaco Editor Created Globally');
    }
});

function problemDetail() {
    return {
        language: 'python',
        running: false,
        submitting: false,
        verdict: null,
        verdictDisplay: '',
        runtime: null,
        memory: null,
        errorMessage: null,
        submissions: [],
        
        init() {
            this.loadSubmissions();
        },
        
        onLanguageChange() {
            // Safely update the global Monaco instance
            if (monacoEditorInstance) {
                const model = monacoEditorInstance.getModel();
                monaco.editor.setModelLanguage(model, this.language);
                monacoEditorInstance.setValue(CODE_TEMPLATES[this.language] || '');
            }
        },
        
        resetCode() {
            if (monacoEditorInstance) {
                monacoEditorInstance.setValue(CODE_TEMPLATES[this.language] || '');
            }
        },
        
        runCode() { this.submit(true); },
        submitCode() { this.submit(false); },
        
        async submit(isSampleRun) {
            if (this.submitting || this.running) return;

            this.verdict = null;
            this.errorMessage = null;
            
            if (isSampleRun) this.running = true;
            else this.submitting = true;
            
            // Delay allows Alpine to update the button text smoothly before JS blocks
            setTimeout(async () => {
                try {
                    const token = localStorage.getItem('access_token');
                    const code = monacoEditorInstance ? monacoEditorInstance.getValue() : '';
                    
                    if (!token) { window.location.href = '/login/'; return; }
                    if (!code || code.trim().length < 10) {
                        alert('Code is too short.');
                        this.running = false;
                        this.submitting = false;
                        return;
                    }
                    
                    const response = await apiFetch('/api/submissions/submit/', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({
                            problem: window.PROBLEM_DATA.id,
                            code: code,
                            language: this.language,
                            is_sample_run: isSampleRun,
                        }),
                    });
                    
                    const data = await response.json();
                    if (!response.ok) throw new Error("Submission failed");
                    
                    this.verdict = 'PENDING';
                    this.verdictDisplay = '⏳ Judging...';
                    
                    // Wait exactly 3 seconds, then check ONCE (No loops!)
                    setTimeout(async () => {
                        try {
                            const res = await apiFetch(`/api/submissions/${data.id}/status/`);
                            const status = await res.json();
                            
                            this.verdict = status.verdict || 'SE';
                            this.verdictDisplay = status.verdict === 'AC' ? '✅ Accepted' : '❌ ' + status.verdict;
                            this.runtime = status.runtime_ms;
                            this.errorMessage = status.error_message;
                            this.submitting = false;
                            this.running = false;
                            this.loadSubmissions();
                        } catch (e) {
                            this.verdictDisplay = '⚠️ Check History';
                            this.submitting = false;
                            this.running = false;
                        }
                    }, 3000); 

                } catch (err) {
                    alert("Error: " + err.message);
                    this.running = false;
                    this.submitting = false;
                }
            }, 100);
        },
        
        async loadSubmissions() {
            try {
                const token = localStorage.getItem('access_token');
                if (!token) return;
                const response = await apiFetch(`/api/submissions/?problem=${window.PROBLEM_DATA.slug}&page_size=5`);
                if (response.ok) {
                    const data = await response.json();
                    this.submissions = (data.results || data).slice(0, 5);
                }
            } catch (err) {}
        },
    };
}