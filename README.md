# Online Motor Spare Parts Trading System

A complete full-stack web-based platform for buying and selling motor spare parts using Django, featuring a modern glassmorphism UI design.

## Features

### Buyer Side
- Browse and search products
- Filter by category, price, rating
- View product details with images
- Shopping cart functionality
- Wishlist management
- Order placement and tracking
- Delivery tracking
- Reviews and ratings

### Seller Side
- Seller registration and dashboard
- Add, edit, and delete products
- Inventory management
- View seller orders
- Profile management
- Sales analytics

### Admin Side
- Admin dashboard with analytics
- Manage sellers (activate/deactivate)
- Manage products and categories
- Manage orders and payments
- Manage customer inquiries
- View platform statistics

## Tech Stack

- **Backend**: Python 3.x + Django 5.0
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Database**: SQLite (default) / PostgreSQL (recommended for production)
- **Authentication**: Django Authentication with Role-Based Access Control
- **Maps**: OpenStreetMap integration ready
- **UI Design**: Glassmorphism effects with modern automotive marketplace styling

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Setup Instructions

1. **Clone the repository**
   ```bash
   cd c:\Users\user\OneDrive\Desktop\motorspareparts
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On Unix/MacOS
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create a superuser (admin account)**
   ```bash
   python manage.py createsuperuser
   ```
   Follow the prompts to create an admin account with username, email, and password.

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Open your browser and navigate to: `http://localhost:8000`
   - Admin panel: `http://localhost:8000/admin/`
   - Seller dashboard: Register as a seller and access `/seller/dashboard/`
   - Admin dashboard: Access `/adminpanel/dashboard/` (requires admin role)

## Default Accounts

After creating a superuser, you can:
- Log in as admin to access the admin dashboard
- Register new users with different roles (buyer, seller, admin)

## Project Structure

```
motorspareparts/
├── manage.py
├── motorspareparts/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── users/              # Custom user model with roles
├── buyers/             # Buyer-side functionality
├── sellers/            # Seller dashboard
├── products/           # Product management
├── orders/             # Order system and cart
├── payments/           # Payment processing
├── inventory/          # Inventory management
├── delivery/           # Delivery tracking
├── reviews/            # Reviews and ratings
├── notifications/       # Notification system
├── dashboard/          # General dashboard
├── adminpanel/         # Admin management
├── templates/          # HTML templates
│   ├── base.html
│   ├── buyers/
│   ├── sellers/
│   ├── adminpanel/
│   ├── users/
│   ├── payments/
│   └── delivery/
├── static/             # Static files
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
└── media/              # User-uploaded media
```

## Database Models

### Users
- User (custom model with role-based access: buyer, seller, admin)

### Sellers
- Seller (business profile with location, rating, sales stats)

### Products
- Category (product categories)
- Product (product details, pricing, stock)
- ProductImage (product images)

### Orders
- Cart (shopping cart)
- CartItem (cart items)
- Order (orders)
- OrderItem (order items)

### Payments
- Payment (payment transactions with multiple methods)

### Inventory
- Inventory (stock tracking)
- InventoryLog (stock change history)

### Delivery
- Delivery (delivery tracking)
- DeliveryTracking (delivery status updates)

### Reviews
- Review (product reviews)
- ReviewHelpful (helpful votes)

### Notifications
- Notification (user notifications)

### Admin
- Inquiry (contact inquiries)
- DashboardStats (platform statistics)

## UI Features

- **Glassmorphism Design**: Modern frosted glass effects
- **Responsive Layout**: Mobile, tablet, and desktop optimized
- **Smooth Animations**: CSS transitions and animations
- **Professional Cards**: Product and category cards
- **Dashboard Layouts**: Seller and admin dashboards
- **Modern Typography**: Clean and readable fonts
- **Hover Effects**: Interactive UI elements
- **Dark/Light Mode Ready**: CSS variables for theming

## Payment Methods Supported

- M-Pesa
- Airtel Money
- Tigo Pesa
- CRDB Bank
- NMB Bank
- Cash on Delivery

## Delivery Methods

- Motorcycle (fast, small parts)
- Car (medium to large parts)
- TukTuk (bulky items)

## Security Features

- CSRF protection
- Authentication middleware
- Role verification
- Secure API endpoints
- Form validation
- XSS protection
- SQL injection protection (Django ORM)

## Production Deployment

For production deployment:

1. **Set DEBUG = False** in settings.py
2. **Configure ALLOWED_HOSTS** in settings.py
3. **Use PostgreSQL** instead of SQLite
4. **Set up a production web server** (Gunicorn + Nginx)
5. **Configure static files serving** (WhiteNoise)
6. **Set up environment variables** for sensitive data
7. **Configure email backend** for production emails
8. **Use HTTPS** with SSL certificate

## Environment Variables

Create a `.env` file in the project root:

```
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-password
```

## Demo Data

To populate the database with demo data, you can:
1. Use the Django admin panel to manually add categories, products, etc.
2. Create custom management commands for data seeding
3. Use Django fixtures for initial data

## API Endpoints

The project includes REST Framework API endpoints for:
- Products listing and details
- User authentication
- Order management

## Maps Integration

OpenStreetMap integration is ready. To enable:
1. Add Leaflet.js to your templates
2. Configure seller locations with latitude/longitude
3. Display nearby shops on the delivery page

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Commit and push
5. Create a pull request

## License

This project is for educational and commercial use.

## Support

For issues and questions, please contact the development team.

## Acknowledgments

- Django Framework
- Bootstrap 5
- Font Awesome
- OpenStreetMap
- Glassmorphism design inspiration

---

**Note**: This is a production-ready, scalable, and professionally designed online marketplace for motor spare parts with fully functional Buyer, Seller, and Admin systems.
