# SignalScout Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                              │
├─────────────────────────────────────────────────────────────────┤
│  Web Dashboard (React/Vite)  │  Phone Probe (PWA)  │  ESP32    │
│  - Admin Panel               │  - GPS Tracking      │  Nodes    │
│  - Coverage Maps             │  - Signal Metrics    │  - WiFi   │
│  - Analytics                 │  - Speed Tests       │  - Cellular│
│  - Complaint Management      │  - Offline Support   │  - Auto   │
└─────────────────────────────────────────────────────────────────┘
                                  │
                    ┌─────────────┴─────────────┐
                    │   Cloudflare Tunnel       │
                    │   (HTTPS for phones)      │
                    └─────────────┬─────────────┘
                                  │
┌─────────────────────────────────────────────────────────────────┐
│                      API GATEWAY (Nginx)                         │
│  - Reverse Proxy                                                 │
│  - SSL/TLS Termination                                          │
│  - Load Balancing                                               │
│  - Static Asset Serving                                         │
│  - Gzip Compression                                             │
└─────────────────────────────────────────────────────────────────┘
                                  │
┌─────────────────────────────────────────────────────────────────┐
│                     APPLICATION LAYER                            │
├─────────────────────────────────────────────────────────────────┤
│                    FastAPI Backend                               │
│  ┌────────────────────────────────────────────────────────────┐│
│  │  API Routes                                                ││
│  │  ├─ /auth        - Authentication                         ││
│  │  ├─ /devices     - Device management                      ││
│  │  ├─ /readings    - Signal measurements                    ││
│  │  ├─ /coverage    - Coverage maps                          ││
│  │  ├─ /complaints  - Complaint system                       ││
│  │  ├─ /analytics   - Analytics & trends                     ││
│  │  ├─ /ml          - ML predictions                         ││
│  │  ├─ /admin       - Admin operations                       ││
│  │  └─ /system      - System health                          ││
│  └────────────────────────────────────────────────────────────┘│
│  ┌────────────────────────────────────────────────────────────┐│
│  │  Core Services                                             ││
│  │  ├─ Security (JWT, password hashing)                      ││
│  │  ├─ Database (SQLAlchemy ORM)                             ││
│  │  ├─ Logging (structured JSON logs)                        ││
│  │  └─ Configuration (pydantic settings)                     ││
│  └────────────────────────────────────────────────────────────┘│
│  ┌────────────────────────────────────────────────────────────┐│
│  │  Business Logic                                            ││
│  │  ├─ Ingest Service (data validation & storage)            ││
│  │  ├─ Zone Engine (bad zone detection)                      ││
│  │  ├─ Complaint Service (auto-filing)                       ││
│  │  ├─ Suggest Service (better signal locations)             ││
│  │  ├─ Notifier (Telegram, email)                            ││
│  │  ├─ Background Tasks (periodic checks)                    ││
│  │  └─ Simulator (ESP32 emulation)                           ││
│  └────────────────────────────────────────────────────────────┘│
│  ┌────────────────────────────────────────────────────────────┐│
│  │  ML Pipeline                                               ││
│  │  ├─ Zone Classifier (XGBoost)                             ││
│  │  ├─ Radio Estimate (Gradient Boosting)                    ││
│  │  ├─ GP Signal Predictor (Gaussian Process)                ││
│  │  ├─ MLP Quality Estimator (Neural Network)                ││
│  │  └─ Feature Engineering                                   ││
│  └────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
                                  │
┌─────────────────────────────────────────────────────────────────┐
│                      DATA LAYER                                  │
├─────────────────────────────────────────────────────────────────┤
│  Primary Database            │  External APIs                    │
│  ┌─────────────────────────┐│  ┌──────────────────────────────┐│
│  │ PostgreSQL / SQLite     ││  │ OpenCellID (cell towers)     ││
│  │  - Users                ││  │ Google Gemini (AI summaries) ││
│  │  - Devices              ││  │ Kaggle (datasets)            ││
│  │  - Readings             ││  └──────────────────────────────┘│
│  │  - Complaints           ││                                   │
│  │  - Zones                ││  File Storage                     │
│  │  - Settings             ││  ┌──────────────────────────────┐│
│  └─────────────────────────┘│  │ ML Models (joblib)           ││
│                              │  │ Logs (JSON)                  ││
│                              │  │ Datasets (CSV)               ││
│                              │  └──────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### Frontend (React + Vite)
- **Technology:** React 18, TypeScript, Vite, TailwindCSS
- **UI Components:** Radix UI, Lucide icons
- **Maps:** Leaflet with heatmaps
- **State Management:** TanStack Query
- **Charts:** Recharts
- **PWA:** Service workers, offline support
- **Build Output:** Static files served by backend

### Backend (FastAPI + Python)
- **Framework:** FastAPI 0.141
- **Server:** Uvicorn with asyncio
- **ORM:** SQLAlchemy 2.0
- **Auth:** JWT tokens, bcrypt passwords
- **ML:** scikit-learn, XGBoost, PyTorch
- **Geospatial:** H3 hexagonal indexing
- **HTTP Client:** httpx for external APIs

### Database Options
1. **SQLite (Default):**
   - File-based, no setup required
   - Suitable for small to medium deployments
   - Single-threaded writes

2. **PostgreSQL (Production):**
   - Better concurrency
   - Recommended for high traffic
   - Full ACID compliance
   - Better query optimization

### ML Models
1. **Zone Classifier (XGBoost):**
   - Classifies readings as Strong/Weak/Dead
   - Features: signal strength, RTT, loss, speed
   - Accuracy: ~95%

2. **Radio Estimate (Gradient Boosting):**
   - Estimates signal strength from location
   - Features: GPS, carrier, time, weather
   - Used for coverage prediction

3. **GP Signal Predictor (Gaussian Process):**
   - Predicts signal in nearby areas
   - Suggests better locations
   - Confidence intervals included

4. **MLP Quality Estimator (Neural Network):**
   - Service quality prediction
   - PyTorch-based
   - Real-time inference

## Data Flow

### Reading Ingestion
```
Phone/ESP32 → POST /api/ingest → Validation → 
  → Feature Extraction → ML Classification → 
  → Database Storage → Zone Engine Check → 
  → WebSocket Update → Dashboard Update
```

### Complaint Flow
```
Zone Engine Detects Bad Zone → Check Thresholds → 
  → Create Complaint → Freeze Evidence → 
  → Notify Operator (Email/Telegram) → 
  → Dashboard Update → Verification Loop
```

### Suggestion Flow
```
User Location → Load Recent Readings → 
  → GP Model Prediction → Find Better Spots → 
  → Calculate Directions → Return Suggestions
```

## Deployment Architecture

### Development (Single Container)
```
┌──────────────────────────────┐
│   Docker Container           │
│  ┌────────────────────────┐  │
│  │  Uvicorn (FastAPI)     │  │
│  │  Port: 8202           │  │
│  │  ├─ API endpoints      │  │
│  │  └─ Static frontend    │  │
│  └────────────────────────┘  │
│  ┌────────────────────────┐  │
│  │  SQLite Database       │  │
│  │  File: data/app.db     │  │
│  └────────────────────────┘  │
└──────────────────────────────┘
```

### Production (Multi-Container)
```
┌────────────────────────────────────────────────────┐
│                   Nginx Container                  │
│  ┌──────────────────────────────────────────────┐ │
│  │  - SSL/TLS termination                       │ │
│  │  - Reverse proxy to backend                  │ │
│  │  - Static asset caching                      │ │
│  │  - Gzip compression                          │ │
│  │  Ports: 80, 443                              │ │
│  └──────────────────────────────────────────────┘ │
└─────────────────────┬──────────────────────────────┘
                      │
┌─────────────────────┴──────────────────────────────┐
│            SignalScout Container                   │
│  ┌──────────────────────────────────────────────┐ │
│  │  Uvicorn (FastAPI)                           │ │
│  │  Port: 8202 (internal)                       │ │
│  │  - API endpoints                             │ │
│  │  - ML models                                 │ │
│  │  - Background tasks                          │ │
│  │  - Static frontend serving                   │ │
│  └──────────────────────────────────────────────┘ │
└─────────────────────┬──────────────────────────────┘
                      │
┌─────────────────────┴──────────────────────────────┐
│            PostgreSQL Container                    │
│  ┌──────────────────────────────────────────────┐ │
│  │  PostgreSQL 15                               │ │
│  │  Port: 5432 (internal)                       │ │
│  │  Volume: postgres-data                       │ │
│  └──────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────┘
```

## Security Architecture

### Authentication Flow
```
Login Request → Validate Credentials → 
  → Generate JWT Token → Return Token → 
  → Client Stores Token → 
  → Include in Authorization Header → 
  → Backend Validates Token → 
  → Allow/Deny Access
```

### Security Layers
1. **Transport:** HTTPS with TLS 1.2+
2. **Authentication:** JWT tokens with expiration
3. **Authorization:** Role-based access control (user/engineer/admin)
4. **Password:** bcrypt hashing with salt
5. **Input Validation:** Pydantic schemas
6. **SQL Injection:** SQLAlchemy ORM (parameterized queries)
7. **CORS:** Configured allowed origins
8. **Headers:** Security headers (X-Frame-Options, etc.)

## Scalability Considerations

### Horizontal Scaling
```
┌─────────────────────────────────────────────┐
│          Load Balancer (Nginx)              │
└─────────────────┬───────────────────────────┘
                  │
      ┌───────────┼───────────┐
      │           │           │
┌─────▼─────┐ ┌──▼─────┐ ┌──▼─────┐
│ Instance  │ │Instance│ │Instance│
│     1     │ │   2    │ │   3    │
└─────┬─────┘ └──┬─────┘ └──┬─────┘
      │          │          │
      └──────────┼──────────┘
                 │
         ┌───────▼────────┐
         │   PostgreSQL   │
         │   (Primary)    │
         └────────────────┘
```

### Optimization Points
1. **Caching:** Redis for session/query caching (future)
2. **CDN:** Static assets via CDN (future)
3. **Database:** Read replicas for analytics (future)
4. **ML Models:** Model serving optimization
5. **Background Tasks:** Celery for distributed tasks (future)

## Monitoring & Observability

### Health Checks
- `/api/health` - Application health
- Database connectivity check
- ML model availability check
- Disk space monitoring

### Logging
- Structured JSON logs
- Request/response logging
- Error tracking with stack traces
- Performance metrics (response times)

### Metrics (Future)
- Prometheus for metrics collection
- Grafana for visualization
- Request rate, error rate, latency
- Database query performance

## Backup & Recovery

### Backup Strategy
1. **Database:** Daily automated backups
2. **Models:** Version controlled, stored in git
3. **Configuration:** `.env` file backed up
4. **Logs:** Rotated and archived

### Recovery Process
1. Stop application
2. Restore database from backup
3. Verify data integrity
4. Restart application
5. Test functionality

## Technology Stack Summary

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Frontend | React | 18.3 | UI framework |
| Frontend Build | Vite | 8.3 | Build tool |
| Backend | FastAPI | 0.141 | Web framework |
| Server | Uvicorn | 0.53 | ASGI server |
| Database | PostgreSQL | 15 | Primary data store |
| Database (Dev) | SQLite | 3 | Development DB |
| ORM | SQLAlchemy | 2.0 | Database ORM |
| Auth | PyJWT | 2.14 | JWT tokens |
| ML Core | scikit-learn | 1.9 | ML algorithms |
| ML Boost | XGBoost | 3.2 | Gradient boosting |
| ML Deep | PyTorch | 2.14 | Neural networks |
| Maps | Leaflet | 1.9 | Interactive maps |
| Geospatial | H3 | 4.5 | Hexagonal indexing |
| Container | Docker | 20.10+ | Containerization |
| Orchestration | Docker Compose | 2.0+ | Multi-container |
| Proxy | Nginx | Alpine | Reverse proxy |
| Language (Backend) | Python | 3.11 | Backend language |
| Language (Frontend) | TypeScript | 5.9 | Frontend language |

## File Structure

```
8.ProjectCode/
├── backend/
│   ├── app/
│   │   ├── api/           # API route handlers
│   │   ├── core/          # Core configuration
│   │   ├── ml/            # ML models & services
│   │   ├── models/        # Database models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   └── main.py        # FastAPI application
│   ├── requirements.txt   # Python dependencies
│   └── tests/             # Backend tests
├── frontend/
│   ├── src/               # React source code
│   ├── dist/              # Built frontend (production)
│   ├── package.json       # Node dependencies
│   └── vite.config.ts     # Vite configuration
├── data/                  # SQLite database
├── logs/                  # Application logs
├── models/                # Trained ML models
├── scripts/               # Utility scripts
├── ml/                    # ML training scripts
├── docs/                  # Documentation
├── Dockerfile             # Docker image definition
├── docker-compose.yml     # Development compose
├── docker-compose.prod.yml # Production compose
├── nginx.conf             # Nginx configuration
├── .env                   # Environment variables
├── deploy.bat             # Windows deployment
├── deploy.sh              # Linux/MacOS deployment
├── backup.bat             # Windows backup
├── backup.sh              # Linux/MacOS backup
└── README.md              # Main documentation
```

---

## Performance Characteristics

### Response Times (Target)
- API endpoints: < 200ms (p95)
- Database queries: < 100ms (p95)
- ML predictions: < 500ms
- Page loads: < 2s (initial)

### Capacity (Single Instance)
- Concurrent users: 100+
- Readings/second: 50+
- Database size: 10GB+
- Uptime: 99.5%+

### Resource Requirements
- **Minimum:** 2 CPU cores, 2GB RAM, 10GB disk
- **Recommended:** 4 CPU cores, 4GB RAM, 20GB disk
- **High Traffic:** 8 CPU cores, 8GB RAM, 50GB disk

---

## Future Enhancements

1. **Caching Layer:** Redis for improved performance
2. **Message Queue:** RabbitMQ/Celery for background jobs
3. **API Rate Limiting:** Prevent abuse
4. **WebSocket:** Real-time updates
5. **Microservices:** Split into separate services
6. **Kubernetes:** Container orchestration
7. **CI/CD:** Automated testing and deployment
8. **Monitoring:** Prometheus + Grafana
9. **APM:** Application performance monitoring
10. **Multi-region:** Global deployment
