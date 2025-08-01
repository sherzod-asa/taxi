// Main JavaScript functionality
document.addEventListener('DOMContentLoaded', function() {
    // Smooth scrolling for navigation
    window.scrollToCalculator = function() {
        document.getElementById('calculator').scrollIntoView({ 
            behavior: 'smooth' 
        });
    };

    // Floating contact button functionality
    const contactToggle = document.getElementById('contactToggle');
    const contactOptions = document.getElementById('contactOptions');
    let contactOpen = false;

    if (contactToggle && contactOptions) {
        contactToggle.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            contactOpen = !contactOpen;
            
            if (contactOpen) {
                contactOptions.classList.add('active');
                contactToggle.innerHTML = '<i class="fas fa-times"></i>';
            } else {
                contactOptions.classList.remove('active');
                contactToggle.innerHTML = '<i class="fas fa-phone"></i>';
            }
        });

        // Close contact options when clicking outside
        document.addEventListener('click', function(event) {
            if (!contactToggle.contains(event.target) && !contactOptions.contains(event.target)) {
                contactOpen = false;
                contactOptions.classList.remove('active');
                contactToggle.innerHTML = '<i class="fas fa-phone"></i>';
            }
        });
    }

    // Add loading animation to hero section
    const heroSection = document.querySelector('.hero-section');
    if (heroSection) {
        heroSection.style.opacity = '0';
        setTimeout(() => {
            heroSection.style.transition = 'opacity 1s ease-in-out';
            heroSection.style.opacity = '1';
        }, 100);
    }

    // Add scroll-based animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
            }
        });
    }, observerOptions);

    // Observe car cards for animation
    const carCards = document.querySelectorAll('.car-card');
    carCards.forEach(card => {
        observer.observe(card);
    });

    // Add hover effects to buttons
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(button => {
        button.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-2px)';
        });
        
        button.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });

    // Error handling for images
    const images = document.querySelectorAll('img');
    images.forEach(img => {
        img.addEventListener('error', function() {
            this.style.display = 'none';
        });
    });

    // Add keyboard navigation support
    document.addEventListener('keydown', function(event) {
        if (event.key === 'Escape' && contactOpen) {
            contactOpen = false;
            contactOptions.classList.remove('active');
            contactToggle.innerHTML = '<i class="fas fa-phone"></i>';
        }
    });

    // Performance optimization: lazy loading for non-critical elements
    const lazyElements = document.querySelectorAll('[data-lazy]');
    const lazyObserver = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const element = entry.target;
                element.classList.add('loaded');
                lazyObserver.unobserve(element);
            }
        });
    });

    lazyElements.forEach(element => {
        lazyObserver.observe(element);
    });

    console.log('🚗 Междугородние Такси - приложение загружено успешно');
});

// Utility functions
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} notification`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'error' ? 'exclamation-triangle' : 'info-circle'} me-2"></i>
        ${message}
    `;
    
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 1060;
        min-width: 300px;
        animation: slideInRight 0.5s ease-out;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.5s ease-in';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 500);
    }, 5000);
}

// Add notification animations to CSS
const notificationStyles = document.createElement('style');
notificationStyles.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(notificationStyles);
