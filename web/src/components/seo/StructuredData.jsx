import { Helmet } from 'react-helmet-async';
import { useTranslation } from 'react-i18next';

const StructuredData = ({ type = 'organization' }) => {
  const { i18n } = useTranslation();
  const currentLang = i18n.language || 'en';
  
  const baseUrl = 'https://web-labs.io';

  // Organization Schema
  const organizationSchema = {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "WebLabs",
    "legalName": "WebLabs Web Development Services",
    "url": baseUrl,
    "logo": `${baseUrl}/logo.png`,
    "description": "Professional web development services specializing in custom websites, e-commerce stores, and web applications.",
    "foundingDate": "2020",
    "email": "contact@web-labs.io",
    "telephone": "+49-XXX-XXXXXXX",
    "address": {
      "@type": "PostalAddress",
      "addressCountry": "DE",
      "addressLocality": "Your City",
      "postalCode": "XXXXX",
      "streetAddress": "Your Street"
    },
    "sameAs": [
      "https://www.linkedin.com/company/weblabs",
      "https://github.com/weblabs",
      "https://twitter.com/weblabs"
    ],
    "aggregateRating": {
      "@type": "AggregateRating",
      "ratingValue": "4.9",
      "ratingCount": "60",
      "bestRating": "5",
      "worstRating": "1"
    }
  };

  // Website Schema
  const websiteSchema = {
    "@context": "https://schema.org",
    "@type": "WebSite",
    "name": "WebLabs",
    "url": baseUrl,
    "description": "Professional web development services for businesses",
    "publisher": {
      "@type": "Organization",
      "name": "WebLabs"
    },
    "potentialAction": {
      "@type": "SearchAction",
      "target": {
        "@type": "EntryPoint",
        "urlTemplate": `${baseUrl}/search?q={search_term_string}`
      },
      "query-input": "required name=search_term_string"
    },
    "inLanguage": [currentLang === 'de' ? 'de-DE' : 'en-US']
  };

  // Service Schema
  const serviceSchema = {
    "@context": "https://schema.org",
    "@type": "Service",
    "serviceType": "Web Development",
    "provider": {
      "@type": "Organization",
      "name": "WebLabs",
      "url": baseUrl
    },
    "areaServed": {
      "@type": "Country",
      "name": ["Germany", "Austria", "Switzerland", "Europe"]
    },
    "hasOfferCatalog": {
      "@type": "OfferCatalog",
      "name": "Web Development Services",
      "itemListElement": [
        {
          "@type": "Offer",
          "itemOffered": {
            "@type": "Service",
            "name": "Custom Website Development",
            "description": "Professional custom website development with modern technologies"
          }
        },
        {
          "@type": "Offer",
          "itemOffered": {
            "@type": "Service",
            "name": "E-Commerce Development",
            "description": "Full-featured online stores with secure payment processing"
          }
        },
        {
          "@type": "Offer",
          "itemOffered": {
            "@type": "Service",
            "name": "Web Application Development",
            "description": "Custom web applications with user authentication and databases"
          }
        },
        {
          "@type": "Offer",
          "itemOffered": {
            "@type": "Service",
            "name": "Website Maintenance",
            "description": "Ongoing website maintenance and technical support"
          }
        }
      ]
    }
  };

  // BreadcrumbList Schema
  const breadcrumbSchema = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [
      {
        "@type": "ListItem",
        "position": 1,
        "name": "Home",
        "item": baseUrl
      },
      {
        "@type": "ListItem",
        "position": 2,
        "name": "Services",
        "item": `${baseUrl}/${currentLang}#services`
      },
      {
        "@type": "ListItem",
        "position": 3,
        "name": "Pricing",
        "item": `${baseUrl}/${currentLang}#pricing`
      }
    ]
  };

  // LocalBusiness Schema (uncomment if you have a physical location)
  // const localBusinessSchema = {
  //   "@context": "https://schema.org",
  //   "@type": "LocalBusiness",
  //   "name": "WebLabs",
  //   "image": `${baseUrl}/logo.png`,
  //   "url": baseUrl,
  //   "telephone": "+49-XXX-XXXXXXX",
  //   "email": "contact@web-labs.io",
  //   "priceRange": "€€",
  //   "address": {
  //     "@type": "PostalAddress",
  //     "streetAddress": "Your Street",
  //     "addressLocality": "Your City",
  //     "postalCode": "XXXXX",
  //     "addressCountry": "DE"
  //   },
  //   "geo": {
  //     "@type": "GeoCoordinates",
  //     "latitude": "XX.XXXX",
  //     "longitude": "XX.XXXX"
  //   },
  //   "openingHoursSpecification": [
  //     {
  //       "@type": "OpeningHoursSpecification",
  //       "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
  //       "opens": "09:00",
  //       "closes": "18:00"
  //     }
  //   ]
  // };

  const schemas = [
    organizationSchema,
    websiteSchema,
    serviceSchema,
    breadcrumbSchema
    // localBusinessSchema  // Add this if you have a physical location
  ];

  return (
    <Helmet>
      {schemas.map((schema, index) => (
        <script key={index} type="application/ld+json">
          {JSON.stringify(schema)}
        </script>
      ))}
    </Helmet>
  );
};

export default StructuredData;

