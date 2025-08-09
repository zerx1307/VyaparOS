/**
 * VyaparOS - Main JavaScript
 * This file contains common JavaScript functions used across the application
 */

// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltips = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
    var tooltipList = tooltips.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl)
    });
    
    // Initialize popovers
    var popovers = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'))
    var popoverList = popovers.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl)
    });
    
    // Setup offline mode detection and handling
    setupOfflineDetection();
    
    // Initialize voice assistant if available
    initializeVoiceAssistant();
    
    // Initialize Insights Bot
    initializeInsightsBot();
});

/**
 * Setup offline mode detection and handling
 */
function setupOfflineDetection() {
    // Check if we're online
    function updateOnlineStatus() {
        const offlineIndicator = document.getElementById('offlineIndicator');
        
        if (offlineIndicator) {
            if (navigator.onLine) {
                offlineIndicator.classList.add('d-none');
                // Attempt to sync data if we're coming back online and in offline mode
                if (isInOfflineMode()) {
                    syncOfflineData();
                }
            } else {
                offlineIndicator.classList.remove('d-none');
            }
        }
    }

    // Add event listeners for online/offline events
    window.addEventListener('online', updateOnlineStatus);
    window.addEventListener('offline', updateOnlineStatus);
    
    // Initial check
    updateOnlineStatus();
}

/**
 * Check if the application is currently in offline mode
 */
function isInOfflineMode() {
    // This would be set by the server in the session and made available to JS
    return window.isOfflineMode === true;
}

/**
 * Synchronize offline data with the server
 */
function syncOfflineData() {
    // Only attempt to sync if we're actually online
    if (!navigator.onLine) return;
    
    console.log('Syncing offline data...');
    
    // Get data from IndexedDB or localStorage
    const offlineData = getOfflineData();
    
    if (offlineData && offlineData.length > 0) {
        // Send data to server for syncing
        fetch('/sync_offline_data', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ data: offlineData }),
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                console.log('Data synced successfully');
                // Clear synced data
                clearOfflineData();
                
                // Show success notification
                showNotification('Data synchronized successfully', 'success');
                
                // Refresh the page to show updated data
                setTimeout(() => {
                    window.location.reload();
                }, 2000);
            } else {
                console.error('Error syncing data:', data.error);
                showNotification('Error syncing data: ' + data.error, 'danger');
            }
        })
        .catch(error => {
            console.error('Error syncing data:', error);
            showNotification('Error syncing data. Please try again.', 'danger');
        });
    }
}

/**
 * Get stored offline data
 */
function getOfflineData() {
    // Try to get data from localStorage
    const offlineData = localStorage.getItem('offlineData');
    return offlineData ? JSON.parse(offlineData) : [];
}

/**
 * Clear stored offline data after successful sync
 */
function clearOfflineData() {
    localStorage.removeItem('offlineData');
}

/**
 * Show a notification to the user
 */
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show notification-toast`;
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    // Add to the DOM
    const container = document.createElement('div');
    container.className = 'notification-container';
    container.appendChild(notification);
    document.body.appendChild(container);
    
    // Remove after 5 seconds
    setTimeout(() => {
        container.remove();
    }, 5000);
}

/**
 * Initialize voice assistant
 */
function initializeVoiceAssistant() {
    const voiceButton = document.getElementById('voiceButton');
    
    if (!voiceButton) return;
    
    // Check if browser supports speech recognition
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    
    if (SpeechRecognition) {
        const recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.lang = document.documentElement.lang || 'en-US';
        
        // Start recognition when button is clicked
        voiceButton.addEventListener('click', function() {
            recognition.start();
            voiceButton.classList.add('listening');
        });
        
        // Handle speech recognition results
        recognition.onresult = function(event) {
            const command = event.results[0][0].transcript;
            voiceButton.classList.remove('listening');
            
            // Process the command
            processVoiceCommand(command);
        };
        
        // Handle errors
        recognition.onerror = function(event) {
            voiceButton.classList.remove('listening');
            console.error('Speech recognition error', event.error);
            
            if (event.error === 'not-allowed') {
                showNotification('Microphone access denied. Please enable microphone access to use voice commands.', 'warning');
            } else {
                showNotification('Voice recognition error. Please try again.', 'warning');
            }
        };
        
        // Handle end of recognition
        recognition.onend = function() {
            voiceButton.classList.remove('listening');
        };
    } else {
        // Hide the voice button if speech recognition is not supported
        voiceButton.style.display = 'none';
        console.warn('Speech Recognition API is not supported in this browser');
    }
}

/**
 * Process voice command
 */
function processVoiceCommand(command) {
    console.log('Processing voice command:', command);
    
    // Send command to server for processing
    fetch('/voice_command', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: 'command=' + encodeURIComponent(command)
    })
    .then(response => response.json())
    .then(data => {
        // Handle the response
        if (data.status === 'success') {
            // Show feedback to the user
            showNotification(`Command: "${command}" processed successfully`, 'success');
            
            // Handle different actions
            if (data.action === 'redirect') {
                window.location.href = data.url;
            } else if (data.action === 'show_dashboard') {
                window.location.href = '/dashboard';
            } else if (data.action === 'create_invoice') {
                window.location.href = '/invoices/new';
            } else if (data.action === 'show_message') {
                showNotification(data.message, 'info');
            }
        } else {
            showNotification(`Could not process command: ${data.message}`, 'warning');
        }
    })
    .catch(error => {
        console.error('Error processing voice command:', error);
        showNotification('Error processing voice command', 'danger');
    });
}

/**
 * Initialize Insights Bot
 */
function initializeInsightsBot() {
    const chatForm = document.getElementById('insightsChatForm');
    const chatInput = document.getElementById('insightsChatInput');
    const chatMessages = document.getElementById('insightsChatMessages');
    
    if (!chatForm || !chatInput || !chatMessages) return;
    
    // Handle chat form submission
    chatForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const question = chatInput.value.trim();
        
        if (question === '') return;
        
        // Clear input
        chatInput.value = '';
        
        // Add user message to chat
        addChatMessage(question, 'user');
        
        // Show typing indicator
        const typingIndicator = addTypingIndicator();
        
        // Send question to server
        fetch('/insights_bot', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: 'question=' + encodeURIComponent(question)
        })
        .then(response => response.json())
        .then(data => {
            // Remove typing indicator
            typingIndicator.remove();
            
            // Add bot response to chat
            addChatMessage(data.answer, 'bot');
            
            // Scroll to bottom
            chatMessages.scrollTop = chatMessages.scrollHeight;
        })
        .catch(error => {
            // Remove typing indicator
            typingIndicator.remove();
            
            console.error('Error getting answer from insights bot:', error);
            addChatMessage('Sorry, I encountered an error. Please try again later.', 'bot');
            
            // Scroll to bottom
            chatMessages.scrollTop = chatMessages.scrollHeight;
        });
    });
    
    /**
     * Add a message to the chat window
     */
    function addChatMessage(message, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = sender === 'user' ? 'chat-message chat-message-user' : 'chat-message chat-message-bot';
        messageDiv.textContent = message;
        
        // Add message to chat window
        chatMessages.appendChild(messageDiv);
        
        // Clear floats
        const clearDiv = document.createElement('div');
        clearDiv.style.clear = 'both';
        chatMessages.appendChild(clearDiv);
        
        // Scroll to bottom
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    /**
     * Add typing indicator to the chat
     */
    function addTypingIndicator() {
        const typingDiv = document.createElement('div');
        typingDiv.className = 'chat-message chat-message-bot typing-indicator';
        typingDiv.innerHTML = '<span></span><span></span><span></span>';
        
        // Add typing indicator to chat window
        chatMessages.appendChild(typingDiv);
        
        // Clear floats
        const clearDiv = document.createElement('div');
        clearDiv.style.clear = 'both';
        chatMessages.appendChild(clearDiv);
        
        // Scroll to bottom
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
        return typingDiv;
    }
}
