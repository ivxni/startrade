import React from 'react';
import { useTranslation } from 'react-i18next';
import styles from './RefundPolicy.module.scss';
import CleanBackground from '../../components/background-gradient/CleanBackground';

const RefundPolicy = () => {
  const { t } = useTranslation();

  const refundSections = t('refundPolicy.refund', { returnObjects: true });
  const cancellationSections = t('refundPolicy.cancellation', { returnObjects: true });
  const contactInfo = t('refundPolicy.contact', { returnObjects: true });

  const renderSection = (section) => {
    if (!section || typeof section !== 'object') return null;

    return (
      <div className={styles.RefundPolicy__section}>
        <h2>{section.title}</h2>
        {section.content && <p>{section.content}</p>}
        
        {section.reasons && Array.isArray(section.reasons) && (
          <ul>
            {section.reasons.map((reason, idx) => (
              <li key={idx}>{reason}</li>
            ))}
          </ul>
        )}
        
        {section.items && Array.isArray(section.items) && (
          <ul>
            {section.items.map((item, idx) => (
              <li key={idx}>{item}</li>
            ))}
          </ul>
        )}
        
        {section.steps && Array.isArray(section.steps) && (
          <ul>
            {section.steps.map((step, idx) => (
              <li key={idx}>{step}</li>
            ))}
          </ul>
        )}
        
        {section.cases && Array.isArray(section.cases) && (
          <ul>
            {section.cases.map((caseItem, idx) => (
              <li key={idx}>{caseItem}</li>
            ))}
          </ul>
        )}
        
        {section.note && <p><em>{section.note}</em></p>}
        {section.footer && <p><em>{section.footer}</em></p>}
      </div>
    );
  };

  return (
    <div className={styles.RefundPolicyPage}>
      <CleanBackground />
      <div className={styles.RefundPolicy}>
        <div className={styles.RefundPolicy__container}>
          <header className={styles.RefundPolicy__header}>
            <h1>{t('refundPolicy.title')}</h1>
            <p className={styles.RefundPolicy__lastUpdated}>
              {t('refundPolicy.lastUpdated')}
            </p>
          </header>

          <div className={styles.RefundPolicy__content}>
            {/* Refund Policy Section */}
            <section className={styles.RefundPolicy__mainSection}>
              <h2 className={styles.RefundPolicy__mainTitle}>{refundSections.title}</h2>
              
              {Object.entries(refundSections).map(([key, section]) => {
                if (key === 'title') return null;
                return <div key={key}>{renderSection(section)}</div>;
              })}
            </section>

            {/* Cancellation Policy Section */}
            <section className={styles.RefundPolicy__mainSection}>
              <h2 className={styles.RefundPolicy__mainTitle}>{cancellationSections.title}</h2>
              
              {Object.entries(cancellationSections).map(([key, section]) => {
                if (key === 'title') return null;
                return <div key={key}>{renderSection(section)}</div>;
              })}
            </section>

            {/* Contact Information */}
            {contactInfo && (
              <div className={styles.RefundPolicy__contact}>
                <h2>{contactInfo.title}</h2>
                <p>{contactInfo.content}</p>
                <ul>
                  <li>
                    <strong>Email:</strong> <a href={`mailto:${contactInfo.email}`}>{contactInfo.email}</a>
                  </li>
                  <li>
                    <strong>Phone:</strong> <a href={`tel:${contactInfo.phone}`}>{contactInfo.phone}</a>
                  </li>
                  <li>{contactInfo.subject}</li>
                </ul>
                <p><em>{contactInfo.responseTime}</em></p>
                <p>{contactInfo.footer}</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default RefundPolicy;

