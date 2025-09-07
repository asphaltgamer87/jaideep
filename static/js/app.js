// Global variables
let isLoading = false;
let loadingModal;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    // Initialize Bootstrap modal
    const loadingModalElement = document.getElementById('loadingModal');
    if (loadingModalElement) {
        loadingModal = new bootstrap.Modal(loadingModalElement);
    }
    
    // Initialize chat if on chat page
    if (document.getElementById('chat-form')) {
        initializeChat();
    }
    
    // Initialize upgrade button
    const upgradeBtn = document.getElementById('upgrade-btn');
    if (upgradeBtn) {
        upgradeBtn.addEventListener('click', handleUpgrade);
    }
    
    // Auto-dismiss alerts after 5 seconds
    setTimeout(() => {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(alert => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);
});

// Initialize chat functionality
function initializeChat() {
    const chatForm = document.getElementById('chat-form');
    const messageInput = document.getElementById('message-input');
    const sendButton = document.getElementById('send-button');
    const chatMessages = document.getElementById('chat-messages');
    
    if (!chatForm) return;
    
    // Handle form submission
    chatForm.addEventListener('submit', function(e) {
        e.preventDefault();
        sendMessage();
    });
    
    // Handle Enter key in textarea (Shift+Enter for new line)
    messageInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    
    // Auto-scroll to bottom when new messages are added
    scrollToBottom();
}

// Send message to AI
async function sendMessage() {
    if (isLoading) return;
    
    const messageInput = document.getElementById('message-input');
    const sendButton = document.getElementById('send-button');
    const message = messageInput.value.trim();
    
    if (!message) {
        showAlert('Please enter a message', 'warning');
        return;
    }
    
    // Get selected AI engine
    const selectedEngine = document.querySelector('input[name="ai_engine"]:checked');
    if (!selectedEngine) {
        showAlert('Please select an AI engine', 'warning');
        return;
    }
    
    // Disable form and show loading
    isLoading = true;
    messageInput.disabled = true;
    sendButton.disabled = true;
    showLoading();
    
    // Add user message to chat immediately
    addMessageToChat(message, 'user', 'You');
    messageInput.value = '';
    
    try {
        const response = await fetch('/send_message', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                ai_engine: selectedEngine.value
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Add AI response to chat
            addMessageToChat(data.response, 'ai', data.ai_engine);
            
            // Update usage counter
            updateUsageCounter(data.remaining_requests, data.is_premium);
            
            // Show upgrade notice if needed
            if (!data.is_premium && data.remaining_requests <= 1) {
                showUpgradeNotice();
            }
        } else {
            // Handle errors
            if (data.upgrade_needed) {
                showUpgradeModal();
            } else {
                showAlert(data.error || 'Failed to send message', 'danger');
            }
        }
    } catch (error) {
        console.error('Error sending message:', error);
        showAlert('Network error. Please try again.', 'danger');
    } finally {
        // Re-enable form and hide loading
        isLoading = false;
        messageInput.disabled = false;
        sendButton.disabled = false;
        hideLoading();
        messageInput.focus();
    }
}

// Add message to chat interface
function addMessageToChat(message, type, sender) {
    const chatMessages = document.getElementById('chat-messages');
    const timestamp = new Date().toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    // Remove empty chat message if it exists
    const emptyChat = chatMessages.querySelector('.empty-chat');
    if (emptyChat) {
        emptyChat.remove();
    }
    
    // Create message group container
    let messageGroup = chatMessages.lastElementChild;
    
    // If this is a user message or there's no previous group, create a new one
    if (type === 'user' || !messageGroup || !messageGroup.classList.contains('message-group')) {
        messageGroup = document.createElement('div');
        messageGroup.className = 'message-group';
        chatMessages.appendChild(messageGroup);
    }
    
    // Create message element
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    
    const messageHeader = document.createElement('div');
    messageHeader.className = 'message-header';
    
    const icon = document.createElement('i');
    icon.className = type === 'user' ? 'fas fa-user' : 'fas fa-robot';
    
    const senderSpan = document.createElement('span');
    senderSpan.className = 'message-sender';
    senderSpan.textContent = type === 'user' ? sender : sender.charAt(0).toUpperCase() + sender.slice(1);
    
    const timeSpan = document.createElement('span');
    timeSpan.className = 'message-time';
    timeSpan.textContent = timestamp;
    
    const messageText = document.createElement('div');
    messageText.className = 'message-text';
    messageText.textContent = message;
    
    // Assemble the message
    messageHeader.appendChild(icon);
    messageHeader.appendChild(senderSpan);
    messageHeader.appendChild(timeSpan);
    
    messageContent.appendChild(messageHeader);
    messageContent.appendChild(messageText);
    
    messageDiv.appendChild(messageContent);
    messageGroup.appendChild(messageDiv);
    
    // Scroll to bottom
    scrollToBottom();
}

// Update usage counter
function updateUsageCounter(remainingRequests, isPremium) {
    const usageCounter = document.getElementById('usage-counter');
    const remainingCount = document.getElementById('remaining-count');
    
    if (isPremium) {
        if (usageCounter) {
            usageCounter.innerHTML = '<i class="fas fa-crown me-1"></i>Premium - Unlimited';
            usageCounter.className = 'badge bg-warning text-dark';
        }
    } else {
        if (remainingCount) {
            remainingCount.textContent = remainingRequests;
        }
        
        // Change color based on remaining requests
        if (usageCounter) {
            if (remainingRequests <= 1) {
                usageCounter.className = 'badge bg-danger';
            } else if (remainingRequests <= 2) {
                usageCounter.className = 'badge bg-warning';
            } else {
                usageCounter.className = 'badge bg-info';
            }
        }
    }
}

// Show upgrade notice
function showUpgradeNotice() {
    const upgradeNotice = document.querySelector('.upgrade-notice');
    if (upgradeNotice) {
        upgradeNotice.style.display = 'block';
    }
}

// Show upgrade modal for limit exceeded
function showUpgradeModal() {
    const modalHtml = `
        <div class="modal fade" id="upgradeModal" tabindex="-1">
            <div class="modal-dialog modal-dialog-centered">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">
                            <i class="fas fa-exclamation-triangle text-warning me-2"></i>
                            Free Limit Reached
                        </h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body text-center">
                        <i class="fas fa-crown" style="font-size: 3rem; color: #ffc107; margin-bottom: 1rem;"></i>
                        <h5>Upgrade to Premium</h5>
                        <p>You've used all 5 free requests for today. Upgrade to Premium for unlimited access!</p>
                        <div class="d-grid gap-2">
                            <button type="button" class="btn btn-warning" onclick="handleUpgrade()">
                                <i class="fas fa-crown me-2"></i>
                                Upgrade for ₹10
                            </button>
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                                Maybe Later
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Remove existing modal if any
    const existingModal = document.getElementById('upgradeModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    // Add new modal to body
    document.body.insertAdjacentHTML('beforeend', modalHtml);
    
    // Show modal
    const upgradeModal = new bootstrap.Modal(document.getElementById('upgradeModal'));
    upgradeModal.show();
}

// Handle premium upgrade
async function handleUpgrade() {
    try {
        const response = await fetch('/upgrade_premium', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert(data.message, 'success');
            
            // Update UI to reflect premium status
            updateUsageCounter(-1, true);
            
            // Hide upgrade notices
            const upgradeNotice = document.querySelector('.upgrade-notice');
            if (upgradeNotice) {
                upgradeNotice.style.display = 'none';
            }
            
            // Close any open upgrade modals
            const upgradeModal = document.getElementById('upgradeModal');
            if (upgradeModal) {
                const modal = bootstrap.Modal.getInstance(upgradeModal);
                if (modal) modal.hide();
            }
            
            // Reload page to update navigation
            setTimeout(() => {
                window.location.reload();
            }, 2000);
        } else {
            showAlert(data.error || 'Upgrade failed', 'danger');
        }
    } catch (error) {
        console.error('Error upgrading:', error);
        showAlert('Network error during upgrade', 'danger');
    }
}

// Show loading modal
function showLoading() {
    if (loadingModal) {
        loadingModal.show();
    }
}

// Hide loading modal
function hideLoading() {
    if (loadingModal) {
        loadingModal.hide();
    }
}

// Scroll chat to bottom
function scrollToBottom() {
    const chatMessages = document.getElementById('chat-messages');
    if (chatMessages) {
        setTimeout(() => {
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }, 100);
    }
}

// Show alert message
function showAlert(message, type = 'info') {
    const alertHtml = `
        <div class="alert alert-${type} alert-dismissible fade show" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    // Find or create alert container
    let alertContainer = document.querySelector('.alert-container');
    if (!alertContainer) {
        alertContainer = document.createElement('div');
        alertContainer.className = 'alert-container position-fixed top-0 end-0 p-3';
        alertContainer.style.zIndex = '1050';
        document.body.appendChild(alertContainer);
    }
    
    // Add alert
    alertContainer.insertAdjacentHTML('afterbegin', alertHtml);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        const alert = alertContainer.querySelector('.alert');
        if (alert) {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }
    }, 5000);
}

// Landing page animations
function initLandingAnimations() {
    // Counter animation
    const counters = document.querySelectorAll('.counter');
    counters.forEach(counter => {
        const target = parseInt(counter.getAttribute('data-target'));
        const increment = target / 50;
        let current = 0;
        
        const updateCounter = () => {
            if (current < target) {
                current += increment;
                counter.textContent = Math.ceil(current);
                setTimeout(updateCounter, 30);
            } else {
                counter.textContent = target;
            }
        };
        
        // Start animation when element is in viewport
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    updateCounter();
                    observer.unobserve(entry.target);
                }
            });
        });
        
        observer.observe(counter);
    });
    
    // Scroll-triggered animations
    const animatedElements = document.querySelectorAll('.fade-in-up');
    const animationObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                animationObserver.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    });
    
    animatedElements.forEach(element => {
        element.style.opacity = '0';
        element.style.transform = 'translateY(20px)';
        element.style.transition = 'opacity 0.8s ease-out, transform 0.8s ease-out';
        animationObserver.observe(element);
    });
    
    // Floating elements mouse interaction
    const floatingElements = document.querySelectorAll('.floating-element');
    document.addEventListener('mousemove', (e) => {
        const mouseX = e.clientX / window.innerWidth;
        const mouseY = e.clientY / window.innerHeight;
        
        floatingElements.forEach((element, index) => {
            const speed = parseFloat(element.getAttribute('data-speed')) || 0.5;
            const x = mouseX * 50 * speed;
            const y = mouseY * 50 * speed;
            
            element.style.transform = `translate(${x}px, ${y}px)`;
        });
    });
    
    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Parallax effect for hero background
    window.addEventListener('scroll', () => {
        const scrolled = window.pageYOffset;
        const rate = scrolled * -0.5;
        const heroBackground = document.querySelector('.hero-background');
        if (heroBackground) {
            heroBackground.style.transform = `translateY(${rate}px)`;
        }
    });
    
    // Add sparkle effect on button hover
    const primaryButtons = document.querySelectorAll('.btn-primary');
    primaryButtons.forEach(button => {
        button.addEventListener('mouseenter', function() {
            if (!this.querySelector('.sparkle')) {
                const sparkle = document.createElement('span');
                sparkle.className = 'sparkle';
                sparkle.style.cssText = `
                    position: absolute;
                    top: 50%;
                    left: 50%;
                    width: 0;
                    height: 0;
                    background: radial-gradient(circle, rgba(255,255,255,0.8) 0%, transparent 70%);
                    border-radius: 50%;
                    transform: translate(-50%, -50%);
                    animation: sparkleAnimation 0.6s ease-out;
                    pointer-events: none;
                `;
                
                this.style.position = 'relative';
                this.style.overflow = 'hidden';
                this.appendChild(sparkle);
                
                // Add sparkle animation
                const style = document.createElement('style');
                style.textContent = `
                    @keyframes sparkleAnimation {
                        to {
                            width: 100px;
                            height: 100px;
                            opacity: 0;
                        }
                    }
                `;
                document.head.appendChild(style);
                
                setTimeout(() => {
                    if (sparkle.parentNode) {
                        sparkle.remove();
                    }
                }, 600);
            }
        });
    });
}

// Refresh usage info periodically
setInterval(async function() {
    if (document.getElementById('chat-messages')) {
        try {
            const response = await fetch('/get_usage_info');
            if (response.ok) {
                const data = await response.json();
                updateUsageCounter(data.remaining_requests, data.is_premium);
            }
        } catch (error) {
            // Silently fail - don't spam user with errors
            console.log('Failed to refresh usage info:', error);
        }
    }
}, 60000); // Refresh every minute
