# Testing Estimation Tool - Frontend

Vue.js 3 frontend application for the Testing Estimation Tool.

## 🚀 Quick Start

### Prerequisites

- Node.js 20.x LTS or higher
- npm 10.x or higher

### Installation

1. **Install Node.js** (if not already installed)
   
   See [NODEJS_INSTALLATION_GUIDE.md](./NODEJS_INSTALLATION_GUIDE.md) for detailed instructions.

2. **Install dependencies**

```bash
npm install
```

3. **Start development server**

```bash
npm run dev
```

The application will be available at `http://localhost:5173/`

## 📦 Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build locally
- `npm run lint` - Run ESLint

## 🏗️ Project Structure

```
frontend/
├── public/              # Static assets
├── src/
│   ├── assets/         # CSS, images
│   ├── components/     # Reusable Vue components
│   │   ├── common/    # Common UI components
│   │   ├── layout/    # Layout components
│   │   └── estimation/ # Estimation-specific components
│   ├── views/          # Page components
│   │   ├── auth/      # Authentication pages
│   │   ├── dashboard/ # Dashboard
│   │   ├── estimations/ # Estimation management
│   │   ├── configuration/ # Configuration (Test Manager)
│   │   └── reports/   # Reports
│   ├── stores/         # Pinia stores
│   ├── services/       # API services
│   ├── router/         # Vue Router configuration
│   ├── utils/          # Utility functions
│   ├── App.vue         # Root component
│   └── main.js         # Application entry point
├── index.html          # HTML template
├── package.json        # Dependencies
├── vite.config.js      # Vite configuration
└── tailwind.config.js  # Tailwind CSS configuration
```

## 🎨 Tech Stack

- **Vue 3** - Progressive JavaScript framework
- **Vite** - Next generation frontend tooling
- **Tailwind CSS** - Utility-first CSS framework
- **Pinia** - State management
- **Vue Router** - Official router for Vue.js
- **Axios** - HTTP client
- **VeeValidate** - Form validation
- **Headless UI** - Unstyled, accessible UI components

## 🔌 API Integration

The frontend connects to the FastAPI backend running on `http://localhost:8000`

API base URL is configured in `.env.development`:
```
VITE_API_URL=http://localhost:8000/api/v1
```

## 👥 User Roles

### Test Manager
- Full access to all features
- Can manage parameters and activities
- Can view configuration history
- Can generate all reports

### Tester
- Can create, view, edit, and duplicate estimations
- Can generate basic reports
- Cannot access configuration module

## 📝 Features

### Authentication
- Login with username/password
- JWT token-based authentication
- Session management
- Auto-logout on inactivity

### Estimation Management
- Create new estimations with multi-step form
- Search and filter estimations
- View detailed estimation breakdown
- Edit existing estimations (recalculates with current parameters)
- Duplicate estimations
- Export to PDF

### Configuration (Test Manager Only)
- Manage effort parameters by complexity
- Manage additional activities
- View configuration change history

### Dashboard
- Summary statistics
- Recent estimations
- Quick actions

## 🎯 Development Guidelines

### Component Naming
- Use PascalCase for component files: `MyComponent.vue`
- Use kebab-case in templates: `<my-component />`

### State Management
- Use Pinia stores for global state
- Keep component state local when possible

### API Calls
- Use service files in `src/services/`
- Handle errors consistently
- Show loading states

### Styling
- Use Tailwind CSS utility classes
- Follow mobile-first approach
- Maintain consistent spacing and colors

## 🔒 Security

- JWT tokens stored in localStorage
- Automatic token refresh
- Protected routes with navigation guards
- Input validation on all forms
- XSS prevention

## 🚀 Building for Production

```bash
npm run build
```

The build output will be in the `dist/` directory.

## 📚 Documentation

- [Phase 5 Plan](./PHASE_5_PLAN.md) - Detailed development plan
- [Node.js Installation Guide](./NODEJS_INSTALLATION_GUIDE.md) - Setup instructions
- [Backend API Documentation](../backend/README.md) - API reference

## 🐛 Troubleshooting

### Port already in use
```bash
# Kill process on port 5173
lsof -ti:5173 | xargs kill -9

# Or use a different port
npm run dev -- --port 3000
```

### Module not found errors
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### API connection issues
- Ensure backend is running on `http://localhost:8000`
- Check `.env.development` for correct API URL
- Verify CORS is configured in backend

## 📞 Support

For issues or questions, refer to the main project documentation or contact the development team.

---

**Version:** 1.0.0  
**Last Updated:** June 2026  
**Made with Bob - Your AI Software Engineer**