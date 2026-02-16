/**
 * LifeSkills Buddy - AI Assistant
 * Chat interface and conversation handling
 */

class AIAssistant {
    constructor(childId, csrfToken) {
        this.childId = childId;
        this.csrfToken = csrfToken;
        this.messagesContainer = document.getElementById('chatMessages');
        this.inputField = document.getElementById('chatInput');
        this.isProcessing = false;
        this.conversationHistory = [];
        
        this.init();
    }
    
    init() {
        // Initialize speech engine with child-friendly settings
        if (window.SpeechEngine) {
            window.SpeechEngine.setRate(0.9);
            window.SpeechEngine.setPitch(1.1);
        }
        
        // Event listeners
        this.inputField?.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Load proactive prompts
        setTimeout(() => this.loadProactivePrompts(), 2000);
    }
    
    async sendMessage(customMessage = null) {
        const message = customMessage || this.inputField?.value.trim();
        
        if (!message || this.isProcessing) return;
        
        this.isProcessing = true;
        this.inputField.value = '';
        
        // Add user message to chat
        this.addMessage(message, 'user');
        
        // Show typing indicator
        this.showTyping();
        
        try {
            const response = await fetch('/assistant/message', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.csrfToken
                },
                body: JSON.stringify({
                    child_id: this.childId,
                    message: message
                })
            });
            
            const data = await response.json();
            
            this.hideTyping();
            
            if (data.success) {
                // Add assistant response
                this.addMessage(data.response.text, 'assistant', data.response.suggestions);
                
                // Speak the response
                if (window.SpeechEngine) {
                    window.SpeechEngine.speak(data.response.text);
                }
                
                // Store in history
                this.conversationHistory.push({
                    user: message,
                    assistant: data.response.text,
                    emotion: data.emotion
                });
                
                // Handle emotion if detected
                if (data.emotion && data.emotion.emotion !== 'neutral') {
                    this.handleEmotionDetection(data.emotion);
                }
            }
        } catch (error) {
            this.hideTyping();
            this.addMessage("Oops! Something went wrong. Let's try again! 💙", 'assistant');
            console.error('Assistant error:', error);
        } finally {
            this.isProcessing = false;
        }
    }
    
    addMessage(text, type, suggestions = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message message-${type}`;
        
        const avatarSrc = type === 'assistant' 
            ? 'https://img.icons8.com/fluency/64/robot.png'
            : 'https://img.icons8.com/fluency/64/baby.png';
        
        let suggestionsHtml = '';
        if (suggestions && suggestions.length > 0) {
            suggestionsHtml = '<div class="suggestions">' + 
                suggestions.map(s => `<button class="suggestion-btn" onclick="assistant.sendSuggestion('${s.replace(/'/g, "\\'")}')">${s}</button>`).join('') +
                '</div>';
        }
        
        messageDiv.innerHTML = `
            <div class="message-avatar">
                <img src="${avatarSrc}" alt="${type}">
            </div>
            <div class="message-content">
                <p>${this.formatMessage(text)}</p>
                ${suggestionsHtml}
            </div>
        `;
        
        this.messagesContainer.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    formatMessage(text) {
        // Convert newlines to <br>
        return text.replace(/\n/g, '<br>');
    }
    
    sendSuggestion(text) {
        this.inputField.value = text;
        this.sendMessage();
    }
    
    showTyping() {
        const typingDiv = document.createElement('div');
        typingDiv.id = 'typingIndicator';
        typingDiv.className = 'message message-assistant';
        typingDiv.innerHTML = `
            <div class="message-avatar">
                <img src="https://img.icons8.com/fluency/64/robot.png" alt="Assistant">
            </div>
            <div class="message-content">
                <div class="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        `;
        this.messagesContainer.appendChild(typingDiv);
        this.scrollToBottom();
    }
    
    hideTyping() {
        const typingDiv = document.getElementById('typingIndicator');
        if (typingDiv) {
            typingDiv.remove();
        }
    }
    
    scrollToBottom() {
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
    }
    
    handleEmotionDetection(emotion) {
        // Show emotion indicator
        const indicator = document.createElement('div');
        indicator.className = 'emotion-indicator';
        
        const emotionEmojis = {
            happy: '😊',
            sad: '😢',
            angry: '😠',
            scared: '😨',
            confused: '😕',
            tired: '😴'
        };
        
        indicator.innerHTML = `
            <span>${emotionEmojis[emotion.emotion] || '😐'}</span>
            <span>Feeling ${emotion.emotion}</span>
        `;
        
        // Add to the latest message
        const lastMessage = this.messagesContainer.querySelector('.message-assistant:last-child .message-content');
        if (lastMessage) {
            lastMessage.prepend(indicator);
        }
    }
    
    async loadProactivePrompts() {
        try {
            const response = await fetch(`/assistant/proactive/${this.childId}`);
            const data = await response.json();
            
            if (data.success && data.prompts.length > 0) {
                this.showProactivePrompt(data.prompts[0]);
            }
        } catch (error) {
            console.error('Error loading prompts:', error);
        }
    }
    
    showProactivePrompt(prompt) {
        const promptDiv = document.createElement('div');
        promptDiv.className = 'proactive-prompt';
        promptDiv.onclick = () => {
            this.sendSuggestion(prompt.message);
            promptDiv.remove();
        };
        
        promptDiv.innerHTML = `
            <img src="https://img.icons8.com/fluency/48/idea.png" alt="Suggestion">
            <div>
                <strong>Suggestion</strong>
                <p>${prompt.message}</p>
            </div>
        `;
        
        // Insert before the last message
        const firstMessage = this.messagesContainer.querySelector('.message');
        if (firstMessage) {
            firstMessage.after(promptDiv);
        }
    }
    
    startVoiceInput() {
        if (!window.SpeechEngine || window.SpeechEngine.isListening) {
            return;
        }
        
        const micBtn = document.getElementById('micBtn');
        micBtn?.classList.add('listening');
        
        window.SpeechEngine.listen()
            .then(transcript => {
                this.inputField.value = transcript;
                this.sendMessage();
            })
            .catch(error => {
                console.error('Speech recognition error:', error);
                if (window.LifeSkillsBuddy) {
                    window.LifeSkillsBuddy.showToast('Could not understand. Please try again!', 'warning');
                }
            })
            .finally(() => {
                micBtn?.classList.remove('listening');
            });
    }
    
    stopVoiceInput() {
        window.SpeechEngine?.stopListening();
        document.getElementById('micBtn')?.classList.remove('listening');
    }
    
    toggleVoiceInput() {
        if (window.SpeechEngine?.isListening) {
            this.stopVoiceInput();
        } else {
            this.startVoiceInput();
        }
    }
}

// Initialize assistant when page loads
let assistant = null;

function initAssistant(childId, csrfToken) {
    assistant = new AIAssistant(childId, csrfToken);
    return assistant;
}

// Global functions for inline handlers
function sendMessage() {
    assistant?.sendMessage();
}

function toggleMic() {
    assistant?.toggleVoiceInput();
}

function sendSuggestion(text) {
    assistant?.sendSuggestion(text);
}

function handleKeyPress(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

// Export
window.AIAssistant = AIAssistant;
window.initAssistant = initAssistant;