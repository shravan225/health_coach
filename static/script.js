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
    document.getElementById('sleep-form').classList.remove('hidden');
}

function showJournalForm() {
    hideAllForms();
    document.getElementById('journal-form').classList.remove('hidden');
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

async function submitSleep() {
    const sleepData = {
        type: 'sleep',
        duration_hours: parseFloat(document.getElementById('sleep-duration').value) || 0,
        quality: parseInt(document.getElementById('sleep-quality').value) || 5
    };
    
    await submitHealthData(sleepData);
}

async function submitJournal() {
    const journalText = document.getElementById('journal-text').value;
    if (!journalText.trim()) {
        alert('Please enter some text for your journal entry.');
        return;
    }
    
    const journalData = {
        text: journalText
    };
    
    await submitJournalData(journalData);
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
            alert('Data submitted successfully!');
        } else {
            alert('Error submitting data: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error submitting data:', error);
        alert('Error submitting data. Please try again.');
    }
}

async function submitJournalData(journalData) {
    try {
        const response = await fetch('/api/journal', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(journalData)
        });
        
        const result = await response.json();
        
        if (result.analysis || result.recommendations) {
            displayRecommendations(result.recommendations || result);
            hideAllForms();
            clearFormInputs();
            alert('Journal entry submitted successfully!');
        } else {
            alert('Error submitting journal: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error submitting journal:', error);
        alert('Error submitting journal entry. Please try again.');
    }
}

async function loadRecommendations() {
    try {
        const response = await fetch('/api/recommendations');
        const recommendations = await response.json();
        displayRecommendations(recommendations);
    } catch (error) {
        console.error('Error loading recommendations:', error);
        alert('Error loading recommendations.');
    }
}

function displayRecommendations(recommendations) {
    const container = document.getElementById('recommendations-list');
    
    if (!recommendations || recommendations.error) {
        container.innerHTML = '<div class="no-data">No recommendations available. Start logging your health data!</div>';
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
        // Display daily plan if available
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
        container.innerHTML = '<div class="no-data">No recommendations available. Start logging your health data!</div>';
    }
}

async function getProgress() {
    try {
        const response = await fetch('/api/progress');
        const progress = await response.json();
        displayProgress(progress);
    } catch (error) {
        console.error('Error loading progress:', error);
        alert('Error loading progress data.');
    }
}

function displayProgress(progress) {
    const container = document.getElementById('progress-data');
    
    if (progress.error) {
        container.innerHTML = `<div class="error">Error: ${progress.error}</div>`;
        return;
    }
    
    if (progress.message) {
        container.innerHTML = `<p>${progress.message}</p>`;
        return;
    }
    
    let html = '<div class="progress-summary">';
    
    if (progress.weekly_trends) {
        html += '<h4>Weekly Trends</h4>';
        for (const [trend, value] of Object.entries(progress.weekly_trends)) {
            html += `<div class="progress-item"><strong>${trend.replace('_', ' ')}:</strong> ${value}</div>`;
        }
    }
    
    if (progress.achievements && progress.achievements.length > 0) {
        html += '<h4>Achievements</h4>';
        progress.achievements.forEach(achievement => {
            html += `<div class="progress-item">🎉 ${achievement}</div>`;
        });
    }
    
    if (progress.improvement_areas && progress.improvement_areas.length > 0) {
        html += '<h4>Areas for Improvement</h4>';
        progress.improvement_areas.forEach(area => {
            html += `<div class="progress-item">📊 Focus on: ${area}</div>`;
        });
    }
    
    html += '</div>';
    container.innerHTML = html;
}

function clearFormInputs() {
    // Clear all form inputs
    document.getElementById('steps').value = '';
    document.getElementById('exercise-minutes').value = '';
    document.getElementById('calories').value = '';
    document.getElementById('food-journal').value = '';
    document.getElementById('sleep-duration').value = '';
    document.getElementById('sleep-quality').value = '';
    document.getElementById('journal-text').value = '';
}

// Load recommendations every 5 minutes
setInterval(loadRecommendations, 300000);

// Initial load when page is ready
document.addEventListener('DOMContentLoaded', function() {
    console.log('Health Coach App Loaded');
});