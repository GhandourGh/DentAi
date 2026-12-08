import { lazy, Suspense } from 'react';

const Landing = lazy(() => import('./components/Landing.jsx').then(module => ({ default: module.Landing })));
const Dashboard = lazy(() => import('./dashboard/Dashboard.jsx'));
const LunexWorkspace = lazy(() => import('./components/LunexWorkspace.jsx'));
const LunexIntake = lazy(() => import('./components/LunexIntake.jsx'));
const LunexBooking = lazy(() => import('./components/LunexBooking.jsx'));
const LunexReceptionist = lazy(() => import('./components/LunexReceptionist.jsx'));
const LunexJoinTeam = lazy(() => import('./components/LunexJoinTeam.jsx'));
const LunexPasswordRecovery = lazy(() => import('./components/LunexPasswordRecovery.jsx'));
const LegacyDentAi = lazy(() => import('./components/LegacyDentAi.jsx'));

function Route() {
  const { pathname, hash } = window.location;
  if (pathname === '/app' || pathname.startsWith('/app/')) return <Dashboard />;
  if (pathname === '/workspace') return <LunexWorkspace />;
  if (pathname === '/join-team') return <LunexJoinTeam />;
  if (pathname === '/forgot-password' || pathname === '/reset-password') return <LunexPasswordRecovery complete={pathname === '/reset-password'} />;
  if (pathname === '/manage-booking') return <LunexBooking />;
  const intake = /^\/request\/([A-Za-z0-9_-]+)\/?$/.exec(pathname);
  if (intake) return <LunexIntake slug={intake[1]} />;
  const embed = /^\/receptionist\/([A-Za-z0-9_-]{32})\/?$/.exec(pathname);
  if (embed) return <LunexReceptionist key={embed[1]} slug={embed[1]} />;
  if (pathname === '/' && hash !== '#knowledge') return <Landing />;
  return <LegacyDentAi />;
}

export default function App() {
  return <Suspense fallback={<p role="status" className="p-5">Loading…</p>}><Route /></Suspense>;
}
