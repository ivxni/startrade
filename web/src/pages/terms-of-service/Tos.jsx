import styles from "./Tos.module.scss";
import CleanBackground from "../../components/background-gradient/CleanBackground";
import { useTranslation } from "react-i18next";

const Tos = () => {
  const { t } = useTranslation();
  const sections = t('termsOfService.sections', { returnObjects: true });

  return (
    <div className={styles.TosPage}>
      <div className={styles.Tos}>
        <CleanBackground />
        <div className={styles.Tos__container}>
          <div className={styles.Tos__header}>
            <h1>{t('termsOfService.title')}</h1>
            <p className={styles.Tos__lastUpdated}>{t('termsOfService.lastUpdated')}</p>
          </div>
          
          <div className={styles.Tos__content}>
            {/* Introduction */}
            <section className={styles.Tos__section}>
              <h2>{sections.introduction.title}</h2>
              <p>{sections.introduction.content}</p>
            </section>

            {/* Services */}
            <section className={styles.Tos__section}>
              <h2>{sections.services.title}</h2>
              <p>{sections.services.content}</p>
              <ul>
                {sections.services.items.map((item, index) => (
                  <li key={index}>{item}</li>
                ))}
              </ul>
            </section>

            {/* Project Scope */}
            <section className={styles.Tos__section}>
              <h2>{sections.projectScope.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.projectScope.content}</p>
            </section>

            {/* Payment */}
            <section className={styles.Tos__section}>
              <h2>{sections.payment.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.payment.content}</p>
            </section>

            {/* Client Responsibilities */}
            <section className={styles.Tos__section}>
              <h2>{sections.clientResponsibilities.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.clientResponsibilities.content}</p>
            </section>

            {/* Intellectual Property */}
            <section className={styles.Tos__section}>
              <h2>{sections.intellectualProperty.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.intellectualProperty.content}</p>
            </section>

            {/* Warranty */}
            <section className={styles.Tos__section}>
              <h2>{sections.warranty.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.warranty.content}</p>
            </section>

            {/* Confidentiality */}
            <section className={styles.Tos__section}>
              <h2>{sections.confidentiality.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.confidentiality.content}</p>
            </section>

            {/* Liability */}
            <section className={styles.Tos__section}>
              <h2>{sections.liability.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.liability.content}</p>
            </section>

            {/* Termination */}
            <section className={styles.Tos__section}>
              <h2>{sections.termination.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.termination.content}</p>
            </section>

            {/* Refunds */}
            <section className={styles.Tos__section}>
              <h2>{sections.refunds.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.refunds.content}</p>
            </section>

            {/* Data Protection */}
            <section className={styles.Tos__section}>
              <h2>{sections.dataProtection.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.dataProtection.content}</p>
            </section>

            {/* Governing Law */}
            <section className={styles.Tos__section}>
              <h2>{sections.governingLaw.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.governingLaw.content}</p>
            </section>

            {/* Changes */}
            <section className={styles.Tos__section}>
              <h2>{sections.changes.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.changes.content}</p>
            </section>

            {/* Contact */}
            <section className={styles.Tos__section}>
              <h2>{sections.contact.title}</h2>
              <p>{sections.contact.content}</p>
              <div className={styles.Tos__contact}>
                <p><strong>Email:</strong> {sections.contact.email}</p>
                <p><strong>Phone:</strong> {sections.contact.phone}</p>
                <p><strong>Address:</strong> {sections.contact.address}</p>
              </div>
            </section>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Tos;
