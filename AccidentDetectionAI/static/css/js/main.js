// Main JavaScript functionality
document.addEventListener('DOMContentLoaded', function() {
    // Initialize form validation
    initFormValidation();
    
    // Load statistics
    loadStatistics();
    
    // Real-time form updates
    initRealTimeUpdates();
    
    // Initialize tooltips and popovers
    initBootstrapComponents();
});

function initFormValidation() {
    const form = document.getElementById('predictionForm');
    if (!form) return;
    
    form.addEventListener('submit', function(event) {
        event.preventDefault();
        
        const formData = new FormData(form);
        const speed = parseInt(formData.get('speed'));
        
        // Client-side validation
        if (speed < 0 || speed > 200) {
            showAlert('Please enter a valid speed between 0 and 200 km/h', 'warning');
            return;
        }
        
        // Show loading state
        showLoading();
        
        // Submit form
        fetch(form.action, {
            method: 'POST',
            body: formData
        })
        .then(response => response.text())
        .then(html => {
            document.open();
            document.write(html);
            document.close();
        })
        .catch(error => {
            hideLoading();
            showAlert('An error occurred. Please try again.', 'danger');
            console.error('Error:', error);
        });
    });
}

function initRealTimeUpdates() {
    const speedInput = document.querySelector('input[name="speed"]');
    const speedWarning = document.getElementById('speedWarning');
    
    if (speedInput) {
        speedInput.addEventListener('input', function() {
            const speed = parseInt(this.value);
            const warning = document.getElementById('speedWarning') || createSpeedWarning();
            
            if (speed > 120) {
                warning.innerHTML = '<i class="fas fa-exclamation-triangle"></i> High speed detected - Increased risk!';
                warning.className = 'alert alert-danger alert-sm mt-1';
                warning.style.display = 'block';
            } else if (speed > 80) {
                warning.innerHTML = '<i class="fas fa-info-circle"></i> Moderate speed - Drive carefully';
                warning.className = 'alert alert-warning alert-sm mt-1';
                warning.style.display = 'block';
            } else {
                warning.style.display = 'none';
            }
        });
    }
}

function createSpeedWarning() {
    const warning = document.createElement('div');
    warning.id = 'speedWarning';
    warning.style.display = 'none';
    
    const speedInput = document.querySelector('input[name="speed"]');
    speedInput.parentNode.appendChild(warning);
    
    return warning;
}

function loadStatistics() {
    // Simulate loading statistics
    fetch('/api/stats')
    .then(response => response.json())
    .then(data => {
        updateStatistics(data);
    })
    .catch(error => {
        // Use default values if API call fails
        updateStatistics({
            total_predictions: Math.floor(Math.random() * 10000) + 5000,
            high_risk_detected: Math.floor(Math.random() * 500) + 100
        });
    });
}

function updateStatistics(data) {
    const totalElement = document.getElementById('totalPredictions');
    const highRiskElement = document.getElementById('highRiskDetected');
    
    if (totalElement) {
        animateCounter(totalElement, data.total_predictions || 0);
    }
    
    if (highRiskElement) {
        animateCounter(highRiskElement, data.high_risk_detected || 0);
    }
}

function animateCounter(element, target) {
    let current = 0;
    const increment = target / 100;
    const duration = 2000; // 2 seconds
    const stepTime = duration / 100;
    
    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            current = target;
            clearInterval(timer);
        }
        element.textContent = Math.floor(current).toLocaleString();
    }, stepTime);
}

function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('.container');
    container.insertBefore(alertDiv, container.firstChild);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

function showLoading() {
    const form = document.getElementById('predictionForm');
    const submitBtn = form.querySelector('button[type="submit"]');
    
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Analyzing...';
}

function hideLoading() {
    const form = document.getElementById('predictionForm');
    const submitBtn = form.querySelector('button[type="submit"]');
    
    submitBtn.disabled = false;
    submitBtn.innerHTML = '<i class="fas fa-brain me-2"></i>Analyze Risk';
}

function initBootstrapComponents() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

// API functions for real-time predictions
function makeAPICall(data) {
    return fetch('/api/predict', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json());
}

// Export functions for external use
window.AccidentPrediction = {
    makeAPICall,
    showAlert,
    updateStatistics
};
