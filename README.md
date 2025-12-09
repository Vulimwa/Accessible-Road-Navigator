# Accessible Roads Navigator (ARN)

## Product Overview

Accessible Roads Navigator (ARN) is a nationwide, fully integrated accessibility platform that maps, rates, and guides pedestrians—especially visually impaired users—through Kenya’s road infrastructure.

## Problem Statement

Kenyan roads lack:

- Clear signals for visually impaired pedestrians
- Digital navigation to safe crossing infrastructure
- Real-time hazard reporting
- Accessibility analytics for planners
- Accurate maps of footbridges & zebra crossings

This leads to unsafe crossing decisions, accidents, and planning blindspots.

**Core Technologies:**

- HTML, CSS, Bootstrap
- Python, Django, Django REST Framework
- MapLibre GL JS
- PostgreSQL + PostGIS

**Brand Colors:** Red & White (No Gradients)

---

## Features

### 1. Accessibility Infrastructure Map

- National GIS-backed map of footbridges, zebra crossings, ramps, stairs, obstacles, and more
- Accessibility status: Good / Poor / Dangerous
- Photos, condition & safety notes, user ratings
- Map functionalities: layer toggles, category filters, search, GPS centering, high-contrast mode

### 2. Crowdsourced Hazard Reporting

- Users can report missing zebra paint, broken steps, blocked walkways, flooding, and more
- Reports include GPS, category, severity, description, photo, and voice note
- Moderation workflow for report approval
- Community upvotes, report history, auto-expiry

### 3. Audio-Guided Navigation

- Voice-first navigation for visually impaired users
- Commands: “Find nearest safe footbridge”, “Start navigation”, “Describe this crossing”
- Spoken instructions: distance, direction, risks, orientation help
- Uses Web Speech API, vibration alerts

### 4. Accessibility Assessment Engine

- Each feature scored as GOOD, POOR, or DANGEROUS
- Criteria: tactile paving, ramp condition, obstructions, lighting, etc.
- AI-supported scoring (future)

### 5. Planner Dashboard

- Analytics for governments, NGOs, planners
- Visualizations: accessibility score maps, hazard heatmaps, trends, statistics
- Tools: download reports, export GIS layers, compare neighborhoods, recommendations

### 6. User Accounts & Roles

- Anonymous: view & navigate
- Reporter: submit hazards
- Visually Impaired: simplified UI + voice
- Moderator: validate reports
- Planner: dashboard access
- Admin: full privilege

### 7. High Accessibility Mode

- High contrast, large icons, full screen buttons
- All text read aloud, gesture & audio feedback

---

## System Architecture

### Backend (Django + DRF)

- Authentication, feature management, assessment, reporting, analytics, file upload, geospatial queries
- API endpoints for features, reports, assessments, navigation, dashboard, users

### Database (PostgreSQL + PostGIS)

- Tables: infrastructure features, assessments, reports, users, analytics, audit logs
- Spatial fields: point, line, polygon geometries

### Frontend (HTML, CSS, Bootstrap)

- Pages: landing, map, report, audio navigation, profile, dashboard, admin, accessibility mode
- Libraries: MapLibre GL JS, Bootstrap, Web Speech API, Vibration API, Chart.js

---

## Design System

- Red: #C1121F (primary), White: #FFFFFF (background), Black: #000000 (contrast text), Gray: #DDDDDD (minimal)
- Flat, bold, high-contrast UI
- Red nav bar, white map container with red borders, red buttons, white cards, status icons

---

## User Flows

- **Visually Impaired Navigation:** App auto-detects, announces location, user requests nearest crossing, system guides with voice & vibration
- **Hazard Reporter:** User submits report with GPS, photo/voice, moderator approves, visible to all
- **Planner:** Login, view analytics, download data, mark interventions

---

## Non-Functional Requirements

- Map load < 3s, navigation < 1s delay
- JWT authentication, media scanning, rate limiting
- WCAG AA, screen reader, keyboard navigation, audio-first
- Scalable: multi-city, thousands of reports, millions of interactions

---

## Deliverables

1. Public Website (map, navigation, reporting)
2. Audio Navigation Interface
3. Crowdsourced Reporting Engine
4. Admin Dashboard
5. Planner Dashboard
6. Full PostGIS database of mapped features

---

For more details, see `project.md`.

#### Backend Setup

1. **Create virtual environment:**

   ```bash
   cd arn-backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure database:**

   - Ensure PostgreSQL with PostGIS is running
   - Create database: `createdb arn_db`
   - Run migrations: `python manage.py migrate`

4. **Load sample data:**

   ```bash
   python seed_data.py
   ```

5. **Create superuser:**

   ```bash
   python manage.py createsuperuser
   ```

6. **Run development server:**

   ```bash
   python manage.py runserver
   ```

7. **Start Celery worker (in separate terminal):**
   ```bash
   celery -A arn worker -l info
   ```

#### Frontend Setup

1. **Navigate to frontend:**

   ```bash
   cd arn-frontend
   ```

2. **Serve with local web server:**

   ```bash
   # Using Python
   python -m http.server 3000
   # Or using npm http-server
   npx http-server -p 3000
   ```

3. **Access at http://localhost:3000**

## API Endpoints

### Authentication

- `POST /api/auth/token/` - Get JWT token
- `POST /api/auth/token/refresh/` - Refresh token
- `POST /api/users/register/` - Register new user

### Features

- `GET /api/features/` - List features (with filters)
- `GET /api/features/{id}/` - Get feature detail
- `POST /api/features/` - Create feature
- `GET /api/features/nearby/?lat=X&lon=Y` - Find nearby features
- `GET /api/features/geojson_all/` - Get all features as GeoJSON

### Reports

- `GET /api/reports/` - List reports
- `POST /api/reports/` - Create report
- `GET /api/reports/nearby/?lat=X&lon=Y` - Find nearby reports
- `POST /api/reports/{id}/approve/` - Approve report (admin)
- `POST /api/reports/{id}/reject/` - Reject report (admin)

### Navigation

- `GET /api/navigation/nearest/?lat=X&lon=Y&type=footbridge` - Find nearest feature
- `POST /api/navigation/start_session/` - Start navigation
- `GET /api/navigation/next_instruction/?session_id=X` - Get next instruction

### Analytics & Dashboard

- `GET /api/analytics/dashboard_stats/` - Dashboard statistics
- `GET /api/analytics/heatmap_data/` - Heatmap data
- `GET /api/analytics/recommendations/` - Intervention recommendations

### Moderation

- `GET /api/moderation/queue/` - Pending reports
- `POST /api/moderation/approve_report/` - Approve report
- `POST /api/moderation/reject_report/` - Reject report
- `POST /api/moderation/merge_reports/` - Merge reports

## Key Features

### 1. Accessibility Infrastructure Map

- Interactive map with 10+ feature types
- Status indicators (Good/Poor/Dangerous)
- Layer toggles for feature categories
- Search by location, street, or landmark
- Real-time heatmap visualization

### 2. Crowdsourced Reporting

- Anonymous hazard reporting
- Photo upload with client-side compression
- Voice note recording (Web Audio API)
- GPS auto-capture with manual adjustment
- Community voting on usefulness

### 3. Audio Navigation

- Web Speech API for voice commands
- Turn-by-turn voice-guided routing
- Support for English and Swahili
- Vibration alerts on mobile devices
- Real-time location tracking

### 4. High Accessibility Mode

- WCAG AA compliant interface
- Large touch targets (60px minimum)
- Full keyboard navigation
- Screen reader support with ARIA labels
- High contrast red & white color scheme
- Sound beacons for UI navigation

### 5. Planner Dashboard

- Accessibility score map (national & neighborhood)
- Distribution charts by feature type & status
- Monthly trend analysis
- Heatmap of accessibility issues
- Automated intervention recommendations
- Export to GeoJSON, CSV, Shapefile

### 6. Moderation Workflow

- Queue of pending reports for review
- Approve/reject with notes
- Report merging for duplicates
- Full audit trail and history
- Transparency mode for public visibility

## Design System

**Colors (No Gradients):**

- Primary Red: `#C1121F` - Action, status, warnings
- White: `#FFFFFF` - Backgrounds, text on red
- Black: `#000000` - Text, high contrast
- Gray: `#DDDDDD` - Borders, disabled states

**Responsive Breakpoints:**

- Mobile: < 576px
- Tablet: 576px - 768px
- Desktop: > 768px

**Typography:**

- Primary Font: Segoe UI / Tahoma / Geneva
- Heading Scale: 2.5rem down to 0.875rem
- Line Height: 1.6 for readability

**Accessibility:**

- Focus indicators: 3px solid #C1121F outline
- Minimum touch target: 60px
- Contrast ratio: 7:1 for text
- Skip-to-main-content link included
- Keyboard shortcuts: Alt+H (help), Alt+L (language), Alt+C (contrast)

## Database Schema

### Core Tables

- `users_customuser` - User accounts with roles
- `features_infrastructurefeature` - Infrastructure points/lines/polygons
- `features_featurephoto` - Photos attached to features
- `reports_report` - Crowdsourced hazard reports
- `reports_reportmedia` - Photos/audio attached to reports
- `assessments_accessibilityassessment` - Accessibility scoring
- `navigation_navigationsession` - Navigation sessions
- `analytics_heatmapdata` - Pre-calculated heatmap data
- `users_auditlog` - Audit trail of all actions

**Spatial Columns:**

- All use SRID 4326 (WGS84 lat/lon)
- Indexed with GiST for performance
- Supports distance queries and clustering

## Performance Optimizations

1. **Map Load (<3s target)**

   - Vector tile clustering
   - Lazy layer loading
   - GeoJSON pagination
   - CDN for static assets

2. **Navigation Latency (<1s target)**

   - Client-side caching of nearby features
   - Prefetch next segments
   - WebSocket for real-time updates (future)
   - Speech synthesis parallelization

3. **Database**

   - GiST spatial indexing
   - Connection pooling
   - Bulk operations for batch imports

4. **Frontend**
   - Image optimization (WebP, multiple sizes)
   - Lazy loading with IntersectionObserver
   - Code splitting per page
   - Service Worker for offline support (future)

## Testing

### Run Backend Tests

```bash
cd arn-backend
pytest
# Or with coverage
pytest --cov=apps
```

### Run Frontend Tests

```bash
cd arn-frontend
# Using Playwright for E2E
npx playwright test
# Or using Jest
npm test
```

### Accessibility Testing

```bash
# Using axe-core
npm run test:a11y
# Check color contrast
npm run check:contrast
```

## Deployment

### Environment Variables

Copy `.env.example` to `.env` and configure:

- `SECRET_KEY` - Django secret
- `DEBUG` - Set to False in production
- `ALLOWED_HOSTS` - Comma-separated domain list
- `DB_*` - PostgreSQL credentials
- `AWS_*` - S3 bucket credentials (optional)
- `EMAIL_*` - SMTP configuration
- `SENTRY_DSN` - Error tracking (optional)

## Security Considerations

1. **Authentication**

   - JWT tokens with 1-hour expiration
   - Refresh token rotation
   - HTTPS only in production

2. **Authorization**

   - Role-based access control
   - Feature-level permissions
   - Report moderation workflow

3. **Data Protection**

   - Media virus scanning (ClamAV stub)
   - EXIF data stripping from uploads
   - Rate limiting (100/hour anonymous, 1000/hour authenticated)
   - CORS restrictions

4. **Input Validation**
   - Serializer validation
   - SQL injection prevention (ORM)
   - XSS protection (CSP headers)
   - CSRF tokens on forms

## Monitoring & Logging

- **Logs**: `/app/logs/arn.log`
- **Error Tracking**: Sentry integration (optional)
- **Metrics**: Prometheus endpoints (future)
- **Performance**: Django Toolbar (dev only)

## Common Tasks

### Add New Admin User

```bash
python manage.py createsuperuser
```

### Export Database

```bash
pg_dump -U postgres arn_db > backup.sql
```

### Scale to Multiple Cities

1. Add county/region field to features
2. Update analytics queries
3. Create local coordinators for each region
4. Set up regional moderation queues

## Troubleshooting

**Map not loading:**

- Check MapLibre CDN availability
- Verify API endpoint is accessible
- Check browser console for errors

**Voice commands not working:**

- Enable microphone permissions
- Check browser support (Chrome/Firefox/Safari)
- Verify Web Speech API availability

**Features not appearing:**

- Ensure PostGIS is loaded: `SELECT PostGIS_version();`
- Check spatial indexes: `\d features_infrastructurefeature`
- Verify SRID matches (should be 4326)

**Reports not approving:**

- Check user role is moderator/admin
- Verify audit log for errors
- Check media scanning status

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes
4. Add tests
5. Submit pull request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Support & Contact

For support or questions:

- GitHub Issues: github.com/arn-project/issues
- Email: support@arn-kenya.org
- Documentation: docs.arn-kenya.org

## Roadmap

**Version 1.1:**

- AI-powered accessibility scoring
- Mobile app (React Native)
- Community voting & verification
- Automated email notifications

**Version 1.2:**

- Social sharing features
- Integration with government systems
- Cost estimation for improvements
- Contractor matching platform

**Version 2.0:**

- Real-time traffic data integration
- AR navigation (visual overlay)
- Autonomous vehicle routing
- Predictive analytics

---

**Built by Bravin Vulimwa for accessibility in Kenya**

Last Updated: December 2025
Version: 1.0.0
