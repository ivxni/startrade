import styles from "./PrivacyPolicy.module.scss";
import CleanBackground from "../../components/background-gradient/CleanBackground";
import { useTranslation } from "react-i18next";

const PrivacyPolicy = () => {
  const { t } = useTranslation();
  const sections = t('privacyPolicy.sections', { returnObjects: true });

  return (
    <div className={styles.PrivacyPolicyPage}>
      <div className={styles.PrivacyPolicy}>
        <CleanBackground />
        <div className={styles.PrivacyPolicy__container}>
          <div className={styles.PrivacyPolicy__header}>
            <h1>{t('privacyPolicy.title')}</h1>
            <p className={styles.PrivacyPolicy__lastUpdated}>{t('privacyPolicy.lastUpdated')}</p>
          </div>
          
          <div className={styles.PrivacyPolicy__content}>
            {/* Introduction */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.introduction.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.introduction.content}</p>
            </section>

            {/* Data Controller */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.dataController.title}</h2>
              <p>{sections.dataController.content}</p>
              <div className={styles.PrivacyPolicy__contact}>
                <p><strong>{sections.dataController.company}</strong></p>
                <p>{sections.dataController.address}</p>
                <p>{sections.dataController.email}</p>
                <p>{sections.dataController.phone}</p>
              </div>
            </section>

            {/* Data Collection */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.dataCollection.title}</h2>
              <p>{sections.dataCollection.content}</p>
              
              <h3>{sections.dataCollection.personal.title}</h3>
              <ul>
                {sections.dataCollection.personal.items.map((item, index) => (
                  <li key={index}>{item}</li>
                ))}
              </ul>

              <h3>{sections.dataCollection.technical.title}</h3>
              <ul>
                {sections.dataCollection.technical.items.map((item, index) => (
                  <li key={index}>{item}</li>
                ))}
              </ul>
            </section>

            {/* Legal Basis */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.legalBasis.title}</h2>
              <p>{sections.legalBasis.content}</p>
              <ul>
                {sections.legalBasis.items.map((item, index) => (
                  <li key={index}>{item}</li>
                ))}
              </ul>
            </section>

            {/* How We Use */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.howWeUse.title}</h2>
              <p>{sections.howWeUse.content}</p>
              <ul>
                {sections.howWeUse.items.map((item, index) => (
                  <li key={index}>{item}</li>
                ))}
              </ul>
            </section>

            {/* Data Sharing */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.dataSharing.title}</h2>
              <p>{sections.dataSharing.content}</p>
              
              <h3>{sections.dataSharing.serviceProviders.title}</h3>
              <p>{sections.dataSharing.serviceProviders.content}</p>
              <ul>
                {sections.dataSharing.serviceProviders.items.map((item, index) => (
                  <li key={index}>{item}</li>
                ))}
              </ul>

              <h3>{sections.dataSharing.legal.title}</h3>
              <p>{sections.dataSharing.legal.content}</p>
              <ul>
                {sections.dataSharing.legal.items.map((item, index) => (
                  <li key={index}>{item}</li>
                ))}
              </ul>
            </section>

            {/* Data Retention */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.dataRetention.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.dataRetention.content}</p>
            </section>

            {/* Your Rights */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.yourRights.title}</h2>
              <p>{sections.yourRights.content}</p>
              <ul>
                {sections.yourRights.items.map((item, index) => (
                  <li key={index}>{item}</li>
                ))}
              </ul>
              <p className={styles.PrivacyPolicy__footer}>{sections.yourRights.footer}</p>
            </section>

            {/* Cookies */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.cookies.title}</h2>
              <p>{sections.cookies.content}</p>
              
              <h3>{sections.cookies.essential.title}</h3>
              <p>{sections.cookies.essential.content}</p>

              <h3>{sections.cookies.analytics.title}</h3>
              <p>{sections.cookies.analytics.content}</p>

              <h3>{sections.cookies.preferences.title}</h3>
              <p>{sections.cookies.preferences.content}</p>

              <p className={styles.PrivacyPolicy__footer}>{sections.cookies.footer}</p>
            </section>

            {/* Security */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.security.title}</h2>
              <p>{sections.security.content}</p>
              <ul>
                {sections.security.items.map((item, index) => (
                  <li key={index}>{item}</li>
                ))}
              </ul>
              <p className={styles.PrivacyPolicy__footer}>{sections.security.footer}</p>
            </section>

            {/* International Transfers */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.internationalTransfers.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.internationalTransfers.content}</p>
            </section>

            {/* Children's Privacy */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.childrenPrivacy.title}</h2>
              <p>{sections.childrenPrivacy.content}</p>
            </section>

            {/* Third Party Links */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.thirdPartyLinks.title}</h2>
              <p>{sections.thirdPartyLinks.content}</p>
            </section>

            {/* Changes */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.changes.title}</h2>
              <p style={{ whiteSpace: 'pre-line' }}>{sections.changes.content}</p>
            </section>

            {/* Contact */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.contact.title}</h2>
              <p>{sections.contact.content}</p>
              <div className={styles.PrivacyPolicy__contact}>
                <p><strong>Email:</strong> {sections.contact.email}</p>
                <p><strong>Phone:</strong> {sections.contact.phone}</p>
                <p><strong>Address:</strong> {sections.contact.address}</p>
                <p><strong>{sections.contact.dpo}</strong></p>
              </div>
            </section>

            {/* Supervisory Authority */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>{sections.supervisoryAuthority.title}</h2>
              <p>{sections.supervisoryAuthority.content}</p>
              <div className={styles.PrivacyPolicy__contact}>
                <p><strong>{sections.supervisoryAuthority.name}</strong></p>
                <p>{sections.supervisoryAuthority.address}</p>
                <p>{sections.supervisoryAuthority.website}</p>
              </div>
            </section>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PrivacyPolicy;
