// Farm-Themed Main Menu JavaScript
class FarmMenuManager {
    constructor() {
        this.currentView = 'main-menu';
        this.currentStep = 1;
        this.settings = {};
        this.authUserId = null;
        this.init();
    }

    async restoreSession() {
        // Try backend-persisted session first
        for (let attempt = 0; attempt < 10; attempt++) {
            try {
                const res = await eel.py_session_get()();
                if (res && res.ok) {
                    this.authUserId = res.user_id;
                    this.showPostAuthMenu();
                    return;
                }
                break; // no valid session stored
            } catch (e) {
                await this.sleep(250);
            }
        }
        // Fallback to localStorage (legacy)
        let stored = null;
        try { stored = localStorage.getItem('fls_user_id'); } catch (_) {}
        const userId = stored ? parseInt(stored, 10) : null;
        if (!userId || Number.isNaN(userId)) return;
        try {
            const res = await eel.py_session_check(userId)();
            if (res && res.ok) {
                this.authUserId = res.user_id;
                this.showPostAuthMenu();
            } else {
                try { localStorage.removeItem('fls_user_id'); } catch (_) {}
            }
        } catch (e) {}
    }

    sleep(ms) { return new Promise(resolve => setTimeout(resolve, ms)); }

    async waitForEel(timeoutMs = 3000) {
        const start = Date.now();
        while (typeof window.eel === 'undefined') {
            if (Date.now() - start > timeoutMs) break;
            await this.sleep(100);
        }
    }

    async init() {
        this.bindEvents();
        this.loadSettings();
        this.initParallax();
        await this.waitForEel();
        this.restoreSession();
    }

    bindEvents() {
        // Main menu buttons
        document.getElementById('login-btn').addEventListener('click', () => this.showLogin());
        document.getElementById('register-btn').addEventListener('click', () => this.showRegister());
        document.getElementById('settings-btn').addEventListener('click', () => this.showSettings());

        // Back buttons
        document.getElementById('back-to-menu').addEventListener('click', () => this.showMainMenu());
        document.getElementById('back-to-menu-register').addEventListener('click', () => this.showMainMenu());

        // Form submissions
        document.getElementById('login-form-element').addEventListener('submit', (e) => this.handleLogin(e));
        document.getElementById('register-form-element').addEventListener('submit', (e) => this.handleRegister(e));

        // Multi-step form navigation
        document.getElementById('next-step').addEventListener('click', () => this.nextStep());
        document.getElementById('prev-step').addEventListener('click', () => this.prevStep());
        document.getElementById('submit-register').addEventListener('click', (e) => this.handleRegister(e));

        // Password strength checker
        document.getElementById('register-password').addEventListener('input', (e) => this.checkPasswordStrength(e.target.value));

        // Keep input icons centered relative to their inputs
        window.addEventListener('resize', () => this.updateInputIconPositions());
        // Re-center on focus/blur in case styles affect metrics
        document.querySelectorAll('.input-group input').forEach(inp => {
            inp.addEventListener('focus', () => this.updateInputIconPositions());
            inp.addEventListener('blur', () => this.updateInputIconPositions());
        });

        // Settings modal
        document.getElementById('close-settings').addEventListener('click', () => this.hideSettings());
        document.getElementById('cancel-settings').addEventListener('click', () => this.hideSettings());
        document.getElementById('save-settings').addEventListener('click', () => this.saveSettings());

        // Settings controls
        this.bindSettingsControls();

        // Close modal on overlay click
        document.getElementById('settings-modal').addEventListener('click', (e) => {
            if (e.target.id === 'settings-modal') this.hideSettings();
        });

        // Settings tabs
        ['display','audio','interface'].forEach(key => {
            const btn = document.getElementById(`tab-${key}`);
            if (btn) btn.addEventListener('click', () => this.selectSettingsTab(key));
        });

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => this.handleKeyboard(e));

        // Post-auth menu buttons
        const newGameBtn = document.getElementById('new-game-btn');
        const loadGameBtn = document.getElementById('load-game-btn');
        const postSettingsBtn = document.getElementById('post-settings-btn');
        const logoutBtn = document.getElementById('logout-btn');
        const closeSlotsBtn = document.getElementById('close-slots');

        if (newGameBtn) newGameBtn.addEventListener('click', () => this.openSlots('new'));
        if (loadGameBtn) loadGameBtn.addEventListener('click', () => this.openSlots('load'));
        if (postSettingsBtn) postSettingsBtn.addEventListener('click', () => this.showSettings());
        if (logoutBtn) logoutBtn.addEventListener('click', () => this.handleLogout());
        if (closeSlotsBtn) closeSlotsBtn.addEventListener('click', () => this.closeSlots());
    }

    bindSettingsControls() {
        // Volume sliders
        ['master-volume', 'music-volume', 'sfx-volume'].forEach(id => {
            const slider = document.getElementById(id);
            const valueSpan = slider.nextElementSibling;
            
            slider.addEventListener('input', (e) => {
                valueSpan.textContent = e.target.value + '%';
                this.updateVolume(id.replace('-volume', ''), parseInt(e.target.value));
            });
        });

        // Display mode change
        document.getElementById('display-mode').addEventListener('change', (e) => {
            this.updateDisplayMode(e.target.value);
        });

        // Screen size change
        document.getElementById('screen-size').addEventListener('change', (e) => {
            this.updateScreenSize(e.target.value);
        });

        // Font scale change
        document.getElementById('font-scale').addEventListener('change', (e) => {
            this.updateFontScale(e.target.value);
        });

        // High contrast toggle
        document.getElementById('high-contrast').addEventListener('change', (e) => {
            this.updateHighContrast(e.target.checked);
        });
    }

    showMainMenu() {
        this.hideAllViews();
        document.getElementById('main-menu').classList.remove('hidden');
        // Show game title on main menu
        const header = document.querySelector('.game-header');
        if (header) header.classList.remove('hidden');
        this.updateInputIconPositions();
        this.currentView = 'main-menu';
    }

    showLogin() {
        this.hideAllViews();
        document.getElementById('login-form').classList.remove('hidden');
        document.getElementById('login-username').focus();
        // Hide game title on forms
        const header = document.querySelector('.game-header');
        if (header) header.classList.add('hidden');
        this.updateInputIconPositions();
        this.currentView = 'login';
    }

    showPostAuthMenu() {
        this.hideAllViews();
        const menu = document.getElementById('post-auth-menu');
        if (menu) menu.classList.remove('hidden');
        const header = document.querySelector('.game-header');
        if (header) header.classList.add('hidden');
        this.currentView = 'post-auth';
    }

    showRegister() {
        this.hideAllViews();
        document.getElementById('register-form').classList.remove('hidden');
        this.currentStep = 1;
        this.showStep(1);
        document.getElementById('register-username').focus();
        // Hide game title on forms
        const header = document.querySelector('.game-header');
        if (header) header.classList.add('hidden');
        this.updateInputIconPositions();
        this.currentView = 'register';
    }

    // --- Registration multi-step helpers ---
    showStep(step) {
        this.currentStep = step;
        // Toggle form steps
        document.querySelectorAll('#register-form .form-step').forEach((el) => {
            el.classList.toggle('active', el.id === `step-${step}`);
        });
        // Update progress UI
        document.querySelectorAll('#register-form .progress-step').forEach((el) => {
            const s = parseInt(el.getAttribute('data-step'));
            el.classList.toggle('active', s === step);
            el.classList.toggle('completed', s < step);
        });
        // Nav buttons
        const prevBtn = document.getElementById('prev-step');
        const nextBtn = document.getElementById('next-step');
        const submitBtn = document.getElementById('submit-register');
        if (prevBtn && nextBtn && submitBtn) {
            prevBtn.style.display = step > 1 ? '' : 'none';
            nextBtn.style.display = step < 3 ? '' : 'none';
            submitBtn.style.display = step === 3 ? '' : 'none';
        }
        if (step === 3) this.updateRegisterSummary();
    }

    nextStep() {
        if (!this.validateCurrentStep()) return;
        const next = Math.min(3, this.currentStep + 1);
        this.showStep(next);
    }

    prevStep() {
        const prev = Math.max(1, this.currentStep - 1);
        this.showStep(prev);
    }

    validateCurrentStep() {
        this.hideError('register-error');
        if (this.currentStep === 1) {
            const username = document.getElementById('register-username').value.trim();
            const email = document.getElementById('register-email').value.trim();
            const emailOk = /.+@.+\..+/.test(email);
            if (!username) { this.showError('register-error', 'Ingresa un nombre de usuario.'); return false; }
            if (!emailOk) { this.showError('register-error', 'Ingresa un email válido.'); return false; }
            return true;
        }
        if (this.currentStep === 2) {
            const pw = document.getElementById('register-password').value;
            const pw2 = document.getElementById('register-confirm-password').value;
            if (pw.length < 6) { this.showError('register-error', 'La contraseña debe tener al menos 6 caracteres.'); return false; }
            if (pw !== pw2) { this.showError('register-error', 'Las contraseñas no coinciden.'); return false; }
            return true;
        }
        return true;
    }

    checkPasswordStrength(pw) {
        const bar = document.querySelector('#step-2 .password-strength .strength-bar');
        const text = document.querySelector('#step-2 .password-strength .strength-text');
        if (!bar || !text) return;
        let score = 0;
        if (pw.length >= 6) score++;
        if (/[A-Z]/.test(pw)) score++;
        if (/[0-9]/.test(pw)) score++;
        if (/[^A-Za-z0-9]/.test(pw)) score++;
        const pct = [0, 25, 50, 75, 100][score];
        bar.style.width = pct + '%';
        let label = 'Muy débil';
        let color = '#b22222';
        if (score === 2) { label = 'Débil'; color = '#cc7a00'; }
        if (score === 3) { label = 'Media'; color = '#c9a227'; }
        if (score >= 4) { label = 'Fuerte'; color = '#228B22'; }
        bar.style.background = color;
        text.textContent = pw ? `Fortaleza: ${label}` : 'Ingresa una contraseña';
    }

    updateRegisterSummary() {
        const user = document.getElementById('register-username').value.trim() || '-';
        const email = document.getElementById('register-email').value.trim() || '-';
        const su = document.getElementById('summary-username');
        const se = document.getElementById('summary-email');
        if (su) su.textContent = user;
        if (se) se.textContent = email;
    }

    showSettings() {
        document.getElementById('settings-modal').classList.remove('hidden');
        // Prevent background scroll when modal is open
        document.body.classList.add('no-scroll');
        this.populateSettings();
        // Default to display tab
        this.selectSettingsTab('display');
    }

    hideSettings() {
        document.getElementById('settings-modal').classList.add('hidden');
        document.body.classList.remove('no-scroll');
    }

    selectSettingsTab(key) {
        // Toggle active state on buttons
        document.querySelectorAll('.settings-tabs .tab-btn').forEach(b => b.classList.remove('active'));
        const activeBtn = document.getElementById(`tab-${key}`);
        if (activeBtn) activeBtn.classList.add('active');

        // Show one section, hide the others
        document.querySelectorAll('.settings-section').forEach(sec => {
            if (sec.dataset.section === key) sec.classList.remove('hidden');
            else sec.classList.add('hidden');
        });
    }

    hideAllViews() {
        document.getElementById('main-menu').classList.add('hidden');
        document.getElementById('login-form').classList.add('hidden');
        document.getElementById('register-form').classList.add('hidden');
        const postAuth = document.getElementById('post-auth-menu');
        if (postAuth) postAuth.classList.add('hidden');
        const slotsArea = document.getElementById('slots-area');
        if (slotsArea) slotsArea.classList.add('hidden');
        this.hideError('login-error');
        this.hideError('register-error');
    }

    // Center input icons relative to their input elements
    updateInputIconPositions() {
        document.querySelectorAll('.input-group').forEach(group => {
            const input = group.querySelector('input');
            const deco = group.querySelector('.input-decoration');
            if (!input || !deco) return;
            const top = input.offsetTop + (input.clientHeight / 2);
            deco.style.top = `${top}px`;
            deco.style.transform = 'translateY(-50%)';
        });
    }

    async handleLogin(e) {
        e.preventDefault();
        
        const username = document.getElementById('login-username').value.trim();
        const password = document.getElementById('login-password').value;

        if (!username || !password) {
            this.showError('login-error', 'Por favor, completa todos los campos.');
            return;
        }

        this.showLoading();

        try {
            const result = await eel.py_login(username, password)();
            
            if (result.ok) {
                this.authUserId = result.user_id;
                try { localStorage.setItem('fls_user_id', String(result.user_id)); } catch (_) {}
                try { await eel.py_session_set(this.authUserId)(); } catch (_) {}
                this.hideLoading();
                this.showPostAuthMenu();
            } else {
                this.hideLoading();
                this.showError('login-error', result.msg || 'Error al iniciar sesión.');
            }
        } catch (error) {
            this.hideLoading();
            this.showError('login-error', 'Error de conexión. Inténtalo de nuevo.');
            console.error('Login error:', error);
        }
    }

    async handleRegister(e) {
        e.preventDefault();
        
        if (!this.validateCurrentStep()) {
            return;
        }
        
        const username = document.getElementById('register-username').value.trim();
        const email = document.getElementById('register-email').value.trim();
        const password = document.getElementById('register-password').value;

        this.showLoading();

        try {
            const result = await eel.py_register(username, email, password)();
            
            if (result.ok) {
                this.authUserId = result.user_id;
                try { localStorage.setItem('fls_user_id', String(result.user_id)); } catch (_) {}
                try { await eel.py_session_set(this.authUserId)(); } catch (_) {}
                this.hideLoading();
                this.showPostAuthMenu();
            } else {
                this.hideLoading();
                this.showError('register-error', result.msg || 'Error al crear la cuenta.');
            }
        } catch (error) {
            this.hideLoading();
            this.showError('register-error', 'Error de conexión. Inténtalo de nuevo.');
            console.error('Register error:', error);
        }
    }

    async openSlots(mode) {
        if (!this.authUserId) {
            this.showError('login-error', 'No hay usuario autenticado.');
            return;
        }
        try {
            // Hide post-auth action buttons while choosing a slot
            const actions = document.getElementById('post-auth-actions');
            if (actions) actions.classList.add('hidden');

            const res = await eel.py_list_slots(this.authUserId)();
            if (!res.ok) {
                this.showNotification(res.msg || 'No se pudieron cargar los slots', 'error');
                if (actions) actions.classList.remove('hidden');
                return;
            }
            // Set header by mode
            const title = document.querySelector('#slots-area h2');
            if (title) title.textContent = mode === 'new' ? 'Elige un slot para crear partida' : 'Elige un slot para cargar partida';

            this.currentSlotsMode = mode;
            this.renderSlots(res.slots, mode);
            const area = document.getElementById('slots-area');
            if (area) area.classList.remove('hidden');
        } catch (err) {
            console.error('List slots error', err);
            this.showNotification('Error al listar partidas', 'error');
            const actions = document.getElementById('post-auth-actions');
            if (actions) actions.classList.remove('hidden');
        }
    }

    closeSlots() {
        const area = document.getElementById('slots-area');
        if (area) area.classList.add('hidden');
        const grid = document.getElementById('slots-grid');
        if (grid) grid.innerHTML = '';
        const actions = document.getElementById('post-auth-actions');
        if (actions) actions.classList.remove('hidden');
        this.currentSlotsMode = null;
    }

    renderSlots(slots, mode) {
        const grid = document.getElementById('slots-grid');
        if (!grid) return;
        grid.innerHTML = '';
        slots.forEach((s) => {
            const card = document.createElement('button');
            card.className = `slot-card ${s.has_save ? 'has-save' : 'empty'}`;

            const icon = `<i class="fas ${s.has_save ? 'fa-tractor' : 'fa-seedling'}"></i>`;
            const title = `<div class="slot-title">${icon} Slot ${s.slot_index}</div>`;
            const meta = `<div class="slot-meta">${s.has_save ? (s.updated_at || 'Guardado') : 'Vacío'}</div>`;
            const ctaLabel = mode === 'new' ? (s.has_save ? 'Sobrescribir' : 'Crear') : 'Cargar';
            const cta = `<div class="slot-cta">${ctaLabel}</div>`;
            card.innerHTML = `${title}${meta}${cta}`;

            if (mode === 'new') {
                card.addEventListener('click', async () => {
                    try {
                        this.showLoading();
                        const r = await eel.py_new_game(this.authUserId, s.slot_index)();
                        this.hideLoading();
                        if (r.ok) {
                            await eel.py_mark_authenticated(this.authUserId)();
                        } else {
                            this.showNotification(r.msg || 'No se pudo crear la partida', 'error');
                        }
                    } catch (e) {
                        this.hideLoading();
                        this.showNotification('Error al crear la partida', 'error');
                    }
                });
            } else {
                if (s.has_save) {
                    card.addEventListener('click', async () => {
                        try {
                            this.showLoading();
                            const r = await eel.py_load_game(this.authUserId, s.slot_index)();
                            this.hideLoading();
                            if (r.ok) {
                                await eel.py_mark_authenticated(this.authUserId)();
                            } else {
                                this.showNotification(r.msg || 'No se pudo cargar la partida', 'error');
                            }
                        } catch (e) {
                            this.hideLoading();
                            this.showNotification('Error al cargar la partida', 'error');
                        }
                    });
                } else {
                    card.disabled = true;
                    card.classList.add('disabled');
                }
            }

            grid.appendChild(card);
        });
    }

    async handleLogout() {
        try {
            await eel.py_logout()();
            await eel.py_session_clear()();
        } catch (_) {
            // ignore
        }
        this.authUserId = null;
        try { localStorage.removeItem('fls_user_id'); } catch (_) {}
        this.closeSlots();
        this.showMainMenu();
    }

    showError(elementId, message) {
        const errorElement = document.getElementById(elementId);
        errorElement.textContent = message;
        errorElement.classList.remove('hidden');
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            this.hideError(elementId);
        }, 5000);
    }

    hideError(elementId) {
        document.getElementById(elementId).classList.add('hidden');
    }

    showLoading() {
        document.getElementById('loading').classList.remove('hidden');
    }

    hideLoading() {
        document.getElementById('loading').classList.add('hidden');
    }

    async loadSettings() {
        try {
            this.settings = await eel.py_load_settings()();
            console.log('Settings loaded:', this.settings);
        } catch (error) {
            console.error('Error loading settings:', error);
            // Use default settings
            this.settings = {
                displayMode: 'windowed',
                volume: { master: 80, music: 60, sfx: 70 },
                ui: { fontScale: 'normal', highContrast: false }
            };
        }
    }

    populateSettings() {
        // Display mode
        document.getElementById('display-mode').value = this.settings.displayMode || 'windowed';
        
        // Volume settings
        const volumes = this.settings.volume || {};
        this.setVolumeSlider('master-volume', volumes.master || 80);
        this.setVolumeSlider('music-volume', volumes.music || 60);
        this.setVolumeSlider('sfx-volume', volumes.sfx || 70);
        
        // UI settings
        const ui = this.settings.ui || {};
        document.getElementById('font-scale').value = ui.fontScale || 'normal';
        document.getElementById('high-contrast').checked = ui.highContrast || false;
    }

    setVolumeSlider(sliderId, value) {
        const slider = document.getElementById(sliderId);
        const valueSpan = slider.nextElementSibling;
        slider.value = value;
        valueSpan.textContent = value + '%';
    }

    async saveSettings() {
        const newSettings = {
            displayMode: document.getElementById('display-mode').value,
            volume: {
                master: parseInt(document.getElementById('master-volume').value),
                music: parseInt(document.getElementById('music-volume').value),
                sfx: parseInt(document.getElementById('sfx-volume').value)
            },
            ui: {
                fontScale: document.getElementById('font-scale').value,
                highContrast: document.getElementById('high-contrast').checked
            }
        };

        try {
            await eel.py_save_settings(newSettings)();
            this.settings = newSettings;
            this.hideSettings();
            this.showNotification('Configuración guardada correctamente');
        } catch (error) {
            console.error('Error saving settings:', error);
            this.showNotification('Error al guardar la configuración', 'error');
        }
    }

    async updateVolume(category, value) {
        try {
            await eel.py_set_volume(category, value)();
        } catch (error) {
            console.error('Error updating volume:', error);
        }
    }

    async updateDisplayMode(mode) {
        try {
            await eel.py_apply_display_mode(mode)();
        } catch (error) {
            console.error('Error updating display mode:', error);
        }
    }

    updateScreenSize(size) {
        // This would typically be handled by the game engine
        console.log('Screen size changed to:', size);
        this.showNotification(`Tamaño de pantalla cambiado a ${size}`);
    }

    updateFontScale(scale) {
        // Apply font scale to the interface
        document.body.classList.remove('font-small', 'font-normal', 'font-large');
        document.body.classList.add(`font-${scale}`);
    }

    updateHighContrast(enabled) {
        if (enabled) {
            document.body.classList.add('high-contrast');
        } else {
            document.body.classList.remove('high-contrast');
        }
    }

    showNotification(message, type = 'success') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;
        
        // Style the notification
        Object.assign(notification.style, {
            position: 'fixed',
            top: '20px',
            right: '20px',
            padding: '1rem 2rem',
            borderRadius: '8px',
            color: 'white',
            fontWeight: '600',
            zIndex: '9999',
            animation: 'slideInRight 0.3s ease-out',
            background: type === 'error' ? '#FF6347' : '#228B22'
        });

        document.body.appendChild(notification);

        // Remove after 3 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOutRight 0.3s ease-out';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 3000);
    }

    handleKeyboard(e) {
        switch (e.key) {
            case 'Escape':
                if (!document.getElementById('settings-modal').classList.contains('hidden')) {
                    this.hideSettings();
                } else if (this.currentView !== 'main-menu') {
                    this.showMainMenu();
                }
                break;
            case 'Enter':
                if (this.currentView === 'login') {
                    document.getElementById('login-form-element').dispatchEvent(new Event('submit'));
                } else if (this.currentView === 'register') {
                    // In multi-step register: Enter advances until the last step, then submits
                    if (this.currentStep < 3) {
                        e.preventDefault();
                        if (this.validateCurrentStep()) {
                            this.nextStep();
                        }
                    } else {
                        document.getElementById('register-form-element').dispatchEvent(new Event('submit'));
                    }
                }
                break;
        }
    }

    initParallax() {
        // Simple parallax effect for background layers
        let ticking = false;

        const updateParallax = () => {
            const scrolled = window.pageYOffset;
            const parallaxLayers = document.querySelectorAll('.parallax-layer');
            
            parallaxLayers.forEach((layer, index) => {
                const speed = (index + 1) * 0.1;
                const yPos = -(scrolled * speed);
                layer.style.transform = `translateY(${yPos}px)`;
            });
            
            ticking = false;
        };

        const requestTick = () => {
            if (!ticking) {
                requestAnimationFrame(updateParallax);
                ticking = true;
            }
        };

        // Add subtle mouse movement parallax
        document.addEventListener('mousemove', (e) => {
            const mouseX = e.clientX / window.innerWidth;
            const mouseY = e.clientY / window.innerHeight;
            
            const parallaxLayers = document.querySelectorAll('.parallax-layer');
            parallaxLayers.forEach((layer, index) => {
                const speed = (index + 1) * 2;
                const x = (mouseX - 0.5) * speed;
                const y = (mouseY - 0.5) * speed;
                layer.style.transform = `translate(${x}px, ${y}px)`;
            });
        });

        window.addEventListener('scroll', requestTick);
    }
}

// Add CSS for notifications
const notificationStyles = document.createElement('style');
notificationStyles.textContent = `
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(100%);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }

    @keyframes slideOutRight {
        from {
            opacity: 1;
            transform: translateX(0);
        }
        to {
            opacity: 0;
            transform: translateX(100%);
        }
    }

    .font-small {
        font-size: 0.9em;
    }

    .font-large {
        font-size: 1.1em;
    }

    .high-contrast {
        filter: contrast(1.5) brightness(1.2);
    }

    .high-contrast .farm-btn {
        border: 3px solid currentColor;
    }
`;
document.head.appendChild(notificationStyles);

// Initialize the menu manager when the page loads
document.addEventListener('DOMContentLoaded', () => {
    window.farmMenu = new FarmMenuManager();
});

// Handle window close
window.addEventListener('beforeunload', () => {
    // Any cleanup if needed
});
