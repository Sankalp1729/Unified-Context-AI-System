
    // Function to load dashboard stats
    function loadDashboardStats() {
        // Update total messages count
        fetch('/api/platform_stats')
            .then(response => response.json())
            .then(data => {
                let totalCount = 0;
                Object.values(data).forEach(count => {
                    totalCount += count;
                });
                document.getElementById('totalMessages').textContent = totalCount;
            });
            
        // Update feedback stats
        fetch('/api/feedback_stats')
            .then(response => response.json())
            .then(data => {
                document.getElementById('totalFeedback').textContent = data.count;
                document.getElementById('positiveFeedback').textContent = Math.round(data.count * 0.8);
                
                // Update rating circle
                const ratingValue = data.average_rating || 0;
                const ratingPercentage = (ratingValue / 5) * 100;
                document.querySelector('.rating-inner').textContent = ratingValue.toFixed(1);
            });
            
        // Set sample values for other stats
        document.getElementById('totalResponses').textContent = '25';
        document.getElementById('avgIntentScore').textContent = '0.78';
        document.getElementById('totalVisualTags').textContent = '24';
    }
    
    // Call the function when the page loads
    document.addEventListener('DOMContentLoaded', loadDashboardStats);
    