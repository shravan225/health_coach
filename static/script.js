let currentUser = null;
let isWaitingForResponse = false;

// Check authentication status on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('AI Health Coach with Gemini AI Loaded');
    checkAuthentication();
});

async function checkAuthentication() {
    try {
        const response = await fetch('/api/check-auth');
        const result = await response.json();
        
        if (result.authenticated) {
            currentUser = result.user_id;
            showDashboard();
        } else {
            showSetup();
        }
    } catch (error) {
        console.error('Error checking authentication:', error);
        showSetup();
    }
}

function showSetup() {
    document.getElementById('setup-section').classList.remove('hidden');
    document.getElementById('dashboard-section').classList.add('hidden');
}

function showDashboard() {
    document.getElementById('setup-section').classList.add('hidden');
    document.getElementById('dashboard-section').classList.remove('hidden');
    loadRecommendations();
}

document.getElementById('setup-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const formData = {
        age: parseInt(document.getElementById('age').value),
        weight: parseFloat(document.getElementById('weight').value),
        height: parseInt(document.getElementById('height').value),
        goals: Array.from(document.getElementById('goals').selectedOptions).map(opt => opt.value)
    };
    
    try {
        const response = await fetch('/api/setup', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData),
            credentials: 'include'
        });
        
        const result = await response.json();
        
        if (result.status === 'success') {
            currentUser = result.user_id;
            showDashboard();
            alert('Profile setup successful! You can now chat with your AI Health Coach.');
        } else {
            alert('Setup failed: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error setting up profile:', error);
        alert('Error setting up profile. Please try again.');
    }
});

function showActivityForm() {
    hideAllForms();
    document.getElementById('activity-form').classList.remove('hidden');
}

function showNutritionForm() {
    hideAllForms();
    document.getElementById('nutrition-form').classList.remove('hidden');
}

function showSleepForm() {
    hideAllForms();
    document.getElementById('sleep-form').classList.remove('hidden');
}

function showChatInterface() {
    hideAllForms();
    document.getElementById('chat-interface').classList.remove('hidden');
    loadChatHistory();
}

function hideAllForms() {
    const forms = document.querySelectorAll('.input-form');
    forms.forEach(form => form.classList.add('hidden'));
}

async function submitActivity() {
    const steps = document.getElementById('steps').value;
    const exerciseMinutes = document.getElementById('exercise-minutes').value;
    
    if (!steps && !exerciseMinutes) {
        alert('Please enter at least steps or exercise minutes');
        return;
    }
    
    const activityData = {
        type: 'activity',
        steps: parseInt(steps) || 0,
        exercise_minutes: parseInt(exerciseMinutes) || 0
    };
    
    await submitHealthData(activityData);
}

async function submitNutrition() {
    const calories = document.getElementById('calories').value;
    const foodJournal = document.getElementById('food-journal').value;
    
    if (!calories && !foodJournal) {
        alert('Please enter calories or food journal');
        return;
    }
    
    const nutritionData = {
        type: 'nutrition',
        calories: parseInt(calories) || 0,
        food_journal: foodJournal
    };
    
    await submitHealthData(nutritionData);
}

async function submitSleep() {
    const duration = document.getElementById('sleep-duration').value;
    const quality = document.getElementById('sleep-quality').value;
    
    if (!duration) {
        alert('Please enter sleep duration');
        return;
    }
    
    const sleepData = {
        type: 'sleep',
        duration_hours: parseFloat(duration) || 0,
        quality: parseInt(quality) || 5
    };
    
    await submitHealthData(sleepData);
}

async function submitHealthData(data) {
    try {
        const response = await fetch('/api/health-data', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
            credentials: 'include'
        });
        
        if (response.status === 401) {
            alert('Session expired. Please refresh and setup your profile again.');
            showSetup();
            return;
        }
        
        const result = await response.json();
        
        if (result.status === 'data_received') {
            displayRecommendations(result.recommendations);
            hideAllForms();
            clearFormInputs();
            showSuccessMessage('Data submitted successfully!');
        } else {
            alert('Error: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error submitting data:', error);
        alert('Error submitting data. Please try again.');
    }
}

// Chat functionality
function setExampleQuestion(question) {
    document.getElementById('chat-input').value = question;
    document.getElementById('chat-input').focus();
}

async function sendMessage() {
    if (isWaitingForResponse) return;
    
    const chatInput = document.getElementById('chat-input');
    const message = chatInput.value.trim();
    
    if (!message) return;
    
    // Add user message to chat
    addMessageToChat(message, 'user');
    chatInput.value = '';
    
    // Show typing indicator
    showTypingIndicator();
    isWaitingForResponse = true;
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message }),
            credentials: 'include'
        });
        
        if (response.status === 401) {
            hideTypingIndicator();
            addMessageToChat('Please complete the setup process first.', 'error');
            showSetup();
            isWaitingForResponse = false;
            return;
        }
        
        const result = await response.json();
        hideTypingIndicator();
        
        if (result.response) {
            addMessageToChat(result.response, 'ai');
        } else if (result.error) {
            addMessageToChat('Error: ' + result.error, 'error');
        } else {
            addMessageToChat('Please try again.', 'error');
        }
    } catch (error) {
        console.error('Error sending message:', error);
        hideTypingIndicator();
        addMessageToChat('Connection issue. Please check your internet.', 'error');
    }
    
    isWaitingForResponse = false;
}

function addMessageToChat(message, sender) {
    const chatMessages = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    // Format message with line breaks
    const formattedMessage = message.replace(/\n/g, '<br>');
    
    if (sender === 'user') {
        messageDiv.innerHTML = `<strong>You:</strong> ${formattedMessage}`;
    } else if (sender === 'ai') {
        messageDiv.innerHTML = `<strong>AI Coach:</strong> ${formattedMessage}`;
    } else {
        messageDiv.innerHTML = `<strong>System:</strong> ${formattedMessage}`;
        messageDiv.style.background = '#fff3cd';
        messageDiv.style.borderLeftColor = '#ffc107';
    }
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showTypingIndicator() {
    const chatMessages = document.getElementById('chat-messages');
    const typingDiv = document.createElement('div');
    typingDiv.id = 'typing-indicator';
    typingDiv.className = 'typing-indicator';
    typingDiv.innerHTML = '<strong>AI Coach:</strong> <span class="typing-dots">...</span>';
    
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function hideTypingIndicator() {
    const typingIndicator = document.getElementById('typing-indicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

async function loadChatHistory() {
    try {
        const response = await fetch('/api/conversation-history', {
            credentials: 'include'
        });
        
        if (response.status === 401) return;
        
        const history = await response.json();
        
        if (history.conversations && history.conversations.length > 0) {
            const chatMessages = document.getElementById('chat-messages');
            chatMessages.innerHTML = '';
            
            history.conversations.forEach(conv => {
                if (conv.data && conv.data.user_message) {
                    addMessageToChat(conv.data.user_message, 'user');
                    addMessageToChat(conv.data.ai_response, 'ai');
                }
            });
        }
    } catch (error) {
        console.error('Error loading chat history:', error);
    }
}

// Enter key support for chat
document.getElementById('chat-input').addEventListener('keypress', function(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

async function loadRecommendations() {
    try {
        const response = await fetch('/api/recommendations', {
            credentials: 'include'
        });
        
        if (response.status === 401) return;
        
        const recommendations = await response.json();
        displayRecommendations(recommendations);
    } catch (error) {
        console.error('Error loading recommendations:', error);
    }
}

function displayRecommendations(recommendations) {
    const container = document.getElementById('recommendations-list');
    
    if (!recommendations || recommendations.error) {
        container.innerHTML = '<div class="no-data">Complete your profile and start tracking data for personalized recommendations!</div>';
        return;
    }
    
    if (recommendations.recommendations && recommendations.recommendations.length > 0) {
        container.innerHTML = recommendations.recommendations.map(rec => `
            <div class="recommendation-card ${rec.priority || 'medium'}">
                <strong>${rec.category ? rec.category.toUpperCase() : 'GENERAL'}</strong>
                <p>${rec.message}</p>
                <small>Priority: ${rec.priority || 'medium'}</small>
            </div>
        `).join('');
    } else if (recommendations.daily_plan) {
        let planHtml = '<div class="daily-plan">';
        for (const [time, activities] of Object.entries(recommendations.daily_plan)) {
            planHtml += `<h4>${time.charAt(0).toUpperCase() + time.slice(1)}</h4>`;
            planHtml += '<ul>';
            activities.forEach(activity => {
                planHtml += `<li>${activity}</li>`;
            });
            planHtml += '</ul>';
        }
        planHtml += '</div>';
        container.innerHTML = planHtml;
    } else {
        container.innerHTML = '<div class="no-data">Start tracking your health data for personalized recommendations!</div>';
    }
}

async function getProgress() {
    try {
        const response = await fetch('/api/progress', {
            credentials: 'include'
        });
        
        if (response.status === 401) return;
        
        const progress = await response.json();
        displayProgress(progress);
    } catch (error) {
        console.error('Error loading progress:', error);
    }
}

function displayProgress(progress) {
    const container = document.getElementById('progress-data');
    
    if (progress.error) {
        container.innerHTML = `<div class="error">${progress.error}</div>`;
        return;
    }
    
    if (progress.message) {
        container.innerHTML = `<div class="info">${progress.message}</div>`;
        return;
    }
    
    let html = '<div class="progress-summary">';
    
    if (progress.weekly_trends) {
        html += '<h4>📊 Weekly Trends</h4>';
        for (const [trend, value] of Object.entries(progress.weekly_trends)) {
            html += `<div class="progress-item"><strong>${trend.replace('_', ' ')}:</strong> ${value}</div>`;
        }
    }
    
    if (progress.achievements && progress.achievements.length > 0) {
        html += '<h4>🏆 Achievements</h4>';
        progress.achievements.forEach(achievement => {
            html += `<div class="progress-item">${achievement}</div>`;
        });
    }
    
    if (progress.improvement_areas && progress.improvement_areas.length > 0) {
        html += '<h4>🎯 Focus Areas</h4>';
        progress.improvement_areas.forEach(area => {
            html += `<div class="progress-item">${area}</div>`;
        });
    }
    
    html += '</div>';
    container.innerHTML = html;
}

function showSuccessMessage(message) {
    const alertDiv = document.createElement('div');
    alertDiv.className = 'success-message';
    alertDiv.textContent = message;
    alertDiv.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: #4CAF50;
        color: white;
        padding: 15px 20px;
        border-radius: 5px;
        z-index: 1000;
        animation: slideIn 0.3s ease;
    `;
    
    document.body.appendChild(alertDiv);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 3000);
}

function clearFormInputs() {
    document.getElementById('steps').value = '';
    document.getElementById('exercise-minutes').value = '';
    document.getElementById('calories').value = '';
    document.getElementById('food-journal').value = '';
    document.getElementById('sleep-duration').value = '';
    document.getElementById('sleep-quality').value = '';
}

// Auto-refresh recommendations every 2 minutes
setInterval(loadRecommendations, 120000);

// Add CSS for typing animation
const style = document.createElement('style');
style.textContent = `
    @keyframes typing {
        0%, 60%, 100% { opacity: 1; }
        30% { opacity: 0.3; }
    }
    .typing-dots {
        animation: typing 1.5s infinite;
    }
`;
document.head.appendChild(style);