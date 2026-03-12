import styles from "./PrivacyPolicy.module.scss";
import CleanBackground from "../../components/background-gradient/CleanBackground";

const PrivacyPolicyStarTrade = () => {
  return (
    <div className={styles.PrivacyPolicyPage}>
      <div className={styles.PrivacyPolicy}>
        <CleanBackground />
        <div className={styles.PrivacyPolicy__container}>
          <div className={styles.PrivacyPolicy__header}>
            <h1>Privacy Policy</h1>
            <p className={styles.PrivacyPolicy__lastUpdated}>Last Updated: November 2025</p>
          </div>
          
          <div className={styles.PrivacyPolicy__content}>
            {/* Section 1 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>1. Introduction & Controller Information</h2>
              <p>
                StarTrade ('we', 'us', 'our') is committed to protecting your privacy and personal data. This Privacy Policy explains how we collect, use, process, disclose, and safeguard your information in compliance with the EU General Data Protection Regulation (GDPR) and German Federal Data Protection Act (BDSG).
              </p>
              <p>
                By using StarTrade, you consent to the data practices described in this policy. If you do not agree, you must not use our services.
              </p>
              
              <div style={{ background: '#d1ecf1', padding: '20px', borderRadius: '8px', marginTop: '20px', border: '2px solid #17a2b8' }}>
                <h3 style={{ color: '#0c5460', marginTop: 0 }}>Data Controller</h3>
                <p style={{ color: '#0c5460' }}>The data controller responsible for your personal data is:</p>
                <div style={{ color: '#0c5460' }}>
                  <p><strong>StarTrade</strong></p>
                  <p>Kastanienallee 17, 71638 Ludwigsburg, Germany</p>
                  <p><strong>Email:</strong> contact@startrade.app</p>
                </div>
              </div>
            </section>

            {/* Section 2 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>2. Information We Collect</h2>
              <p>We collect the following categories of information:</p>
              
              <h3>2.1 Account & Identity Data</h3>
              <ul>
                <li>Name and email address</li>
                <li>Username and encrypted password</li>
                <li>Phone number (if provided)</li>
                <li>Country of residence</li>
                <li>Date of birth (for age verification)</li>
                <li>Account preferences and settings</li>
              </ul>

              <h3>2.2 Trading & Broker Data</h3>
              <ul>
                <li>MT5 broker name and account number (encrypted)</li>
                <li>MT5 API credentials (stored securely, never shared)</li>
                <li>Trading history and performance metrics</li>
                <li>Bot configuration and risk settings</li>
                <li>Active positions and order history</li>
                <li>Trading preferences and strategies selected</li>
              </ul>
              <div style={{ background: '#fff3cd', padding: '15px', borderRadius: '8px', marginTop: '10px' }}>
                <p style={{ color: '#856404', margin: 0, fontWeight: 'bold' }}>
                  ⚠️ IMPORTANT: We do NOT have access to your funds. We only connect to your broker's API to execute trades. Your money remains with your broker.
                </p>
              </div>

              <h3>2.3 Payment & Subscription Information</h3>
              <ul>
                <li>Billing name and address</li>
                <li>Payment method (last 4 digits of card, stored by Stripe)</li>
                <li>Subscription plan and billing cycle (weekly, monthly, yearly)</li>
                <li>Subscription status (active, cancelled, expired)</li>
                <li>Transaction history and invoices</li>
                <li>Stripe Customer ID for subscription management</li>
                <li>VAT/Tax ID (if provided)</li>
              </ul>
              <p style={{ fontStyle: 'italic', color: '#666' }}>
                Note: All payment processing is handled by Stripe (PCI-DSS Level 1 certified). We never store complete credit card numbers or CVV codes. Subscription management (cancellations, updates) is performed through the Stripe Customer Portal.
              </p>

              <h3>2.4 Technical & Usage Data</h3>
              <ul>
                <li>IP address and geolocation (country/city)</li>
                <li>Browser type, version, and device information</li>
                <li>Operating system and screen resolution</li>
                <li>Pages visited and time spent on platform</li>
                <li>Features used and bot activity logs</li>
                <li>Error logs and crash reports</li>
                <li>Cookies and tracking pixels</li>
              </ul>

              <h3>2.5 Communications Data</h3>
              <ul>
                <li>Support tickets and correspondence</li>
                <li>Feedback and survey responses</li>
                <li>Email marketing interactions (opens, clicks)</li>
                <li>Live chat messages</li>
              </ul>
            </section>

            {/* Section 3 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>3. Legal Basis for Processing (GDPR Article 6)</h2>
              <p>We process your personal data based on the following legal grounds:</p>
              
              <div style={{ marginTop: '20px' }}>
                <h3>Contract Performance (Art. 6(1)(b) GDPR)</h3>
                <p>To provide our AI trading signal and bot automation services as per our Terms of Service.</p>

                <h3>Consent (Art. 6(1)(a) GDPR)</h3>
                <p>For marketing communications, non-essential cookies, and broker API access. You can withdraw consent anytime.</p>

                <h3>Legitimate Interest (Art. 6(1)(f) GDPR)</h3>
                <p>To improve our services, prevent fraud, ensure platform security, and analyze usage patterns.</p>

                <h3>Legal Obligation (Art. 6(1)(c) GDPR)</h3>
                <p>To comply with German tax law (AO), anti-money laundering regulations (GwG), and data retention requirements.</p>
              </div>
            </section>

            {/* Section 4 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>4. How We Use Your Information</h2>
              <p>We use collected data for the following purposes:</p>
              <ul>
                <li>Providing and operating the StarTrade platform and services</li>
                <li>Executing automated trades via MT5 broker integration</li>
                <li>Generating AI-powered trading signals and analysis</li>
                <li>Processing recurring subscription payments and billing through Stripe</li>
                <li>Managing subscription lifecycle (activation, renewal, cancellation)</li>
                <li>Creating and managing Stripe Customer Portal sessions for subscription management</li>
                <li>Sending service-related notifications (trade executions, risk alerts, payment confirmations)</li>
                <li>Providing customer support and responding to inquiries</li>
                <li>Improving our AI algorithms and platform features (anonymized data)</li>
                <li>Detecting and preventing fraud, security threats, and subscription abuse</li>
                <li>Complying with legal obligations and regulatory requirements</li>
                <li>Sending marketing emails (opt-out available)</li>
                <li>Analyzing platform usage and user behavior for optimization</li>
                <li>Enforcing our Terms of Service and policies</li>
              </ul>
              <p style={{ fontStyle: 'italic', color: '#666', marginTop: '15px' }}>
                Note: Subscription data (plan type, billing cycle, payment history) is stored to provide continuous service access and for compliance with tax and accounting regulations.
              </p>
            </section>

            {/* Section 5 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>5. Data Sharing & Third-Party Disclosures</h2>
              <p style={{ fontWeight: 'bold' }}>We do NOT sell your personal data.</p>
              <p>We share data only with:</p>

              <h3>5.1 Service Providers (GDPR Art. 28 Processors)</h3>
              <p>We work with trusted third-party processors under strict data protection agreements:</p>
              
              <div style={{ marginLeft: '20px' }}>
                <p><strong>Stripe</strong> - Payment processing (USA, GDPR-compliant with SCCs)</p>
                <p><strong>Vercel / AWS</strong> - Hosting and infrastructure (EU/USA, GDPR-compliant)</p>
                <p><strong>SendGrid / Mailchimp</strong> - Email delivery (USA, GDPR-compliant with SCCs)</p>
                <p><strong>Google Analytics</strong> - Website analytics with IP anonymization (USA)</p>
                <p><strong>Sentry / LogRocket</strong> - Error tracking (USA, GDPR-compliant)</p>
              </div>

              <h3>5.2 Your Broker (MT5 Provider)</h3>
              <p>
                With your explicit consent, we connect to your broker's MT5 API to execute trades automatically, retrieve account balance, and monitor performance. We do NOT share your StarTrade data with brokers.
              </p>

              <h3>5.3 Legal & Regulatory Disclosures</h3>
              <p>We may disclose your information when required by law:</p>
              <ul>
                <li>Compliance with court orders, subpoenas, or legal processes</li>
                <li>Response to lawful requests by government authorities</li>
                <li>Enforcement of our Terms of Service</li>
                <li>Protection of rights, safety, and security</li>
                <li>Prevention of fraud, money laundering, or illegal activities</li>
                <li>Cooperation with law enforcement investigations</li>
              </ul>

              <h3>5.4 Business Transfers</h3>
              <p>
                If StarTrade is acquired, merged, or sells assets, your information may be transferred to the new entity. You will be notified via email.
              </p>
            </section>

            {/* Section 6 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>6. Data Retention Periods</h2>
              <p>We retain your data only as long as necessary. Specific retention periods:</p>
              
              <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '15px' }}>
                <thead>
                  <tr style={{ background: '#f8f9fa', borderBottom: '2px solid #dee2e6' }}>
                    <th style={{ padding: '12px', textAlign: 'left', borderRight: '1px solid #dee2e6' }}>Data Category</th>
                    <th style={{ padding: '12px', textAlign: 'left' }}>Retention Period</th>
                  </tr>
                </thead>
                <tbody>
                  <tr style={{ borderBottom: '1px solid #dee2e6' }}>
                    <td style={{ padding: '12px', borderRight: '1px solid #dee2e6' }}>Active account data</td>
                    <td style={{ padding: '12px' }}>Duration of account + 30 days after cancellation</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid #dee2e6' }}>
                    <td style={{ padding: '12px', borderRight: '1px solid #dee2e6' }}>Trading history & performance</td>
                    <td style={{ padding: '12px' }}>3 years after account closure</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid #dee2e6' }}>
                    <td style={{ padding: '12px', borderRight: '1px solid #dee2e6' }}>Financial records & invoices</td>
                    <td style={{ padding: '12px' }}>10 years (German tax law - AO § 147)</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid #dee2e6' }}>
                    <td style={{ padding: '12px', borderRight: '1px solid #dee2e6' }}>Subscription history & upgrades</td>
                    <td style={{ padding: '12px' }}>Duration of account + 3 years for compliance</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid #dee2e6' }}>
                    <td style={{ padding: '12px', borderRight: '1px solid #dee2e6' }}>Marketing communications</td>
                    <td style={{ padding: '12px' }}>Until you unsubscribe or request deletion</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid #dee2e6' }}>
                    <td style={{ padding: '12px', borderRight: '1px solid #dee2e6' }}>Support tickets</td>
                    <td style={{ padding: '12px' }}>2 years after resolution</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid #dee2e6' }}>
                    <td style={{ padding: '12px', borderRight: '1px solid #dee2e6' }}>Security logs</td>
                    <td style={{ padding: '12px' }}>90 days (extended for fraud investigations)</td>
                  </tr>
                  <tr>
                    <td style={{ padding: '12px', borderRight: '1px solid #dee2e6' }}>Anonymized analytics</td>
                    <td style={{ padding: '12px' }}>Indefinitely (no personal identification possible)</td>
                  </tr>
                </tbody>
              </table>
              
              <p style={{ marginTop: '15px' }}>
                After retention periods expire, we securely delete or anonymize your data in accordance with GDPR requirements.
              </p>
            </section>

            {/* Section 7 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>7. Your Rights Under GDPR</h2>
              <p>As a data subject in the EU, you have the following rights:</p>
              
              <div style={{ background: '#d1ecf1', padding: '20px', borderRadius: '8px', marginTop: '15px' }}>
                <h3 style={{ color: '#0c5460', marginTop: 0 }}>Right of Access (Art. 15 GDPR)</h3>
                <p style={{ color: '#0c5460' }}>Request a copy of all personal data we hold about you, including processing purposes and recipients.</p>

                <h3 style={{ color: '#0c5460' }}>Right to Rectification (Art. 16 GDPR)</h3>
                <p style={{ color: '#0c5460' }}>Correct inaccurate or incomplete personal data.</p>

                <h3 style={{ color: '#0c5460' }}>Right to Erasure (Art. 17 GDPR - 'Right to be Forgotten')</h3>
                <p style={{ color: '#0c5460' }}>Request deletion of your personal data, subject to legal retention obligations.</p>

                <h3 style={{ color: '#0c5460' }}>Right to Restriction (Art. 18 GDPR)</h3>
                <p style={{ color: '#0c5460' }}>Request limitation of processing while disputes are resolved.</p>

                <h3 style={{ color: '#0c5460' }}>Right to Data Portability (Art. 20 GDPR)</h3>
                <p style={{ color: '#0c5460' }}>Receive your data in a structured, machine-readable format (JSON/CSV) for transfer to another service.</p>

                <h3 style={{ color: '#0c5460' }}>Right to Object (Art. 21 GDPR)</h3>
                <p style={{ color: '#0c5460' }}>Object to processing based on legitimate interests, including profiling and marketing.</p>

                <h3 style={{ color: '#0c5460' }}>Right to Withdraw Consent (Art. 7(3) GDPR)</h3>
                <p style={{ color: '#0c5460' }}>Withdraw consent for marketing, cookies, or broker API access at any time.</p>

                <h3 style={{ color: '#0c5460' }}>Right to Lodge a Complaint (Art. 77 GDPR)</h3>
                <p style={{ color: '#0c5460' }}>File a complaint with your local data protection authority.</p>
              </div>

              <h3 style={{ marginTop: '25px' }}>How to Exercise Your Rights</h3>
              <p>To exercise any rights, email us at <strong>privacy@startrade.app</strong> with:</p>
              <ul>
                <li>Subject: 'GDPR Rights Request'</li>
                <li>Your full name and registered email</li>
                <li>Specific right(s) you wish to exercise</li>
                <li>Proof of identity (to prevent unauthorized access)</li>
              </ul>
              <p>We respond within 30 days. Complex requests may take up to 60 days with notification.</p>
            </section>

            {/* Section 8 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>8. Data Security Measures</h2>
              <p>We implement industry-standard technical and organizational measures to protect your data:</p>
              
              <h3>Technical Safeguards</h3>
              <ul>
                <li>TLS/SSL encryption for all data transmission (HTTPS)</li>
                <li>AES-256 encryption for sensitive data at rest (broker credentials, passwords)</li>
                <li>Secure cloud infrastructure with firewall protection</li>
                <li>Regular security audits and penetration testing</li>
                <li>Intrusion detection and prevention systems</li>
                <li>Automated malware and vulnerability scanning</li>
                <li>Secure API authentication with OAuth 2.0 and JWT tokens</li>
                <li>Rate limiting and DDoS protection</li>
              </ul>

              <h3>Organizational Safeguards</h3>
              <ul>
                <li>Strict access controls - employees access only necessary data</li>
                <li>Multi-factor authentication (MFA) for admin access</li>
                <li>Confidentiality agreements with all staff and contractors</li>
                <li>Regular security training for employees</li>
                <li>Incident response plan for data breaches</li>
                <li>Regular backups with encrypted storage</li>
                <li>Data minimization - we collect only necessary information</li>
                <li>Privacy by design in all new features</li>
              </ul>

              <p style={{ fontStyle: 'italic', marginTop: '15px', color: '#666' }}>
                While we implement robust security, no system is 100% secure. You are responsible for maintaining the confidentiality of your account credentials.
              </p>
            </section>

            {/* Section 9 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>9. Cookies & Tracking Technologies</h2>
              <p>We use cookies to enhance your experience and analyze platform usage:</p>
              
              <div style={{ marginTop: '20px' }}>
                <h3>Essential Cookies (Required)</h3>
                <p><strong>Purpose:</strong> Enable core platform functionality (session management, authentication, security)</p>
                <p><strong>Duration:</strong> Session or up to 1 year</p>
                <p><strong>Consent:</strong> Not required (strictly necessary)</p>

                <h3>Analytics Cookies (Optional)</h3>
                <p><strong>Purpose:</strong> Understand user behavior and improve platform (Google Analytics, Hotjar)</p>
                <p><strong>Duration:</strong> Up to 2 years</p>
                <p><strong>Consent:</strong> Requires consent (opt-in)</p>

                <h3>Marketing Cookies (Optional)</h3>
                <p><strong>Purpose:</strong> Deliver personalized ads and track conversions (Facebook Pixel, Google Ads)</p>
                <p><strong>Duration:</strong> Up to 1 year</p>
                <p><strong>Consent:</strong> Requires consent (opt-in)</p>

                <h3>Preference Cookies (Optional)</h3>
                <p><strong>Purpose:</strong> Remember your settings (language, theme, display options)</p>
                <p><strong>Duration:</strong> Up to 1 year</p>
                <p><strong>Consent:</strong> Implied (improves experience)</p>
              </div>

              <h3 style={{ marginTop: '20px' }}>Managing Cookies</h3>
              <p>You can control cookies via:</p>
              <ul>
                <li>Our cookie consent banner (appears on first visit)</li>
                <li>Your account settings (Preferences → Privacy)</li>
                <li>Your browser settings (clear/block cookies)</li>
              </ul>
              <p>Disabling cookies may affect platform functionality.</p>
            </section>

            {/* Section 10 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>10. International Data Transfers</h2>
              <p>
                Your data is primarily stored in the European Economic Area (EEA). However, some service providers operate in countries outside the EEA, including the USA.
              </p>
              <p>When transferring data outside the EEA, we ensure adequate protection through:</p>
              <ul>
                <li>Standard Contractual Clauses (SCCs) approved by the EU Commission</li>
                <li>Adequacy decisions by the EU Commission (e.g., UK, Switzerland)</li>
                <li>Privacy Shield successor frameworks (for US transfers)</li>
                <li>Additional safeguards as required by GDPR Art. 46</li>
              </ul>
              <p>All third-party providers are contractually obligated to comply with GDPR standards. We regularly review their compliance.</p>
            </section>

            {/* Section 11 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>11. Children's Privacy</h2>
              <div style={{ background: '#f8d7da', padding: '20px', borderRadius: '8px', border: '2px solid #dc3545' }}>
                <p style={{ color: '#721c24', fontWeight: 'bold' }}>
                  StarTrade is NOT intended for individuals under 18 years of age. We do not knowingly collect personal data from minors.
                </p>
                <p style={{ color: '#721c24' }}>If you are under 18, you must NOT:</p>
                <ul style={{ color: '#721c24' }}>
                  <li>Create a StarTrade account</li>
                  <li>Use our trading services</li>
                  <li>Provide any personal information</li>
                </ul>
                <p style={{ color: '#721c24' }}>
                  If we discover that a minor has provided data, we will immediately delete it and terminate the account. Parents/guardians who believe their child has used StarTrade should contact us at privacy@startrade.app.
                </p>
              </div>
            </section>

            {/* Section 12 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>12. Automated Decision-Making & Profiling</h2>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`12.1 Trading Signals: Our AI algorithms analyze market data and generate trading signals automatically. This constitutes automated decision-making under GDPR Art. 22.

12.2 No Significant Decisions: However, these automated processes do NOT make legally significant decisions about you personally. You retain full control - you choose whether to use signals, can enable/disable bots anytime, and set risk parameters.

12.3 Fraud Detection: We use automated profiling to detect suspicious activity, unusual trading patterns, and potential security threats. This is necessary for platform security (legitimate interest).

12.4 Your Rights: You have the right to request human review of automated decisions, express your point of view, and contest the decision. Contact support@startrade.app to exercise these rights.`}
              </p>
            </section>

            {/* Section 13 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>13. Third-Party Links & Integrations</h2>
              <p>
                StarTrade may contain links to external websites (e.g., broker sites, educational resources, payment processors). We are NOT responsible for their privacy practices.
              </p>
              <p>Third-Party Services:</p>
              <ul>
                <li>MT5 brokers: Subject to their own privacy policies</li>
                <li>Payment processors (Stripe): See stripe.com/privacy</li>
                <li>Social media platforms: Subject to their policies</li>
              </ul>
              <p>We encourage you to review privacy policies of any third-party services you use.</p>
            </section>

            {/* Section 14 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>14. Data Breach Notification</h2>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`14.1 Incident Response: We have procedures to detect, respond to, and mitigate data breaches promptly.

14.2 Authority Notification: In case of a breach likely to result in high risk to your rights, we will notify the German data protection authority (BfDI) within 72 hours as required by GDPR Art. 33.

14.3 User Notification: If a breach affects your personal data and poses high risk, we will notify you directly via email within 72 hours, including nature of the breach, data categories affected, likely consequences, measures taken, and recommended actions.

14.4 Your Actions: If notified of a breach, we recommend:
• Change your password immediately
• Enable two-factor authentication
• Monitor your trading accounts for suspicious activity
• Contact your broker if financial data was affected`}
              </p>
            </section>

            {/* Section 15 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>15. Changes to This Privacy Policy</h2>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`15.1 Right to Modify: We may update this Privacy Policy to reflect changes in our practices, legal requirements, or platform features.

15.2 Notification: Material changes will be communicated via:
• Email to your registered address (at least 30 days before changes take effect)
• Prominent banner notification on our platform
• Update of the 'Last Updated' date at the top

15.3 Review: We encourage you to review this policy periodically.

15.4 Continued Use: Your continued use after changes constitutes acceptance. If you disagree, you must cancel your account before changes take effect.`}
              </p>
            </section>

            {/* Section 16 */}
            <section className={styles.PrivacyPolicy__section}>
              <h2>16. Contact & Supervisory Authority</h2>
              
              <div style={{ background: '#d1ecf1', padding: '20px', borderRadius: '8px', marginBottom: '20px' }}>
                <h3 style={{ color: '#0c5460', marginTop: 0 }}>Contact Us</h3>
                <p style={{ color: '#0c5460' }}>For privacy-related questions, requests, or concerns:</p>
                <div style={{ color: '#0c5460' }}>
                  <p><strong>Email:</strong> contact@startrade.app</p>
                </div>
              </div>

              <div style={{ background: '#d4edda', padding: '20px', borderRadius: '8px', marginBottom: '20px' }}>
                <h3 style={{ color: '#155724', marginTop: 0 }}>Supervisory Authority (Federal)</h3>
                <p style={{ color: '#155724' }}>You have the right to lodge a complaint with the German data protection authority:</p>
                <div style={{ color: '#155724' }}>
                  <p><strong>Der Bundesbeauftragte für den Datenschutz und die Informationsfreiheit (BfDI)</strong></p>
                  <p>Graurheindorfer Str. 153, 53117 Bonn, Germany</p>
                  <p><strong>Email:</strong> poststelle@bfdi.bund.de</p>
                  <p><strong>Website:</strong> www.bfdi.bund.de</p>
                  <p><strong>Phone:</strong> +49 (0)228 997799-0</p>
                </div>
              </div>

              <div style={{ background: '#d4edda', padding: '20px', borderRadius: '8px' }}>
                <h3 style={{ color: '#155724', marginTop: 0 }}>State Authority (Baden-Württemberg)</h3>
                <p style={{ color: '#155724' }}>Alternatively, contact your local state authority:</p>
                <div style={{ color: '#155724' }}>
                  <p><strong>Der Landesbeauftragte für den Datenschutz und die Informationsfreiheit Baden-Württemberg</strong></p>
                  <p>Königstrasse 10a, 70173 Stuttgart, Germany</p>
                  <p><strong>Email:</strong> poststelle@lfdi.bwl.de</p>
                  <p><strong>Website:</strong> www.baden-wuerttemberg.datenschutz.de</p>
                </div>
              </div>
            </section>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PrivacyPolicyStarTrade;

