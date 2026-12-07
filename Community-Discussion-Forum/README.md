# Community Discussion Forum with Real-Time Chat

A web-based community discussion platform built using Python Flask, SQLite, and Flask-SocketIO. The application allows users to create accounts, share discussions, interact through comments and voting, and communicate with other members through real-time chat.

## Features

- **User Authentication:** Register and log in securely using password hashing.
- **Discussion Posts:** Create and share posts with different categories.
- **Comments:** Participate in discussions by adding comments.
- **Voting System:** Upvote and downvote discussion posts.
- **Real-Time Chat:** Communicate instantly with other logged-in community members using Socket.IO.
- **Database Integration:** Store users, posts, comments, votes, and chat messages using SQLite.
- **Responsive Interface:** Clean and user-friendly design for desktop and mobile screens.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| Flask-SQLAlchemy | Database integration |
| SQLite | Database storage |
| Flask-Login | User authentication |
| Flask-SocketIO | Real-time communication |
| HTML5 | Webpage structure |
| CSS3 | Website styling |
| JavaScript | Frontend interaction |

## Project Structure

```text
Community-Discussion-Forum/
│
├── app.py
├── config.py
├── requirements.txt
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── post.html
│   └── chat.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── chat.js
│
├── instance/
│
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project directory

```bash
cd Community-Discussion-Forum
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

**Windows:**

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

### 7. Open in your browser

```text
http://127.0.0.1:5000
```

## How It Works

1. Users register and log in to the platform.
2. Logged-in members can create discussion posts.
3. Other members can read, comment on, and vote on posts.
4. Members can access the live chat to exchange messages instantly.
5. Application data is stored in an SQLite database.

## Future Enhancements

- Admin dashboard and content moderation.
- Private messaging between users.
- User profile management.
- Notifications for new comments and replies.
- Advanced discussion search and filtering.
- Image and document uploads.
- PostgreSQL and Redis integration for scalability.

## Project Purpose

This project demonstrates practical implementation of full-stack web development concepts, including backend development, database management, authentication, frontend design, and real-time communication using Python technologies.

**Note:** This is an MVP implementation intended for learning and demonstration purposes. It is not yet a production-hardened platform.