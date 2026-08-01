# Seller Login & Redirect Flow - Test Guide

## Seller Login Flow Verification

### Test Case 1: Seller Registration → Dashboard Access
**Scenario**: New seller registers through general registration and logs in

**Steps**:
1. Go to http://127.0.0.1:8000/users/register/
2. Fill form:
   - Username: `seller_john`
   - Email: `seller_john@motorparts.com`
   - Password: `SecurePass123`
   - Phone: `+255-789-123456`
   - Role: **Seller** ✅
3. Click Register
4. **Expected**: Redirected to http://127.0.0.1:8000/seller/register/ (to complete profile)
5. Fill seller form:
   - Full Name: `John Doe`
   - Email: seller_john@motorparts.com
   - Phone: +255-789-123456
   - Business Name: `John's Motor Parts`
   - Business Description: `Quality motor spare parts`
   - Shop Address: `123 Market Street`
   - Shop City: `Dar es Salaam`
   - Shop Country: `Tanzania`
6. Click Submit
7. **Expected**: Redirected to http://127.0.0.1:8000/seller/dashboard/ ✅

**What Happens Internally**:
- User account created with role='seller'
- Default seller profile automatically created in `/users/register/`
- Seller profile information updated in `/seller/register/`
- Session maintained throughout

---

### Test Case 2: Direct Seller Registration → Dashboard
**Scenario**: New seller registers directly via seller registration page

**Steps**:
1. Go to http://127.0.0.1:8000/seller/register/
2. Fill seller registration form
3. Click Register
4. **Expected**: Redirected to http://127.0.0.1:8000/seller/dashboard/ ✅

---

### Test Case 3: Seller Login from Dashboard
**Scenario**: Registered seller logs out and logs back in

**Steps**:
1. Seller logs out from dashboard
2. Go to http://127.0.0.1:8000/users/login/
3. Enter credentials:
   - Username/Email: `seller_john` or `seller_john@motorparts.com`
   - Password: `SecurePass123`
4. Click Login
5. **Expected Behavior**:
   - Messages shown:
     - "Welcome back, John! You are now in seller mode." ✅
     - (Optional) "Your seller account is pending verification. You can still manage your products." ⚠️
   - **Redirected to**: http://127.0.0.1:8000/seller/dashboard/ ✅

---

### Test Case 4: Seller with Unverified Account
**Scenario**: Seller hasn't been verified by admin yet

**Expected Behavior**:
- ✅ Can still login
- ✅ Can access dashboard
- ✅ Can add/manage products
- ⚠️ Warning message: "Your seller account is pending verification. You can still manage your products."
- ❌ (Future) Cannot publish products until verified

---

### Test Case 5: Deactivated Seller
**Scenario**: Admin deactivates seller account

**Expected Behavior**:
1. Seller tries to login
2. System detects `is_active = False`
3. **Error message**: "Your seller account has been deactivated. Please contact support."
4. Seller is logged out
5. Redirected to login page
6. ❌ Cannot access dashboard

**How to Test**:
```bash
python manage.py shell
>>> from sellers.models import Seller
>>> seller = Seller.objects.get(user__username='seller_john')
>>> seller.is_active = False
>>> seller.save()
>>> exit()
```

---

### Test Case 6: Missing Seller Profile
**Scenario**: Seller account exists but profile is missing (data corruption edge case)

**Expected Behavior**:
1. Seller tries to login
2. System cannot find seller profile
3. **Info message**: "Please complete your seller profile to access the dashboard."
4. Redirected to http://127.0.0.1:8000/seller/register/ (to create profile)

---

### Test Case 7: Buyer Cannot Access Seller Dashboard
**Scenario**: Buyer tries to access seller dashboard directly

**Steps**:
1. Login as buyer
2. Go to http://127.0.0.1:8000/seller/dashboard/ directly
3. **Expected**:
   - Error message: "Access denied. Seller account required."
   - Redirected to home page ❌

---

### Test Case 8: Non-Seller User Registration
**Scenario**: User registers as buyer

**Steps**:
1. Go to http://127.0.0.1:8000/users/register/
2. Select Role: **Buyer**
3. Register
4. **Expected**: Redirected to http://127.0.0.1:8000/ (Home page) ✅

---

## Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│         SELLER REGISTRATION FLOW                            │
└─────────────────────────────────────────────────────────────┘

                    START
                      │
                      ▼
        ┌─────────────────────────┐
        │ User Registration Page  │
        │ /users/register/        │
        └─────────────────────────┘
                      │
         ┌────────────┴────────────┐
         │                         │
    Role: Buyer?            Role: Seller?
         │                         │
         ▼                         ▼
    ✅ Redirect      Redirect to Complete
    Home (/)         Seller Profile
                     /seller/register/
                            │
                            ▼
                  ┌──────────────────────┐
                  │ Seller Registration  │
                  │ Form Submission      │
                  └──────────────────────┘
                            │
                            ▼
                  Create/Update Seller
                  Profile in Database
                            │
                            ▼
        ┌────────────────────────────────┐
        │ ✅ SELLER DASHBOARD            │
        │ /seller/dashboard/             │
        └────────────────────────────────┘
              ▲                    │
              │                    │ (Continue
              │                    │  selling)
              │                    ▼
              │         ┌──────────────────┐
              │         │ Add/Edit Products│
              │         │ View Orders      │
              │         │ Manage Inventory │
              │         └──────────────────┘
              │
         (Next Login)
              │
        /users/login/
              │
              ▼
        Authenticate Seller
        Check Seller Profile
        Check Seller Status
              │
         ┌────┴─────────┐
         │              │
    Active?        Verified?
    (YES)          (Shows Warning)
         │              │
         └──────┬───────┘
                ▼
        ✅ REDIRECT TO DASHBOARD
```

---

## Database Queries to Verify Setup

```bash
python manage.py shell

# Check seller user exists
from users.models import User
seller_user = User.objects.get(username='seller_john')
print(f"User: {seller_user}")
print(f"Role: {seller_user.role}")
print(f"Is Seller: {seller_user.is_seller}")

# Check seller profile exists
seller = seller_user.seller_profile
print(f"Seller: {seller}")
print(f"Business: {seller.business_name}")
print(f"Active: {seller.is_active}")
print(f"Verified: {seller.is_verified}")

# Check related products
from products.models import Product
products = Product.objects.filter(seller=seller)
print(f"Products: {products.count()}")

exit()
```

---

## Key Features Implemented

✅ **Automatic Seller Profile Creation**
   - When seller registers through general registration
   - Default profile created with placeholder data
   - User can update details at `/seller/register/`

✅ **Seller Status Checks**
   - Active/Inactive status checked on login
   - Verification status shown as warning
   - Deactivated sellers cannot access dashboard

✅ **Proper Redirects**
   - Buyers → Home page
   - Sellers → Seller Dashboard
   - Admins → Admin Dashboard
   - Missing profiles → Seller Register page

✅ **Clear Messages**
   - Success: "Welcome back, {name}! You are now in seller mode."
   - Warning: "Your seller account is pending verification..."
   - Error: "Your seller account has been deactivated..."
   - Info: "Please complete your seller profile..."

✅ **Session Management**
   - Sellers remain logged in after profile completion
   - Proper logout on deactivation
   - Session maintained across redirects

---

## Troubleshooting

### Issue: Seller redirected to register page instead of dashboard
**Cause**: Seller profile doesn't exist
**Solution**: 
1. Check database: `Seller.objects.get(user__username='seller_john')`
2. If missing, go to `/seller/register/` to create
3. Or manually create in shell

### Issue: Seller cannot access dashboard
**Cause 1**: `is_active = False`
**Solution**: `seller.is_active = True; seller.save()`

**Cause 2**: `is_seller` property returns False
**Solution**: Check `user.role == 'seller'` in database

### Issue: Wrong redirect after login
**Cause**: Role is not set correctly in database
**Solution**: `user.role = 'seller'; user.save()`

---

## Security Notes

✅ Sellers cannot access admin dashboard
✅ Admins cannot accidentally login as sellers
✅ Separate login endpoints for admins
✅ Session validation on each protected page
✅ Deactivation immediately prevents access
✅ Profile existence check before dashboard access
