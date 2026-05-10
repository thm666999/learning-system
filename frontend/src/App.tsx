import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Layout } from './components/Layout';
import { Home } from './pages/Home';
import { ResourceGenerator } from './pages/ResourceGenerator';
import { LearningPath } from './pages/LearningPath';
import { Recommendations } from './pages/Recommendations';
import { Tutor } from './pages/Tutor';
import { Evaluation } from './pages/Evaluation';

function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/generate" element={<ResourceGenerator />} />
          <Route path="/path" element={<LearningPath />} />
          <Route path="/recommend" element={<Recommendations />} />
          <Route path="/tutor" element={<Tutor />} />
          <Route path="/evaluate" element={<Evaluation />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}

export default App;
