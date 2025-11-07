import styles from "./Imprint.module.scss";
import CleanBackground from "../../components/background-gradient/CleanBackground";

const ImprintStarTrade = () => {
  return (
    <div className={styles.ImprintPage}>
      <div className={styles.Imprint}>
        <CleanBackground />
        <div className={styles.Imprint__container}>
          <div className={styles.Imprint__header}>
            <h1>Imprint (Impressum)</h1>
          </div>
          
          <div className={styles.Imprint__content}>
            {/* Legal Information */}
            <section>
              <h2>Legal Information</h2>
              <p>Information in accordance with Section 5 of the German Telemedia Act (TMG § 5)</p>
              <div className={styles.Imprint__contact}>
                <p><strong>StarTrade</strong></p>
                <p>Kastanienallee 17</p>
                <p>71638 Ludwigsburg</p>
                <p>Germany</p>
              </div>
            </section>

            {/* Contact */}
            <section>
              <h3>Contact</h3>
              <div className={styles.Imprint__contact}>
                <p><strong>Email:</strong> info@startrade.ai</p>
                <p><strong>Support:</strong> support@startrade.ai</p>
                <p><strong>Phone:</strong> +49 152 21549784</p>
              </div>
            </section>

            {/* Authorized Representative */}
            <section>
              <h3>Authorized Representative</h3>
              <p>Responsible for content according to § 55 Para. 2 German Interstate Broadcasting Treaty (RStV)</p>
              <div className={styles.Imprint__contact}>
                <p>[Company Owner/Managing Director Name]</p>
              </div>
            </section>

            {/* VAT ID */}
            <section>
              <h3>VAT Identification Number</h3>
              <p>VAT ID according to § 27a of the German VAT Act (UStG):</p>
              <p><strong>DE[Your VAT Number]</strong></p>
              <p style={{ fontSize: '0.9em', color: '#666', fontStyle: 'italic' }}>
                (If you have a VAT ID, add it here)
              </p>
            </section>

            {/* EU Dispute Resolution */}
            <section>
              <h3>EU Online Dispute Resolution</h3>
              <p>
                The European Commission provides a platform for online dispute resolution (ODR):
              </p>
              <p>
                <a href="https://ec.europa.eu/consumers/odr" target="_blank" rel="noopener noreferrer" style={{ color: '#d4d4d4', textDecoration: 'underline' }}>
                  https://ec.europa.eu/consumers/odr
                </a>
              </p>
              <p style={{ marginTop: '15px' }}>
                We are not obligated and not willing to participate in dispute resolution proceedings before a consumer arbitration board.
              </p>
            </section>

            {/* Liability for Content */}
            <section>
              <h3>Liability for Content</h3>
              <p>
                As a service provider, we are responsible for our own content on this platform in accordance with general laws pursuant to § 7 Para. 1 TMG.
              </p>
              <p>
                However, according to §§ 8 to 10 TMG, we are not obligated to monitor transmitted or stored third-party information or to investigate circumstances that indicate illegal activity.
              </p>
              <p>
                Obligations to remove or block the use of information in accordance with general laws remain unaffected. Liability in this regard is only possible from the time of knowledge of a specific infringement. Upon becoming aware of corresponding legal violations, we will remove this content immediately.
              </p>
            </section>

            {/* Liability for Links */}
            <section>
              <h3>Liability for Links</h3>
              <p>
                Our platform contains links to external third-party websites over whose content we have no influence. Therefore, we cannot assume any liability for this third-party content.
              </p>
              <p>
                The respective provider or operator of the pages is always responsible for the content of the linked pages. The linked pages were checked for possible legal violations at the time of linking. Illegal content was not recognizable at the time of linking.
              </p>
              <p>
                However, permanent monitoring of the content of the linked pages is not reasonable without concrete evidence of an infringement. Upon becoming aware of legal violations, we will remove such links immediately.
              </p>
            </section>

            {/* Copyright */}
            <section>
              <h3>Copyright</h3>
              <p>
                The content and works created by the site operators on this platform are subject to German copyright law. Duplication, processing, distribution, and any form of commercialization of such material beyond the scope of copyright law require the written consent of the respective author or creator.
              </p>
              <p>
                Downloads and copies of this platform are only permitted for private, non-commercial use. Insofar as the content on this site was not created by the operator, the copyrights of third parties are respected. In particular, third-party content is marked as such.
              </p>
              <p>
                Should you nevertheless become aware of a copyright infringement, please inform us accordingly. Upon becoming aware of legal violations, we will remove such content immediately.
              </p>
            </section>

            {/* Trading Risk Disclaimer */}
            <section>
              <div style={{ background: 'rgba(216, 59, 1, 0.15)', padding: '20px', borderRadius: '8px', border: '2px solid #d83b01', marginTop: '30px' }}>
                <h3 style={{ color: '#d4d4d4', marginTop: 0 }}>⚠️ Trading Risk Disclaimer</h3>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>
                  StarTrade provides automated trading signals and bot automation. We are NOT:
                </p>
                <ul style={{ color: '#d4d4d4' }}>
                  <li>A licensed broker or financial institution</li>
                  <li>A financial advisor</li>
                  <li>Regulated by BaFin or financial authorities</li>
                </ul>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>
                  Trading involves substantial risk of loss. Past performance does not guarantee future results. You are solely responsible for all trading decisions and losses.
                </p>
              </div>
            </section>

            {/* Data Protection */}
            <section style={{ marginTop: '30px' }}>
              <h3>Data Protection</h3>
              <p>
                For information on how we handle your personal data, please refer to our <a href="/privacy-policy" style={{ color: '#d4d4d4', textDecoration: 'underline' }}>Privacy Policy</a>.
              </p>
              <p>
                We process personal data in accordance with the EU General Data Protection Regulation (GDPR) and German Federal Data Protection Act (BDSG).
              </p>
            </section>

            {/* Technology Disclaimer */}
            <section>
              <h3>Technology & Service Disclaimer</h3>
              <p>
                StarTrade uses artificial intelligence and machine learning algorithms to generate trading signals. These signals are based on historical data analysis and technical patterns. 
              </p>
              <p style={{ fontWeight: 'bold', color: '#dc3545' }}>
                AI predictions are not infallible and past performance does not guarantee future results. All trading involves risk.
              </p>
              <p>
                We make no representations or warranties regarding the accuracy, reliability, or profitability of our signals. Users must conduct their own due diligence and risk assessment before trading.
              </p>
            </section>

            {/* Third-Party Services */}
            <section>
              <h3>Third-Party Services & Integrations</h3>
              <p>StarTrade integrates with third-party services including:</p>
              <ul>
                <li><strong>MT5 Brokers:</strong> For trade execution (subject to broker's terms)</li>
                <li><strong>Stripe:</strong> For payment processing (stripe.com/privacy)</li>
                <li><strong>Cloud Hosting:</strong> Vercel, AWS (for platform infrastructure)</li>
                <li><strong>Analytics:</strong> Google Analytics (for usage statistics)</li>
              </ul>
              <p>
                We are not responsible for the actions, policies, or service quality of these third-party providers. Users should review their respective terms and privacy policies.
              </p>
            </section>

            {/* Modification of Platform */}
            <section>
              <h3>Modification of Platform & Services</h3>
              <p>
                We reserve the right to modify, suspend, or discontinue any aspect of the StarTrade platform at any time without prior notice. We are not liable for any modifications or interruptions to the service.
              </p>
              <p>
                Material changes affecting pricing or core features will be communicated to active subscribers via email.
              </p>
            </section>

            {/* Jurisdiction Notice */}
            <section style={{ marginTop: '30px' }}>
              <div style={{ background: 'rgba(38, 38, 38, 0.6)', padding: '20px', borderRadius: '8px', border: '1px solid #404040' }}>
                <h3 style={{ color: '#d4d4d4', marginTop: 0 }}>Jurisdiction Notice</h3>
                <p style={{ color: '#d4d4d4' }}>
                  StarTrade operates under German law. All legal disputes are subject to the exclusive jurisdiction of courts in Ludwigsburg, Germany.
                </p>
                <p style={{ color: '#d4d4d4' }}>
                  Our services may not be available or legal in all jurisdictions. It is the user's responsibility to ensure compliance with local laws and regulations regarding automated trading and forex services.
                </p>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>
                  Restricted Jurisdictions: United States, sanctioned countries, and jurisdictions where forex trading is prohibited.
                </p>
              </div>
            </section>

            {/* Contact for Legal Matters */}
            <section style={{ marginTop: '30px', paddingTop: '20px', borderTop: '2px solid #dee2e6' }}>
              <h3>Contact for Legal Matters</h3>
              <p>For legal inquiries, compliance questions, or notice of legal violations:</p>
              <div className={styles.Imprint__contact}>
                <p><strong>Email:</strong> legal@startrade.ai</p>
                <p><strong>Mail:</strong> StarTrade Legal Department<br/>Kastanienallee 17<br/>71638 Ludwigsburg<br/>Germany</p>
                <p><strong>Phone:</strong> +49 152 21549784</p>
              </div>
            </section>

            {/* Last Updated */}
            <section style={{ marginTop: '40px', paddingTop: '20px', borderTop: '2px solid #dee2e6' }}>
              <p style={{ fontSize: '0.9em', color: '#666', textAlign: 'center' }}>
                This Imprint was last updated: November 2025
              </p>
            </section>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ImprintStarTrade;

