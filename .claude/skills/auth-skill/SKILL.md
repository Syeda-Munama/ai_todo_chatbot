---
name: auth-skill
description: Implement secure authentication systems including signup, signin, password hashing, JWT tokens, and Better Auth integration.
---

# Authentication Skill

## Instructions

1. **User Authentication Flow**
   - User signup with email/username and password
   - User signin with credential validation
   - Proper error handling (invalid credentials, user not found)

2. **Password Security**
   - Hash passwords using bcrypt or argon2
   - Never store plain-text passwords
   - Use appropriate salt rounds

3. **Token Management**
   - Generate JWT access tokens on login
   - Include user ID and role in token payload
   - Set token expiration and refresh strategy

4. **Authorization**
   - Protect routes using middleware/guards
   - Verify JWT on every protected request
   - Role-based access control (optional)

5. **Better Auth Integration**
   - Configure Better Auth provider
   - Handle session management
   - Support social login if required
   - Sync user data with database

## Best Practices
- Validate inputs on both client and server
- Use HTTPS only for auth routes
- Store JWT securely (httpOnly cookies preferred)
- Implement logout and token invalidation
- Follow least-privilege principle

## Example Structure
```js
// Signup
app.post("/signup", async (req, res) => {
  const hashedPassword = await bcrypt.hash(req.body.password, 10);
  // save user
});

// Signin
app.post("/signin", async (req, res) => {
  const isValid = await bcrypt.compare(password, user.password);
  const token = jwt.sign({ userId: user.id }, process.env.JWT_SECRET, {
    expiresIn: "1h",
  });
  res.json({ token });
});

// Protected Route
app.get("/dashboard", authMiddleware, (req, res) => {
  res.send("Welcome to dashboard");
});
