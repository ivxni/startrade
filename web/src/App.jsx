import { Routes, Route } from 'react-router-dom';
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
import DashboardProfessional from './pages/dashboard/DashboardProfessional';
import DashboardPricing from './pages/dashboard/DashboardPricing';
import ProductDetails from './pages/dashboard/ProductDetails';
import PaymentSuccess from './pages/payment/PaymentSuccess';
import PaymentCancel from './pages/payment/PaymentCancel';
import ScrollToTop from './components/ScrollToTop';
import StructuredData from './components/seo/StructuredData';
import CookieConsent from './components/CookieConsent/CookieConsent';

import './styles/main.scss';

function App() {
  return (
    <HelmetProvider>
      <div className="App">
        <StructuredData />
        <ScrollToTop />
        <CookieConsent />
        <Header />
        <Routes>
          <Route path="/" element={<HomeNew />} />
          <Route path="/imprint" element={
              <Imprint />
          } />
          <Route path="/terms-of-service" element={
              <Tos />
          } />
          <Route path="/privacy-policy" element={
              <PrivacyPolicy />
          } />
          <Route path="/refund-policy" element={
              <RefundPolicy />
          } />
          <Route path="/quote" element={
              <Quote />
          } />
          <Route path="/login" element={
              <LoginNew />
          } />
          <Route path="/register" element={
              <RegisterNew />
          } />
          <Route path="/dashboard" element={
              <DashboardProfessional />
          } />
          <Route path="/dashboard/pricing" element={
              <DashboardPricing />
          } />
          <Route path="/dashboard/product/:planId" element={
              <ProductDetails />
          } />
          <Route path="/payment/success" element={
              <PaymentSuccess />
          } />
          <Route path="/payment/cancel" element={
              <PaymentCancel />
          } />
        </Routes>
        <FooterNew />
      </div>
    </HelmetProvider>
  );
}

export default App;
