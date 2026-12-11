import { Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './auth.jsx'
import Layout from './components/Layout.jsx'
import { Loading } from './components/ui.jsx'
import AuthPage from './pages/AuthPage.jsx'
import DashboardPage from './pages/DashboardPage.jsx'
import MatchPage from './pages/MatchPage.jsx'
import ReportPage from './pages/ReportPage.jsx'
import ReportsPage from './pages/ReportsPage.jsx'
import ResumePage from './pages/ResumePage.jsx'
import TrackerPage from './pages/TrackerPage.jsx'

export default function App() {
  const { user, isReady } = useAuth()

  if (!isReady) return <Loading text="Opening RESUMATE" />

  if (!user) {
    return (
      <Routes>
        <Route path="/signup" element={<AuthPage mode="signup" key="signup" />} />
        <Route path="*" element={<AuthPage mode="login" key="login" />} />
      </Routes>
    )
  }

  return (
    <Layout>
      <Routes>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/resume" element={<ResumePage />} />
        <Route path="/match" element={<MatchPage />} />
        <Route path="/reports" element={<ReportsPage />} />
        <Route path="/reports/:reportId" element={<ReportPage />} />
        <Route path="/tracker" element={<TrackerPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  )
}
