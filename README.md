# FastAPI Todo App

A simple task management REST API built using FastAPI, SQLAlchemy, and MySQL. This application allows users to register, log in, and manage their personal tasks securely using JWT-based authentication.

Features

User Registration: Create a new account with a username, email, and password.

User Authentication: Secure login using password hashing and JWT tokens.

Password Security: Passwords are hashed using Argon2 before storing them in the database.

Create Tasks: Authenticated users can create new tasks.

View Tasks: Retrieve tasks associated with the logged-in user.

Update Tasks: Modify existing task details.

Delete Tasks: Remove tasks from the database.

User Authorization: Users can access and manage only their own tasks.

Tech Stack

Backend: Python, FastAPI

Database: MySQL

ORM: SQLAlchemy

Authentication: JWT (JSON Web Tokens)

Password Hashing: Argon2

Environment Management: python-dotenv

Project task URL:
https://roadmap.sh/projects/todo-list-api
