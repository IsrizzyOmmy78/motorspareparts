// Main JavaScript for Motor Spare Parts Trading System

// Theme Toggle Function
function toggleTheme() {
    const html = document.documentElement;
    const themeIcon = document.getElementById('themeIcon');
    const currentTheme = html.getAttribute('data-theme');
    
    if (currentTheme === 'dark') {
        html.setAttribute('data-theme', 'light');
        themeIcon.classList.remove('fa-moon');
        themeIcon.classList.add('fa-sun');
        localStorage.setItem('theme', 'light');
    } else {
        html.setAttribute('data-theme', 'dark');
        themeIcon.classList.remove('fa-sun');
        themeIcon.classList.add('fa-moon');
        localStorage.setItem('theme', 'dark');
    }
}

document.addEventListener('DOMContentLoaded', function() {
    // Load saved theme on page load
    const savedTheme = localStorage.getItem('theme') || 'dark';
    const html = document.documentElement;
    const themeIcon = document.getElementById('themeIcon');
    
    html.setAttribute('data-theme', savedTheme);
    if (savedTheme === 'dark') {
        themeIcon.classList.remove('fa-sun');
        themeIcon.classList.add('fa-moon');
    } else {
        themeIcon.classList.remove('fa-moon');
        themeIcon.classList.add('fa-sun');
    }

    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            var target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });

    // Add to cart animation
    document.querySelectorAll('.btn-cart-add').forEach(button => {
        button.addEventListener('click', function(e) {
            if (this.dataset.productId) {
                e.preventDefault();
                var cartBadge = document.querySelector('.navbar .badge');
                var currentCount = parseInt(cartBadge.textContent) || 0;
                cartBadge.textContent = currentCount + 1;
                cartBadge.classList.add('animate__animated', 'animate__bounceIn');
                setTimeout(() => {
                    cartBadge.classList.remove('animate__animated', 'animate__bounceIn');
                }, 1000);
            }
        });
    });

    // Product image gallery
    document.querySelectorAll('.product-gallery img').forEach(img => {
        img.addEventListener('click', function() {
            var mainImage = document.querySelector('.product-main-image');
            if (mainImage) {
                mainImage.src = this.src;
            }
        });
    });

    // Search functionality
    var searchInput = document.querySelector('.search-input');
    if (searchInput) {
        searchInput.addEventListener('keyup', function(e) {
            if (e.key === 'Enter') {
                this.closest('form').submit();
            }
        });
    }

    // Quantity selector
    document.querySelectorAll('.quantity-selector').forEach(selector => {
        var minusBtn = selector.querySelector('.minus');
        var plusBtn = selector.querySelector('.plus');
        var input = selector.querySelector('input');

        if (minusBtn && plusBtn && input) {
            minusBtn.addEventListener('click', function() {
                var currentValue = parseInt(input.value) || 1;
                if (currentValue > 1) {
                    input.value = currentValue - 1;
                }
            });

            plusBtn.addEventListener('click', function() {
                var currentValue = parseInt(input.value) || 1;
                var maxValue = parseInt(input.max) || 100;
                if (currentValue < maxValue) {
                    input.value = currentValue + 1;
                }
            });
        }
    });

    // Form validation
    var forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            var requiredFields = form.querySelectorAll('[required]');
            var isValid = true;
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    isValid = false;
                    field.classList.add('is-invalid');
                } else {
                    field.classList.remove('is-invalid');
                }
            });
            if (!isValid) {
                e.preventDefault();
            }
        });
    });

    // Loading spinner for forms
    forms.forEach(form => {
        form.addEventListener('submit', function() {
            var submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Loading...';
            }
        });
    });

    // Confirm delete actions
    document.querySelectorAll('.delete-btn').forEach(button => {
        button.addEventListener('click', function(e) {
            if (!confirm('Are you sure you want to delete this item?')) {
                e.preventDefault();
            }
        });
    });

    // Dynamic price calculation
    var quantityInputs = document.querySelectorAll('.quantity-calc');
    quantityInputs.forEach(input => {
        input.addEventListener('change', function() {
            var price = parseFloat(this.dataset.price) || 0;
            var quantity = parseInt(this.value) || 1;
            var totalElement = document.querySelector(this.dataset.totalTarget);
            if (totalElement) {
                totalElement.textContent = 'Tsh ' + (price * quantity).toFixed(2);
            }
        });
    });

    // Tab functionality
    document.querySelectorAll('.nav-tabs .nav-link').forEach(tab => {
        tab.addEventListener('click', function(e) {
            e.preventDefault();
            var targetId = this.getAttribute('href');
            var targetPane = document.querySelector(targetId);
            if (targetPane) {
                document.querySelectorAll('.tab-pane').forEach(pane => {
                    pane.classList.remove('active', 'show');
                });
                document.querySelectorAll('.nav-tabs .nav-link').forEach(t => {
                    t.classList.remove('active');
                });
                targetPane.classList.add('active', 'show');
                this.classList.add('active');
            }
        });
    });

    // Back to top button
    var backToTopBtn = document.querySelector('.back-to-top');
    if (backToTopBtn) {
        window.addEventListener('scroll', function() {
            if (window.pageYOffset > 300) {
                backToTopBtn.style.display = 'block';
            } else {
                backToTopBtn.style.display = 'none';
            }
        });

        backToTopBtn.addEventListener('click', function() {
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
    }

    // Image preview for file uploads
    document.querySelectorAll('input[type="file"]').forEach(input => {
        input.addEventListener('change', function(e) {
            if (this.files && this.files[0]) {
                var reader = new FileReader();
                reader.onload = function(e) {
                    var preview = document.querySelector(input.dataset.preview);
                    if (preview) {
                        preview.src = e.target.result;
                    }
                };
                reader.readAsDataURL(this.files[0]);
            }
        });
    });

    // Rating stars interaction
    document.querySelectorAll('.rating-stars .star').forEach(star => {
        star.addEventListener('click', function() {
            var rating = this.dataset.rating;
            var container = this.closest('.rating-stars');
            container.querySelectorAll('.star').forEach((s, index) => {
                if (index < rating) {
                    s.classList.add('active');
                } else {
                    s.classList.remove('active');
                }
            });
            var ratingInput = container.querySelector('input[type="hidden"]');
            if (ratingInput) {
                ratingInput.value = rating;
            }
        });
    });

    // Wishlist toggle
    document.querySelectorAll('.wishlist-btn').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            this.classList.toggle('active');
            var icon = this.querySelector('i');
            if (this.classList.contains('active')) {
                icon.classList.remove('far');
                icon.classList.add('fas');
            } else {
                icon.classList.remove('fas');
                icon.classList.add('far');
            }
        });
    });

    // Sidebar toggle for mobile
    var sidebarToggle = document.querySelector('.sidebar-toggle');
    var sidebar = document.querySelector('.dashboard-sidebar');
    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.toggle('show');
        });
    }

    // Date picker initialization
    var datePickers = document.querySelectorAll('.date-picker');
    datePickers.forEach(picker => {
        new Datepicker(picker, {
            format: 'yyyy-mm-dd',
            autoclose: true
        });
    });

    // Select2 initialization for enhanced selects
    var enhancedSelects = document.querySelectorAll('.enhanced-select');
    enhancedSelects.forEach(select => {
        $(select).select2({
            theme: 'bootstrap-5'
        });
    });

    // Chart initialization (if Chart.js is available)
    if (typeof Chart !== 'undefined') {
        var chartCanvases = document.querySelectorAll('.chart-canvas');
        chartCanvases.forEach(canvas => {
            var ctx = canvas.getContext('2d');
            var chartType = canvas.dataset.chartType || 'line';
            var chartData = JSON.parse(canvas.dataset.chartData || '{}');
            new Chart(ctx, {
                type: chartType,
                data: chartData,
                options: {
                    responsive: true,
                    maintainAspectRatio: false
                }
            });
        });
    }

    // Map initialization (if Leaflet is available)
    if (typeof L !== 'undefined') {
        var mapContainers = document.querySelectorAll('.map-container');
        mapContainers.forEach(container => {
            var lat = parseFloat(container.dataset.lat) || -6.7924;
            var lng = parseFloat(container.dataset.lng) || 39.2083;
            var map = L.map(container).setView([lat, lng], 13);
            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '© OpenStreetMap contributors'
            }).addTo(map);
            L.marker([lat, lng]).addTo(map);
        });
    }
});

// Utility functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function formatCurrency(amount) {
    return 'Tsh ' + parseFloat(amount).toFixed(2);
}

function formatDate(date) {
    return new Date(date).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

function showNotification(message, type = 'success') {
    var notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show glassmorphism-card`;
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    var container = document.querySelector('.notification-container');
    if (container) {
        container.appendChild(notification);
        setTimeout(() => {
            notification.remove();
        }, 5000);
    }
}

// Export functions for use in other scripts
window.MotorParts = {
    debounce: debounce,
    formatCurrency: formatCurrency,
    formatDate: formatDate,
    showNotification: showNotification
};
