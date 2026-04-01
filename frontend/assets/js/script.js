// ========== THEME & UTILITIES ==========
function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme') || 'dark';
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
}

function updateThemeIcon(theme) {
    const icon = document.getElementById('theme-icon');
    if (icon) {
        icon.textContent = theme === 'dark' ? 'light_mode' : 'dark_mode';
    }
}

document.addEventListener('DOMContentLoaded', () => {
    const savedTheme = localStorage.getItem('theme') || 'dark';
    updateThemeIcon(savedTheme);
    
    // Animate stat counters
    document.querySelectorAll('.stat-card-value[data-count]').forEach(el => {
        animateCounter(el, parseInt(el.dataset.count) || 0);
    });
    
    // Add intersection observer for scroll animations
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in-up');
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1 });
    
    document.querySelectorAll('.observe-animate').forEach(el => observer.observe(el));
});

// ========== COUNTER ANIMATION ==========
function animateCounter(element, target) {
    let current = 0;
    const increment = Math.max(1, Math.floor(target / 30));
    const duration = 1000;
    const stepTime = duration / (target / increment);
    
    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            current = target;
            clearInterval(timer);
        }
        element.textContent = current;
    }, stepTime);
}

// ========== EXAMPLE & CLEAR ==========
function tryExample(inputId, exampleText) {
    const input = document.getElementById(inputId);
    if (!input) return;
    input.value = '';
    let i = 0;
    const interval = setInterval(() => {
        input.value += exampleText.charAt(i);
        i++;
        if (i >= exampleText.length) clearInterval(interval);
    }, 30);
}

function clearInputs(inputIds, resultIds) {
    inputIds.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.value = '';
    });
    resultIds.forEach(id => { hideResult(id); });
}

// ========== API HELPER ==========
async function apiCall(url, data) {
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        return await response.json();
    } catch (error) {
        return { error: 'حدث خطأ في الاتصال بالسيرفر' };
    }
}

function showResult(elementId, content, isError = false, isSuccess = false) {
    const box = document.getElementById(elementId);
    if (!box) return;
    box.classList.remove('error', 'success');
    if (isError) box.classList.add('error');
    if (isSuccess) box.classList.add('success');
    box.classList.add('show');
    box.style.animation = 'none';
    box.offsetHeight;
    box.style.animation = 'fadeInUp 0.4s ease';
}

function hideResult(elementId) {
    const box = document.getElementById(elementId);
    if (box) box.classList.remove('show');
}

function setLoading(btn, loading) {
    if (loading) {
        btn.dataset.originalText = btn.innerHTML;
        btn.innerHTML = '<span class="spinner"></span> جاري المعالجة...';
        btn.disabled = true;
        btn.style.opacity = '0.7';
    } else {
        btn.innerHTML = btn.dataset.originalText || btn.innerHTML;
        btn.disabled = false;
        btn.style.opacity = '1';
    }
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        const btn = event.target;
        const original = btn.textContent;
        btn.textContent = '✅ تم النسخ';
        btn.style.color = 'var(--accent-green)';
        setTimeout(() => {
            btn.textContent = original;
            btn.style.color = '';
        }, 1500);
    });
}

// ========== PASSWORD TOGGLE ==========
function togglePasswordVisibility(inputId, iconEl) {
    const input = document.getElementById(inputId);
    if (input.type === 'password') {
        input.type = 'text';
        iconEl.textContent = 'visibility_off';
    } else {
        input.type = 'password';
        iconEl.textContent = 'visibility';
    }
}

// ========== AUTH FORMS ==========
async function submitLogin(event) {
    event.preventDefault();
    const form = event.target;
    const btn = form.querySelector('button[type="submit"]');
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value;
    const remember = document.getElementById('remember')?.checked || false;
    
    if (!username || !password) {
        showAuthMessage('error', 'يرجى ملء جميع الحقول');
        return;
    }
    
    setLoading(btn, true);
    
    try {
        const response = await fetch('/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password, remember })
        });
        const data = await response.json();
        
        if (data.success) {
            showAuthMessage('success', 'تم تسجيل الدخول بنجاح! جاري التحويل...');
            setTimeout(() => window.location.href = data.redirect || '/dashboard', 800);
        } else {
            showAuthMessage('error', data.error || 'خطأ في تسجيل الدخول');
            setLoading(btn, false);
        }
    } catch (error) {
        // Fallback to form submit
        form.submit();
    }
}

async function submitRegister(event) {
    event.preventDefault();
    const form = event.target;
    const btn = form.querySelector('button[type="submit"]');
    const username = document.getElementById('username').value.trim();
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;
    const display_name = document.getElementById('display_name')?.value.trim() || username;
    
    if (!username || !email || !password) {
        showAuthMessage('error', 'يرجى ملء جميع الحقول المطلوبة');
        return;
    }
    
    setLoading(btn, true);
    
    try {
        const response = await fetch('/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, email, password, display_name })
        });
        const data = await response.json();
        
        if (data.success) {
            showAuthMessage('success', 'تم إنشاء الحساب بنجاح! جاري التحويل...');
            setTimeout(() => window.location.href = data.redirect || '/dashboard', 800);
        } else {
            showAuthMessage('error', data.error || 'خطأ في إنشاء الحساب');
            setLoading(btn, false);
        }
    } catch (error) {
        form.submit();
    }
}

function showAuthMessage(type, message) {
    const container = document.getElementById('auth-messages');
    if (!container) return;
    container.innerHTML = `<div class="${type}-msg"><span class="material-icons">${type === 'error' ? 'error_outline' : 'check_circle'}</span>${message}</div>`;
}

// ========== ENCRYPTION ==========
async function encryptText() {
    const text = document.getElementById('encrypt-input').value.trim();
    if (!text) {
        document.getElementById('result-value').textContent = 'يرجى إدخال النص أولاً';
        showResult('encrypt-result', '', true);
        return;
    }

    const btn = event.target;
    setLoading(btn, true);
    const data = await apiCall('/encrypt', { text });
    setLoading(btn, false);

    if (data.error) {
        document.getElementById('result-value').textContent = data.error;
        showResult('encrypt-result', '', true);
    } else {
        document.getElementById('result-value').textContent = data.result;
        document.getElementById('result-algo').textContent = data.algorithm;
        document.getElementById('result-keysize').textContent = data.key_size;
        document.getElementById('result-mode').textContent = data.mode;
        showResult('encrypt-result', '', false, true);
    }
}

async function decryptText() {
    const text = document.getElementById('encrypt-input').value.trim();
    if (!text) {
        document.getElementById('result-value').textContent = 'يرجى إدخال النص المشفر أولاً';
        showResult('encrypt-result', '', true);
        return;
    }

    const btn = event.target;
    setLoading(btn, true);
    const data = await apiCall('/decrypt', { text });
    setLoading(btn, false);

    if (data.error) {
        document.getElementById('result-value').textContent = data.error;
        showResult('encrypt-result', '', true);
    } else {
        document.getElementById('result-value').textContent = data.result;
        document.getElementById('result-algo').textContent = data.algorithm;
        document.getElementById('result-keysize').textContent = '-';
        document.getElementById('result-mode').textContent = '-';
        showResult('encrypt-result', '', false, true);
    }
}

// ========== HASH ==========
async function generateHash() {
    const text = document.getElementById('hash-input').value.trim();
    const algorithm = document.getElementById('hash-algo').value;

    if (!text) {
        document.getElementById('hash-result-value').textContent = 'يرجى إدخال النص أولاً';
        showResult('hash-result', '', true);
        return;
    }

    const btn = event.target;
    setLoading(btn, true);
    const data = await apiCall('/hash', { text, algorithm });
    setLoading(btn, false);

    if (data.error) {
        document.getElementById('hash-result-value').textContent = data.error;
        showResult('hash-result', '', true);
    } else {
        document.getElementById('hash-result-value').textContent = data.result;
        document.getElementById('hash-algo-name').textContent = data.algorithm;
        document.getElementById('hash-length').textContent = data.length + ' حرف';
        showResult('hash-result', '', false, true);
    }
}

// ========== DIGITAL SIGNATURE ==========
let currentSignature = '';
let currentMessage = '';

async function signMessage() {
    const message = document.getElementById('sign-input').value.trim();
    if (!message) {
        document.getElementById('sign-result-value').textContent = 'يرجى إدخال الرسالة أولاً';
        showResult('sign-result', '', true);
        return;
    }

    const btn = event.target;
    setLoading(btn, true);
    const data = await apiCall('/sign', { message });
    setLoading(btn, false);

    if (data.error) {
        document.getElementById('sign-result-value').textContent = data.error;
        showResult('sign-result', '', true);
    } else {
        currentSignature = data.signature;
        currentMessage = data.message;
        document.getElementById('sign-result-value').textContent = data.signature;
        document.getElementById('sign-algo-name').textContent = data.algorithm;
        document.getElementById('sign-keysize').textContent = data.key_size;
        showResult('sign-result', '', false, true);
        hideResult('verify-result');
    }
}

async function verifySignature() {
    const message = document.getElementById('sign-input').value.trim();

    if (!message || !currentSignature) {
        document.getElementById('verify-result-value').textContent = 'يرجى إنشاء توقيع أولاً ثم التحقق منه';
        showResult('verify-result', '', true);
        return;
    }

    const btn = event.target;
    setLoading(btn, true);
    const data = await apiCall('/verify', { message, signature: currentSignature });
    setLoading(btn, false);

    if (data.error) {
        document.getElementById('verify-result-value').textContent = data.error;
        showResult('verify-result', '', true);
    } else {
        document.getElementById('verify-result-value').textContent = data.message;
        if (data.valid) {
            showResult('verify-result', '', false, true);
        } else {
            showResult('verify-result', '', true);
        }
    }
}

// ========== BRUTE FORCE ==========
async function bruteForce() {
    const hash = document.getElementById('attack-input').value.trim();
    if (!hash) {
        document.getElementById('attack-result-value').textContent = 'يرجى إدخال الهاش أولاً';
        showResult('attack-result', '', true);
        return;
    }

    const btn = event.target;
    setLoading(btn, true);

    const progressFill = document.getElementById('progress-fill');
    if (progressFill) {
        progressFill.style.width = '0%';
        document.getElementById('progress-bar').style.display = 'block';
        let progress = 0;
        const interval = setInterval(() => {
            progress += Math.random() * 30;
            if (progress > 90) progress = 90;
            progressFill.style.width = progress + '%';
        }, 100);

        const data = await apiCall('/bruteforce', { hash });
        clearInterval(interval);
        progressFill.style.width = '100%';
        setTimeout(() => {
            document.getElementById('progress-bar').style.display = 'none';
        }, 500);
        setLoading(btn, false);

        if (data.error) {
            document.getElementById('attack-result-value').textContent = data.error;
            showResult('attack-result', '', true);
        } else {
            let resultText = data.message + '\n';
            resultText += 'عدد المحاولات: ' + data.attempts + '\n';
            resultText += 'الوقت المستغرق: ' + data.time;
            document.getElementById('attack-result-value').textContent = resultText;
            document.getElementById('attack-attempts').textContent = data.attempts;
            document.getElementById('attack-time').textContent = data.time;

            if (data.found) {
                showResult('attack-result', '', false, true);
            } else {
                showResult('attack-result', '', true);
            }
        }
    }
}

async function generateTestHash() {
    const word = document.getElementById('test-word').value.trim();
    if (!word) return;
    const data = await apiCall('/hash', { text: word, algorithm: 'md5' });
    if (data.result) {
        document.getElementById('attack-input').value = data.result;
    }
}
