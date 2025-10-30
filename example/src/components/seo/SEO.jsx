import { Helmet } from 'react-helmet-async';
import { useTranslation } from 'react-i18next';
import { useLocation } from 'react-router-dom';

const SEO = ({ 
  title, 
  description, 
  keywords,
  image,
  type = 'website',
  article = false,
  noindex = false
}) => {
  const { i18n } = useTranslation();
  const location = useLocation();
  const currentLang = i18n.language || 'en';
  
  const baseUrl = 'https://web-labs.io';
  const currentUrl = `${baseUrl}${location.pathname}`;
  const defaultImage = `${baseUrl}/og-image.png`;
  
  const siteTitle = 'WebLabs - Professional Web Development Services';
  const fullTitle = title ? `${title} | WebLabs` : siteTitle;
  
  const defaultDescription = 'Professional web development services. We build lightning-fast, conversion-optimized websites and e-commerce stores. From concept to launch in 1-4 weeks.';
  const metaDescription = description || defaultDescription;
  
  const defaultKeywords = 'web development, website design, e-commerce, web applications, React, Next.js, professional websites, web design services, custom web development';
  const metaKeywords = keywords || defaultKeywords;
  
  const ogImage = image || defaultImage;

  return (
    <Helmet>
      {/* Primary Meta Tags */}
      <html lang={currentLang} />
      <title>{fullTitle}</title>
      <meta name="title" content={fullTitle} />
      <meta name="description" content={metaDescription} />
      <meta name="keywords" content={metaKeywords} />
      
      {/* Robots */}
      {noindex ? (
        <meta name="robots" content="noindex, nofollow" />
      ) : (
        <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
      )}
      
      {/* Canonical URL */}
      <link rel="canonical" href={currentUrl} />
      
      {/* Language Alternates */}
      <link rel="alternate" hrefLang="en" href={`${baseUrl}/en${location.pathname.replace(/^\/(en|de)/, '')}`} />
      <link rel="alternate" hrefLang="de" href={`${baseUrl}/de${location.pathname.replace(/^\/(en|de)/, '')}`} />
      <link rel="alternate" hrefLang="x-default" href={`${baseUrl}/en${location.pathname.replace(/^\/(en|de)/, '')}`} />
      
      {/* Open Graph / Facebook */}
      <meta property="og:type" content={type} />
      <meta property="og:url" content={currentUrl} />
      <meta property="og:title" content={fullTitle} />
      <meta property="og:description" content={metaDescription} />
      <meta property="og:image" content={ogImage} />
      <meta property="og:image:alt" content={title || 'WebLabs'} />
      <meta property="og:site_name" content="WebLabs" />
      <meta property="og:locale" content={currentLang === 'de' ? 'de_DE' : 'en_US'} />
      <meta property="og:locale:alternate" content={currentLang === 'de' ? 'en_US' : 'de_DE'} />
      
      {/* Twitter */}
      <meta name="twitter:card" content="summary_large_image" />
      <meta name="twitter:url" content={currentUrl} />
      <meta name="twitter:title" content={fullTitle} />
      <meta name="twitter:description" content={metaDescription} />
      <meta name="twitter:image" content={ogImage} />
      <meta name="twitter:image:alt" content={title || 'WebLabs'} />
      
      {/* Article Meta (if blog post) */}
      {article && (
        <>
          <meta property="article:published_time" content={article.publishedTime} />
          <meta property="article:modified_time" content={article.modifiedTime} />
          <meta property="article:author" content={article.author} />
        </>
      )}
      
      {/* Additional SEO */}
      <meta name="author" content="WebLabs" />
      <meta name="theme-color" content="#000000" />
      <meta name="format-detection" content="telephone=no" />
      
      {/* Favicon */}
      <link rel="icon" type="image/x-icon" href="/favicon.ico" />
      <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png" />
      <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png" />
      <link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png" />
    </Helmet>
  );
};

export default SEO;

