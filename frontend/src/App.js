import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import HomePage from './pages/HomePage';
import BreedInfo from './components/BreedInfo';
import { Home, Book, BarChart3, Github } from 'lucide-react';
import './index.css';

const Navigation = () => {
  const location = useLocation();
  
  const navItems = [
    { path: '/', icon: Home, label: 'Classify' },
    { path: '/breeds', icon: Book, label: 'Breeds' },
  ];
  
  return (
    <nav className="bg-white border-b border-gray-200 sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center space-x-8">
            <Link to="/" className="flex items-center space-x-2">
              <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-sm">BC</span>
              </div>
              <span className="font-bold text-gray-900">Breed Classifier</span>
            </Link>
            
            <div className="flex space-x-4">
              {navItems.map((item) => {
                const Icon = item.icon;
                const isActive = location.pathname === item.path;
                
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={`
                      flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium transition-colors
                      ${isActive 
                        ? 'text-primary-700 bg-primary-100' 
                        : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
                      }
                    `}
                  >
                    <Icon className="w-4 h-4" />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </div>
          </div>
          
          <div className="flex items-center space-x-4">
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
              className="text-gray-400 hover:text-gray-600"
            >
              <Github className="w-5 h-5" />
            </a>
          </div>
        </div>
      </div>
    </nav>
  );
};

const App = () => {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Navigation />
        <main className="flex-1">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/breeds" element={
              <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                <BreedInfo />
              </div>
            } />
          </Routes>
        </main>
        
        {/* Footer */}
        <footer className="bg-white border-t border-gray-200 mt-12">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
              <div>
                <h3 className="font-semibold text-gray-900 mb-4">Breed Classifier</h3>
                <p className="text-gray-600 text-sm">
                  AI-powered identification system for Indian cattle and buffalo breeds.
                  Built with modern machine learning techniques for accurate classification.
                </p>
              </div>
              
              <div>
                <h4 className="font-semibold text-gray-900 mb-4">Features</h4>
                <ul className="space-y-2 text-sm text-gray-600">
                  <li>• 41 Different Breeds</li>
                  <li>• Real-time Classification</li>
                  <li>• Confidence Scoring</li>
                  <li>• Detailed Breed Information</li>
                </ul>
              </div>
              
              <div>
                <h4 className="font-semibold text-gray-900 mb-4">Technology</h4>
                <ul className="space-y-2 text-sm text-gray-600">
                  <li>• Deep Learning (CNN)</li>
                  <li>• Transfer Learning</li>
                  <li>• React Frontend</li>
                  <li>• FastAPI Backend</li>
                </ul>
              </div>
            </div>
            
            <div className="border-t border-gray-200 mt-8 pt-8 text-center text-sm text-gray-600">
              <p>&copy; 2024 Breed Classifier. Built for educational and research purposes.</p>
            </div>
          </div>
        </footer>
      </div>
    </Router>
  );
};

export default App;