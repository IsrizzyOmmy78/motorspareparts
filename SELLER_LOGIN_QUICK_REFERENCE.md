# Seller Login & Dashboard Quick Reference

## 🚀 Quick Start for Sellers

### Step 1: Register as Seller
**Option A: Direct Seller Registration**
1. Click "Sell Parts" in navbar
2. Fill your business information
3. Submit form
4. **Automatically redirected to Dashboard** ✅

**Option B: General Registration then Seller Profile**
1. Go to Register page
2. Select "Seller" as role
3. Complete registration
4. Redirected to "Complete Seller Profile"
5. Fill business details
6. Submit
7. **Automatically redirected to Dashboard** ✅

### Step 2: Login as Seller
1. Click "Login" dropdown in navbar
2. Select "Buyer/Seller Login"
3. Enter username/email and password
4. Click "Login"
5. **System checks your account status**
6. **Automatically redirected to Seller Dashboard** ✅

---

## 📊 Seller Dashboard Access

### What You Can Do on Dashboard:
- ✅ View total products
- ✅ View total orders
- ✅ Track total sales
- ✅ View recent products
- ✅ Add new products
- ✅ Edit existing products
- ✅ Delete products
- ✅ View orders
- ✅ Manage inventory

### Dashboard URL
```
http://127.0.0.1:8000/seller/dashboard/
```

---

## 🔑 Login Flow

```
Seller goes to /users/login/
         ↓
   Enter credentials
         ↓
   System authenticates user
         ↓
   System checks if user role = "seller"
         ↓
   System checks if seller profile exists
         ↓
   System checks if seller account is active
         ↓
   ✅ Display success message
   ✅ Redirect to /seller/dashboard/
```

---

## ⚠️ Account Status Messages

### ✅ Success Message
```
"Welcome back, {YourName}! You are now in seller mode."
→ Redirected to Seller Dashboard
```

### ⚠️ Warning Message (Still Can Access Dashboard)
```
"Your seller account is pending verification. 
You can still manage your products."
→ Still redirected to Dashboard
→ Admin will verify your account soon
```

### ❌ Error Message (Cannot Access)
```
"Your seller account has been deactivated. 
Please contact support."
→ Logged out automatically
→ Redirected to Login page
```

---

## 🔐 Account Status Explained

| Status | Active | Verified | Can Login | Can Sell |
|--------|--------|----------|-----------|----------|
| New Seller | ✅ | ⏳ Pending | ✅ Yes | ✅ Yes* |
| Verified Seller | ✅ | ✅ | ✅ Yes | ✅ Yes |
| Deactivated | ❌ | - | ❌ No | ❌ No |

*Can add products but may not be visible to buyers until verified

---

## 📝 Important URLs

| Page | URL | What For |
|------|-----|----------|
| Seller Registration | `/seller/register/` | Register/Complete Profile |
| Seller Dashboard | `/seller/dashboard/` | Main seller hub |
| Seller Profile | `/seller/profile/` | Update business info |
| Add Product | `/seller/add-product/` | List new product |
| My Products | `/seller/products/` | Manage products |
| Edit Product | `/seller/edit-product/<id>/` | Edit product details |

---

## ❓ Frequently Asked Questions

### Q: I registered but can't access the dashboard
**A**: You need to complete your seller profile first
- Go to `/seller/register/`
- Fill in your business information
- Submit the form
- Dashboard will open automatically

### Q: I keep getting redirected to the register page
**A**: Your seller profile might be missing
- Make sure you filled the complete form at `/seller/register/`
- Check your email is correct
- Try logging out and logging back in

### Q: Do I need admin approval to sell?
**A**: No, but your account needs verification
- You can add products immediately after registration
- Admin verification happens in background
- Your products will be visible to buyers

### Q: What if my account is deactivated?
**A**: Contact support
- Your account may have been deactivated by admin
- You cannot login when deactivated
- Email: admin@motorparts.com

### Q: Can I change my seller role to buyer?
**A**: Not yet
- You can create a separate buyer account
- Or contact admin to change your role

### Q: I forgot my password
**A**: Use password reset
1. Go to `/users/login/`
2. Click "Forgot Password?"
3. Enter your email
4. Check email for reset link
5. Create new password

---

## 🎯 Seller Account Lifecycle

```
1. REGISTRATION
   └─→ User creates account with role="seller"
   └─→ Basic seller profile created auto
   └─→ Redirected to complete profile

2. PROFILE SETUP
   └─→ Seller fills business details
   └─→ Profile updated in database
   └─→ Redirected to Dashboard

3. FIRST LOGIN
   └─→ Seller login at /users/login/
   └─→ System verifies account status
   └─→ Redirected to Dashboard
   └─→ "Pending verification" warning shown

4. OPERATION
   └─→ Seller adds products
   └─→ Seller manages orders
   └─→ Admin verifies account
   └─→ Seller starts selling

5. ONGOING
   └─→ Seller updates products
   └─→ Seller receives orders
   └─→ Seller ships items
   └─→ Business grows
```

---

## 🛠️ Troubleshooting Checklist

- [ ] I can register a seller account
- [ ] After registration, I'm asked to complete my profile
- [ ] I can submit the seller profile form
- [ ] After profile submission, I'm on the dashboard
- [ ] I can logout from the dashboard
- [ ] I can login again with my credentials
- [ ] After login, I see the success message
- [ ] I'm automatically on the seller dashboard
- [ ] I can see my sales statistics
- [ ] I can add products to my profile

If all checks pass ✅, your seller login flow is working perfectly!

---

## 📞 Support

For issues:
1. Check the troubleshooting guide above
2. Review the test guide at: `/SELLER_LOGIN_TEST_GUIDE.md`
3. Contact admin at: admin@motorparts.com
4. Check browser console for errors (F12)

---

## 🎓 Developer Info

**Backend Changes Made**:
- ✅ Automatic seller profile creation on registration
- ✅ Enhanced login redirect logic for sellers
- ✅ Seller status checks (active/inactive)
- ✅ Seller verification status tracking
- ✅ Improved error messages
- ✅ Session management

**Files Modified**:
- `users/views.py` - Login & registration logic
- `sellers/views.py` - Seller dashboard & profile
- `users/urls.py` - Added admin login endpoint
- `templates/users/admin_login.html` - New admin login page
- `templates/base.html` - Navigation updates

**No Breaking Changes** ✅
- Existing seller accounts still work
- All migrations backward compatible
- No database migration required

---

Last Updated: 2026-07-02
Version: 1.0
