let currentUser = null;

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
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        
        if (result.status === 'success') {
            currentUser = result.user_id;
            showDashboard();
        }
    } catch (error) {
        console.error('Error setting up profile:', error);
        alert('Error setting up profile. Please try again.');
    }
});

function showDashboard() {
    document.getElementById('setup-section').classList.add('hidden');
    document.getElementById('dashboard-section').classList.remove('hidden');
    loadRecommendations();
}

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
    // Similar implementation for sleep form
}

function showJournalForm() {
    hideAllForms();
    // Similar implementation for journal form
}

function hideAllForms() {
    const forms = document.querySelectorAll('.input-form');
    forms.forEach(form => form.classList.add('hidden'));
}

async function submitActivity() {
    const activityData = {
        type: 'activity',
        steps: parseInt(document.getElementById('steps').value) || 0,
        exercise_minutes: parseInt(document.getElementById('exercise-minutes').value) || 0
    };
    
    await submitHealthData(activityData);
}

async function submitNutrition() {
    const nutritionData = {
        type: 'nutrition',
        calories: parseInt(document.getElementById('calories').value) || 0,
        food_journal: document.getElementById('food-journal').value
    };
    
    await submitHealthData(nutritionData);
}

async function submitHealthData(data) {
    try {
        const response = await fetch('/api/health-data', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.status === 'data_received') {
            displayRecommendations(result.recommendations);
            hideAllForms();
            clearFormInputs();
        }
    } catch (error) {
        console.error('Error submitting data:', error);
        alert('Error submitting data. Please try again.');
    }
}

async function loadRecommendations() {
    try {
        const response = await fetch('/api/recommendations');
        const recommendations = await response.json();
        displayRecommendations(recommendations);
    } catch (error) {
        console.error('Error loading recommendations:', error);
    }
}

function displayRecommendations(recommendations) {
    const container = document.getElementById('recommendations-list');
    
    if (!recommendations.recommendations || recommendations.recommendations.length === 0) {
        container.innerHTML = '<p>No recommendations available. Start logging your health data!</p>';
        return;
    }
    
    container.innerHTML = recommendations.recommendations.map(rec => `
        <div class="recommendation-card ${rec.priority}">
            <strong>${rec.category.toUpperCase()}</strong>
            <p>${rec.message}</p>
            <small>Priority: ${rec.priority}</small>
        </div>
    `).join('');
}

async function getProgress() {
    try {
        const response = await fetch('/api/progress');
        const progress = await response.json();
        displayProgress(progress);
    } catch (error) {
        console.error('Error loading progress:', error);
    }
}

function displayProgress(progress) {
    const container = document.getElementById('progress-data');
    
    if (progress.message) {
        container.innerHTML = `<p>${progress.message}</p>`;
        return;
    }
    
    let html = '<div class="progress-summary">';
    
    if (progress.weekly_trends) {
        html += '<h4>Weekly Trends</h4>';
        for (const [trend, value] of Object.entries(progress.weekly_trends)) {
            html += `<p>${trend.replace('_', ' ')}: ${value}</p>`;
        }
    }
    
    if (progress.achievements && progress.achievements.length > 0) {
        html += '<h4>Achievements</h4>';
        progress.achievements.forEach(achievement => {
            html += `<p>🎉 ${achievement}</p>`;
        });
    }
    
    if (progress.improvement_areas && progress.improvement_areas.length > 0) {
        html += '<h4>Areas for Improvement</h4>';
        progress.improvement_areas.forEach(area => {
            html += `<p>📊 Focus on: ${area}</p>`;
        });
    }
    
    html += '</div>';
    container.innerHTML = html;
}

function clearFormInputs() {
    document.getElementById('steps').value = '';
    document.getElementById('exercise-minutes').value = '';
    document.getElementById('calories').value = '';
    document.getElementById('food-journal').value = '';
}

// Load recommendations every 5 minutes
setInterval(loadRecommendations, 300000);