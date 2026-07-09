# SkillWave Frontend

A modern, animated React + TypeScript frontend for the SkillWave job intelligence platform.

## 🚀 Quick Start

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm build

# Preview production build
npm run preview
```

## 📁 Project Structure

- **src/components/** - Reusable UI components
  - `common/` - Header, Footer, Button, Navigation
  - `landing/` - Landing page sections
  - `auth/` - Authentication components
  - `dashboard/` - Dashboard components

- **src/pages/** - Page components (routes)
- **src/services/** - API client and services
- **src/context/** - React Context for state management
- **src/hooks/** - Custom React hooks
- **src/types/** - TypeScript type definitions
- **src/utils/** - Constants and utilities
- **src/styles/** - Global CSS and Tailwind config

## 🎨 Color Palette

- **Primary Blue**: `#2563EB`
- **Accent Red**: `#FF5A5F`
- **Success Green**: `#10B981`
- **Dark Charcoal**: `#1F2937`
- **Light Gray**: `#F9FAFB`

## ✨ Features

- ✅ Fully responsive design
- ✅ Smooth animations with Framer Motion
- ✅ Dark mode compatible
- ✅ TypeScript support
- ✅ Protected routes
- ✅ Authentication system
- ✅ Modern UI components

## 📦 Tech Stack

- React 18
- TypeScript
- Tailwind CSS
- Framer Motion
- React Router v6
- Axios
- React Hook Form
- Zustand

## 🔗 API Integration

Update the API base URL in `src/utils/constants.ts`:

```typescript
export const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api'
```

## 📝 Notes

- Auth is currently mocked. Integrate with backend APIs.
- Dashboard is a placeholder. Add actual components for job search and analytics.
