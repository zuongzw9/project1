import React from 'react';
import ReactDOM from 'react-dom/client';
import Monitor from './pages/Monitor';
const Demo = React.lazy(() => import('./App'));
import './index.css';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    {new URLSearchParams(location.search).get("demo") === "1" ? <React.Suspense fallback={null}><a href="/" className="block p-3 bg-amber-200 text-gray-950 text-center">Dữ liệu mô phỏng · Quay lại theo dõi</a><Demo /></React.Suspense> : <Monitor />}
  </React.StrictMode>
);

