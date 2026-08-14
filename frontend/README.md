# MediScan AI - Frontend

A modern React-based frontend for the MediScan AI Medical Imaging Diagnostic System.

## Features

- **User Authentication**: Secure login and signup with JWT tokens
- **Dashboard**: Real-time statistics and analytics
- **Image Upload**: Drag-and-drop interface for X-ray image uploads
- **AI Predictions**: Real-time predictions with confidence scores
- **Analytics**: Visual charts and prediction history
- **Responsive Design**: Mobile-first approach with Tailwind CSS
- **Dark Mode**: Professional dark theme optimized for medical imaging

## Tech Stack

- **React 18**: Modern UI library
- **Vite**: Fast build tool and dev server
- **Tailwind CSS**: Utility-first CSS framework
- **React Router**: Client-side routing
- **Axios**: HTTP client with interceptors
- **Lucide React**: Beautiful icon library

## Installation

### Prerequisites
- Node.js 16+ and npm/pnpm

### Setup

1. **Install dependencies**
   ```bash
   npm install
   # or
   pnpm install
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   ```

3. **Configure API URL** (if needed)
   Edit `.env` and update `VITE_API_URL` to match your backend URL

## Development

### Start Development Server
```bash
npm run dev
```

The application will be available at `http://localhost:3000`

### Build for Production
```bash
npm run build
```

### Preview Production Build
```bash
npm run preview
```

## Project Structure

```
src/
├── components/          # Reusable UI components
│   ├── Header.jsx      # Navigation header with user menu
│   ├── ProtectedRoute.jsx # Route guard for authenticated pages
│   ├── Toast.jsx       # Notification component
│   ├── StatCard.jsx    # Statistics display card
│   ├── ImageUpload.jsx # Image upload with drag-and-drop
│   └── SimpleChart.jsx # Analytics charts
├── pages/              # Page components
│   ├── Login.jsx       # Login page
│   ├── Signup.jsx      # Signup page
│   └── Dashboard.jsx   # Main dashboard
├── context/            # Global state management
│   └── AuthContext.jsx # Authentication context
├── hooks/              # Custom React hooks
│   └── useAuth.js      # Auth hook
├── utils/              # Utility functions
│   └── api.js          # Axios instance with interceptors
├── styles/             # Global styles
│   └── index.css       # Tailwind CSS imports
├── App.jsx             # Main app component
└── main.jsx            # Entry point
```

## API Integration

The frontend communicates with the backend API at `/api/v1`. The Vite proxy automatically rewrites requests.

### Key Endpoints Used

- `POST /auth/signup` - User registration
- `POST /auth/login` - User login
- `POST /predict` - Image prediction
- `GET /history` - User scan history
- `GET /history/stats` - Dashboard statistics

## Authentication Flow

1. User enters credentials on Login/Signup page
2. Request sent to backend API
3. JWT token received and stored in localStorage
4. Token automatically included in all subsequent requests
5. 401 errors trigger automatic logout and redirect to login

## Key Components

### Header
- Displays user email
- Logout button
- Responsive mobile menu

### Dashboard
- Statistics cards showing total scans, cases, and confidence
- Image upload interface with preview
- Real-time prediction results
- Charts showing case distribution
- Recent predictions table

### ImageUpload
- Drag-and-drop support
- File type validation
- Image preview
- Prediction result display with confidence bar

### SimpleChart
- Pie charts for distribution
- Bar charts for trends
- Responsive design

## Styling

The project uses Tailwind CSS with custom configuration:

- **Primary Color**: `#0066cc` (Blue)
- **Secondary Color**: `#00d4ff` (Cyan)
- **Dark Theme**: `#0a0e27` (Dark Blue)
- **Custom Animations**: Fade-in, spin-slow, pulse-slow

## Error Handling

- API errors are caught and displayed as toast notifications
- 401 errors automatically trigger logout
- Form validation before submission
- User-friendly error messages

## Performance Optimizations

- Lazy loading of components
- Image optimization
- Efficient state management
- Minimal re-renders with React hooks

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Troubleshooting

### API Connection Issues
- Ensure backend is running on `http://localhost:8000`
- Check `VITE_API_URL` in `.env`
- Verify CORS settings on backend

### Login Issues
- Clear browser cache and localStorage
- Check network tab for API errors
- Verify backend credentials are correct

### Image Upload Issues
- Ensure file is a valid image format
- Check file size limits
- Verify backend `/predict` endpoint is working

## Contributing

When adding new features:
1. Create components in `src/components/`
2. Add pages in `src/pages/`
3. Use existing hooks and utilities
4. Follow the established code style
5. Add proper error handling

## License

MIT License - See LICENSE file for details
