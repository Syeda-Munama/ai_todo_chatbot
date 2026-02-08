---
name: backend-api-development
description: Design backend systems by generating routes, handling requests and responses, and connecting to databases.
---

# Backend API Development

## Instructions

1. **Route generation**
   - Define RESTful routes (GET, POST, PUT, DELETE)
   - Organize routes by resource
   - Use clear and consistent naming

2. **Request & response handling**
   - Validate incoming request data
   - Handle query params, route params, and request body
   - Send proper HTTP status codes and structured JSON responses

3. **Database integration**
   - Connect to database (SQL or NoSQL)
   - Perform CRUD operations
   - Handle connection errors and edge cases

## Best Practices
- Follow REST API standards
- Use async/await for asynchronous operations
- Implement proper error handling and middleware
- Keep controllers, routes, and services separated
- Secure APIs with authentication and validation

## Example Structure
```js
// routes/user.routes.js
import express from "express";
import { getUsers, createUser } from "../controllers/user.controller.js";

const router = express.Router();

router.get("/users", getUsers);
router.post("/users", createUser);

export default router;
