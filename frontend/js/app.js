// Authentication helper
async function checkAuth() {
    try {
        const response = await fetch('/api/auth/check-session', {
            credentials: 'include'
        });
        
        const data = await response.json();
        
        if (!data.logged_in) {
            // Redirect to login if not authenticated
            window.location.href = '../pages/login.html';
        }
    } catch (error) {
        console.error('Auth check failed:', error);
        window.location.href = '../pages/login.html';
    }
}

// Global logout function
async function logout() {
    try {
        await fetch('/api/auth/logout', {
            method: 'POST',
            credentials: 'include'
        });
        window.location.href = '../index.html';
    } catch (error) {
        console.error('Logout failed:', error);
    }
}

// Utility functions
function showMessage(elementId, message, type = 'success') {
    const element = document.getElementById(elementId);
    if (element) {
        element.textContent = message;
        element.className = `message ${type}`;
        element.style.display = 'block';
        
        setTimeout(() => {
            element.style.display = 'none';
        }, 5000);
    }
}

function formatDate(dateString) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(dateString).toLocaleDateString(undefined, options);
}

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { checkAuth, logout, showMessage, formatDate };
}
