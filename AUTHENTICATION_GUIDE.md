# Authentication Flow Documentation

## Overview
This Motor Spare Parts Trading System has three user roles:
1. **Buyer** - Can browse, search, and purchase products
2. **Seller** - Can manage products and view sales
3. **Admin** - Can manage all users, products, orders, and payments

## Registration & Login Flows

### 1. Buyer Registration
- **URL**: `/users/register/`
- **Flow**: 
  1. User clicks "Register" in navbar
  2. Fills registration form (username, email, password, phone number)
  3. Selects role as "Buyer"
  4. After registration, automatically logged in and redirected to Home page
  5. Can access cart, wishlist, and product catalog

### 2. Seller Registration
**Option A: Direct Seller Registration**
- **URL**: `/seller/register/`
- **Flow**:
  1. User clicks "Sell Parts" button in navbar
  2. Fills seller-specific form (full name, email, business details, etc.)
  3. Account automatically created with seller role
  4. Seller profile created automatically
  5. Redirected to Seller Dashboard
  6. Can now add products and manage inventory

**Option B: Buyer to Seller Conversion**
- Buyer registers as buyer through general registration
- Navigates to `/seller/register/`
- Completes seller profile information
- System links seller profile to existing user account
- Redirected to Seller Dashboard

### 3. Admin Login
- **URL**: `/users/admin/login/`
- **Flow**:
  1. User goes to Admin Login page (separate from regular login)
  2. Enters admin username/email and password
  3. System validates admin role
  4. Redirected to Admin Dashboard
  5. Can manage all platform aspects

**Note**: Only existing admins or database administrators can create new admin users using:
```bash
python manage.py create_admin <username> <email> --password <password>
```

### 4. Regular Login (Buyer/Seller)
- **URL**: `/users/login/`
- **Flow**:
  1. User enters username/email and password
  2. System validates credentials
  3. If buyer → redirect to Home page
  4. If seller → redirect to Seller Dashboard
  5. If no seller profile exists → redirect to complete seller profile

## Key Features Implemented

### Security
✅ Admin role removed from self-registration
✅ Separate admin login endpoint
✅ Role-based access control
✅ Email validation to prevent duplicates
✅ Password confirmation on registration

### User Experience
✅ "Remember me" checkbox (for future implementation)
✅ Password toggle visibility
✅ Social login buttons (UI ready for future implementation)
✅ Forgot password link
✅ Clear error messages
✅ Success notifications

### Seller Features
✅ Automatic seller dashboard creation
✅ Product management (add, edit, delete)
✅ Seller profile management
✅ Business verification status
✅ Sales tracking

### Admin Features
✅ Admin-only dashboard
✅ Seller management and verification
✅ Product approval and management
✅ Order management
✅ Payment verification
✅ User management

## Troubleshooting

### "Access denied. Admin account required"
- User is not admin, trying to access admin page
- Use admin login at `/users/admin/login/`

### "Seller account required" 
- User is buyer, trying to access seller page
- Navigate to `/seller/register/` to create seller profile

### "User account is not properly configured"
- Database issue with user role
- Contact admin to investigate database

### "Invalid username or password"
- Incorrect credentials provided
- Try using email instead of username
- Use "Forgot Password" to reset

## Creating Admin Users

To create an admin user from the command line:

```bash
# Interactive mode (will prompt for password)
python manage.py create_admin john admin@motorparts.com

# With password in command (less secure)
python manage.py create_admin john admin@motorparts.com --password admin123secure
```

## Database Models

### User Model (users/models.py)
- Extends Django's AbstractUser
- Roles: buyer, seller, admin
- Fields: username, email, phone_number, address, profile_image, etc.

### Seller Model (sellers/models.py)
- One-to-One relationship with User
- Stores: business_name, business_license, tax_id, location, rating
- Tracked: total_sales, is_verified

## URLs Reference

### Public URLs
- `/` - Home page
- `/users/register/` - User registration
- `/users/login/` - Buyer/Seller login
- `/users/admin/login/` - Admin login
- `/seller/register/` - Seller registration

### Authenticated URLs
- `/seller/dashboard/` - Seller dashboard
- `/adminpanel/dashboard/` - Admin dashboard
- `/users/profile/` - User profile
- `/users/logout/` - Logout

## Next Steps

1. **Email Verification**: Implement email confirmation on registration
2. **Social Login**: Integrate Facebook/Google OAuth
3. **Two-Factor Authentication**: Add 2FA for admin accounts
4. **Seller Verification**: Implement verification workflow
5. **Password Reset Email**: Implement email-based password reset
