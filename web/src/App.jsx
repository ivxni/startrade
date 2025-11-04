import { Routes, Route, Navigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useEffect } from 'react';
import { HelmetProvider } from 'react-helmet-async';

import Home from './pages/home/Home';
import Header from './components/header/Header';
import Footer from './components/footer/Footer';
import Imprint from './pages/imprint/Imprint';
import Tos from './pages/terms-of-service/Tos';
import PrivacyPolicy from './pages/privacy-policy/PrivacyPolicy';
import RefundPolicy from './pages/refund-policy/RefundPolicy';
import Quote from './pages/quote/Quote';
import ScrollToTop from './components/ScrollToTop';
import StructuredData from './components/seo/StructuredData';

import './styles/main.scss';

function LanguageWrapper({ children }) {
  const { lang } = useParams();
  const { i18n } = useTranslation();

  useEffect(() => {
    if (lang && ['en', 'de'].includes(lang)) {
      i18n.changeLanguage(lang);
    }
  }, [lang, i18n]);

  return children;
}

function LanguageRedirect() {
  const { i18n } = useTranslation();
  const browserLang = navigator.language || navigator.userLanguage;
  const detectedLang = browserLang.startsWith('de') ? 'de' : 'en';
  const currentLang = i18n.language || detectedLang;
  
  return <Navigate to={`/${currentLang}`} replace />;
}

function App() {
  return (
    <HelmetProvider>
      <div className="App">
        <StructuredData />
        <ScrollToTop />
        <Header />
        <Routes>
          <Route path="/" element={<LanguageRedirect />} />
          <Route path="/:lang" element={
            <LanguageWrapper>
              <Home />
            </LanguageWrapper>
          } />
          <Route path="/:lang/imprint" element={
              <Imprint />
          } />
          <Route path="/:lang/terms-of-service" element={
              <Tos />
          } />
          <Route path="/:lang/privacy-policy" element={
              <PrivacyPolicy />
          } />
          <Route path="/:lang/refund-policy" element={
              <RefundPolicy />
          } />
          <Route path="/:lang/quote" element={
              <Quote />
          } />
        </Routes>
        <Footer />
      </div>
    </HelmetProvider>
  );
}

export default App;
