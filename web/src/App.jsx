import { Routes, Route, Navigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useEffect } from 'react';
import { HelmetProvider } from 'react-helmet-async';

import HomeNew from './pages/home/HomeNew';
import Header from './components/header/Header';
import FooterNew from './components/footer/FooterNew';
import Imprint from './pages/imprint/Imprint';
import Tos from './pages/terms-of-service/Tos';
import PrivacyPolicy from './pages/privacy-policy/PrivacyPolicy';
import RefundPolicy from './pages/refund-policy/RefundPolicy';
import Quote from './pages/quote/Quote';
import LoginNew from './pages/auth/LoginNew';
import RegisterNew from './pages/auth/RegisterNew';
import DashboardNew from './pages/dashboard/DashboardNew';
import DashboardPricing from './pages/dashboard/DashboardPricing';
import ProductDetails from './pages/dashboard/ProductDetails';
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
              <HomeNew />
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
          <Route path="/:lang/login" element={
              <LoginNew />
          } />
          <Route path="/:lang/register" element={
              <RegisterNew />
          } />
          <Route path="/:lang/dashboard" element={
              <DashboardNew />
          } />
          <Route path="/:lang/dashboard/pricing" element={
              <DashboardPricing />
          } />
          <Route path="/:lang/dashboard/product/:planId" element={
              <ProductDetails />
          } />
        </Routes>
        <FooterNew />
      </div>
    </HelmetProvider>
  );
}

export default App;
