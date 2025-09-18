# WeaversNodes - POKT Portfolio Management Dashboard

A professional POKT (Pocket Network) portfolio management application built with FastAPI backend and React frontend. Track your Pocket Network investments, monitor rewards, and manage your validator nodes with real-time blockchain data.

![WeaversNodes Dashboard](https://img.shields.io/badge/Status-Live-brightgreen)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-blue)
![React](https://img.shields.io/badge/Frontend-React-61dafb)
![Docker](https://img.shields.io/badge/Deployment-Docker-2496ed)

## 🚀 Features

### 📊 Portfolio Management
- **Real-time Dashboard** - Monitor your POKT investments at a glance
- **Account Tracking** - Add and manage multiple POKT addresses
- **Reward Analytics** - Track daily, weekly, and monthly rewards
- **Balance Monitoring** - Real-time balance and staked amount tracking

### 🔗 Blockchain Integration
- **Live Block Height** - Current blockchain height updates
- **POKT Price Tracking** - Real-time price data from CoinGecko
- **24h Price Changes** - Market performance indicators
- **USD Conversions** - Automatic USD value calculations

### 🔐 User Management
- **Secure Authentication** - JWT-based authentication system
- **User Registration** - Easy account creation
- **Profile Management** - Update user information
- **Password Security** - Secure password hashing with bcrypt

### 🔄 Data Synchronization
- **Smart Sync** - One-click data synchronization from blockchain
- **Background Updates** - Automatic price and height updates
- **Cache Management** - Optimized data fetching with cache-busting
- **Real-time Refresh** - Live data updates without page reload

## 🏗️ Architecture

### Backend (FastAPI)
- **Framework**: FastAPI with Python 3.11
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT tokens with secure password hashing
- **APIs**: RESTful API with automatic documentation
- **Background Tasks**: Async processing for blockchain data sync

### Frontend (React)
- **Framework**: React 18 with modern hooks
- **UI Components**: Custom components with Lucide React icons
- **State Management**: Context API for authentication
- **Styling**: Custom CSS with modern design patterns
- **HTTP Client**: Axios with interceptors and error handling

### Infrastructure
- **Containerization**: Docker with docker-compose
- **Database**: PostgreSQL 15 with persistent volumes
- **Reverse Proxy**: Nginx for frontend and API routing
- **Background Jobs**: Cron jobs for automated data updates

## 📦 Installation

### Prerequisites
- Docker and Docker Compose
- Git

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/infoboy27/weaversapp.git
   cd weaversapp
   ```

2. **Start the application**
   ```bash
   docker-compose up -d
   ```

3. **Access the application**
   - Frontend: http://localhost:4001
   - API Documentation: http://localhost:5000/docs
   - Health Check: http://localhost:5000/health

### Environment Variables

Create a `.env` file in the root directory:

```env
# Database
DATABASE_URL=postgresql://weavers:weavers123@db:5432/weavers_db

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# POKT API
POKT_API_URL=https://shannon-grove-api.mainnet.poktroll.com

# Email (Optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

## 🎯 Usage

### Getting Started

1. **Register an Account**
   - Navigate to the registration page
   - Create your account with email and password

2. **Add POKT Accounts**
   - Go to the Accounts section
   - Add your POKT wallet addresses
   - Give them descriptive names

3. **View Your Portfolio**
   - Dashboard shows real-time data
   - Monitor balances, rewards, and performance
   - Use the sync button to update data

### Dashboard Features

- **Portfolio Overview**: Total balance, staked amount, and USD values
- **Reward Tracking**: Daily, weekly, and monthly reward summaries
- **Price Information**: Current POKT price and 24h changes
- **Blockchain Status**: Current block height and network status
- **Account Details**: Individual account performance metrics

### Data Synchronization

- **Manual Sync**: Click "Sync Data" to update all information
- **Automatic Updates**: Background jobs update prices every 15 minutes
- **Real-time Refresh**: Dashboard refreshes automatically after sync

## 🔧 Development

### Backend Development

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 5000
```

### Frontend Development

```bash
cd frontend
npm install
npm start
```

### Database Management

```bash
# Access database
docker exec -it weavers_db psql -U weavers -d weavers_db

# Run migrations
python -c "from database import engine; from models import Base; Base.metadata.create_all(bind=engine)"
```

## 📊 API Endpoints

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `GET /auth/me` - Get current user
- `PUT /auth/profile` - Update profile
- `POST /auth/change-password` - Change password

### Dashboard
- `GET /dashboard/summary` - Get portfolio summary
- `POST /sync/accounts` - Sync account data
- `POST /sync/price` - Sync price and system data

### Accounts
- `GET /accounts` - List user accounts
- `POST /accounts` - Add new account
- `PUT /accounts/{id}` - Update account
- `DELETE /accounts/{id}` - Delete account

### Reports
- `POST /reports/generate` - Generate PDF reports

## 🐳 Docker Services

| Service | Port | Description |
|---------|------|-------------|
| `weavers_backend` | 5000 | FastAPI application |
| `weavers_frontend` | 4001 | React application (Nginx) |
| `weavers_db` | 5433 | PostgreSQL database |
| `weavers_cron` | - | Background job scheduler |

## 🔒 Security Features

- **JWT Authentication** - Secure token-based authentication
- **Password Hashing** - bcrypt for secure password storage
- **CORS Protection** - Configured CORS policies
- **Input Validation** - Pydantic models for data validation
- **SQL Injection Protection** - SQLAlchemy ORM prevents SQL injection

## 📈 Performance

- **Async Processing** - Non-blocking I/O operations
- **Database Optimization** - Indexed queries and efficient relationships
- **Caching Strategy** - Smart caching with cache-busting
- **Background Tasks** - Separate process for heavy operations
- **Container Optimization** - Multi-stage Docker builds

## 🛠️ Troubleshooting

### Common Issues

1. **Database Connection Issues**
   ```bash
   docker-compose restart weavers_db weavers_backend
   ```

2. **Frontend Not Loading**
   ```bash
   docker-compose restart weavers_frontend
   ```

3. **Sync Not Working**
   - Check backend logs: `docker logs weavers_backend`
   - Verify API endpoints are accessible
   - Check POKT API connectivity

### Logs

```bash
# Backend logs
docker logs weavers_backend -f

# Frontend logs
docker logs weavers_frontend -f

# Database logs
docker logs weavers_db -f

# Cron jobs
docker logs weavers_cron -f
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and commit: `git commit -m 'Add feature'`
4. Push to the branch: `git push origin feature-name`
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Pocket Network](https://pokt.network/) for blockchain infrastructure
- [CoinGecko](https://coingecko.com/) for price data
- [FastAPI](https://fastapi.tiangolo.com/) for the excellent web framework
- [React](https://reactjs.org/) for the frontend framework

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Email: jonathanmaria@gmail.com

---

**Made with ❤️ for the Pocket Network community**
