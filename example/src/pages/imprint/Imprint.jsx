import styles from "./Imprint.module.scss";
import CleanBackground from "../../components/background-gradient/CleanBackground";
import { useTranslation } from "react-i18next";

const Imprint = () => {
  const { t } = useTranslation();
  const sections = t('imprint.sections', { returnObjects: true });

  return (
    <div className={styles.ImprintPage}>
      <div className={styles.Imprint}>
        <CleanBackground />
        <div className={styles.Imprint__container}>
          <div className={styles.Imprint__header}>
            <h1>{t('imprint.title')}</h1>
          </div>
          
          <div className={styles.Imprint__content}>
            {/* Legal Information */}
            <section>
              <h2>{sections.legal.title}</h2>
              {sections.legal.content && <p>{sections.legal.content}</p>}
              <div className={styles.Imprint__contact}>
                <p><strong>{sections.company.name}</strong></p>
                <p>{sections.company.address}</p>
                <p>{sections.company.city}</p>
                <p>{sections.company.country}</p>
              </div>
            </section>

            {/* Contact */}
            <section>
              <h3>{sections.contact.title}</h3>
              <div className={styles.Imprint__contact}>
                <p><strong>E-Mail:</strong> {sections.contact.email}</p>
                <p><strong>{t('imprint.sections.contact.title') === 'Contact' ? 'Phone' : 'Telefon'}:</strong> {sections.contact.phone}</p>
              </div>
            </section>

            {/* VAT ID */}
            <section>
              <h3>{sections.vat.title}</h3>
              <p>{sections.vat.content}</p>
              <p><strong>{sections.vat.number}</strong></p>
            </section>

            {/* Responsible for Content */}
            <section>
              <h3>{sections.responsible.title}</h3>
              <p>{sections.responsible.content}</p>
              <div className={styles.Imprint__contact}>
                <p><strong>{sections.company.name}</strong></p>
                <p>{sections.company.address}</p>
                <p>{sections.company.city}</p>
              </div>
            </section>

            {/* EU Dispute Resolution */}
            <section>
              <h3>{sections.dispute.title}</h3>
              <p>{sections.dispute.content}</p>
              <p>
                <a 
                  href={sections.dispute.link} 
                  target="_blank" 
                  rel="noopener noreferrer" 
                  style={{color: '#fff', textDecoration: 'underline'}}
                >
                  {sections.dispute.link}
                </a>
              </p>
              <p>{sections.dispute.footer}</p>
            </section>

            {/* Consumer Dispute Resolution */}
            <section>
              <h3>{sections.consumerDispute.title}</h3>
              <p>{sections.consumerDispute.content}</p>
            </section>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Imprint;
