import styles from "./Tos.module.scss";
import CleanBackground from "../../components/background-gradient/CleanBackground";

const TosStarTrade = () => {
  return (
    <div className={styles.TosPage}>
      <div className={styles.Tos}>
        <CleanBackground />
        <div className={styles.Tos__container}>
          <div className={styles.Tos__header}>
            <h1>Terms of Service</h1>
            <p className={styles.Tos__lastUpdated}>Last Updated: November 2025</p>
          </div>
          
          <div className={styles.Tos__content}>
            {/* Section 1 */}
            <section className={styles.Tos__section}>
              <h2>1. Introduction & Acceptance</h2>
              <p>
                These Terms of Service ('Terms') govern your use of the StarTrade AI trading platform and related services ('Service') provided by StarTrade ('we', 'us', 'our'). By creating an account, accessing, or using our Service, you ('User', 'you', 'your') agree to be bound by these Terms.
              </p>
              <p>
                If you do not agree to these Terms, you must not use our Service. These Terms constitute a legally binding agreement under German law.
              </p>
            </section>

            {/* Section 2 */}
            <section className={styles.Tos__section}>
              <h2>2. Service Description</h2>
              <p>StarTrade provides automated trading signal generation and bot automation services for forex and other financial markets. Our services include:</p>
              <ul>
                <li>AI-powered trading signal generation</li>
                <li>Automated trading bot execution via MT5 integration</li>
                <li>Real-time market analysis and predictions</li>
                <li>Risk management tools and position sizing</li>
                <li>Performance tracking and analytics dashboard</li>
                <li>24/7 automated trading execution (where applicable)</li>
              </ul>
              
              <div style={{ background: 'rgba(38, 38, 38, 0.6)', padding: '20px', borderRadius: '8px', marginTop: '20px', border: '1px solid #404040' }}>
                <h3 style={{ color: '#d4d4d4', marginTop: 0 }}>⚠️ Important Clarification</h3>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>
                  StarTrade is a SIGNAL PROVIDER and TRADING BOT AUTOMATION platform. We are NOT:
                </p>
                <ul style={{ color: '#d4d4d4' }}>
                  <li>A licensed broker or financial institution</li>
                  <li>A financial advisor or investment counselor</li>
                  <li>A fund manager or asset management service</li>
                  <li>Regulated by BaFin or any financial authority</li>
                </ul>
                <p style={{ color: '#d4d4d4' }}>
                  We provide technological tools and automated signals. You remain solely responsible for all trading decisions and execution.
                </p>
              </div>
            </section>

            {/* Section 3 */}
            <section className={styles.Tos__section}>
              <h2>3. No Financial Advice Disclaimer</h2>
              <div style={{ background: 'rgba(216, 59, 1, 0.15)', padding: '20px', borderRadius: '8px', border: '2px solid #d83b01' }}>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold', fontSize: '1.1em' }}>
                  ⚠️ IMPORTANT: StarTrade does NOT provide financial, investment, or trading advice.
                </p>
                <p style={{ color: '#d4d4d4' }}>Our Service is strictly limited to:</p>
                <ul style={{ color: '#d4d4d4' }}>
                  <li>Automated signal generation based on AI algorithms</li>
                  <li>Technical analysis and market pattern recognition</li>
                  <li>Bot automation for executing predefined strategies</li>
                </ul>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>WE DO NOT:</p>
                <ul style={{ color: '#d4d4d4' }}>
                  <li>Recommend specific trades or investment decisions</li>
                  <li>Provide personalized financial advice</li>
                  <li>Guarantee profits or trading success</li>
                  <li>Manage your funds or act as your broker</li>
                </ul>
                <p style={{ color: '#d4d4d4' }}>
                  All signals and bot actions are generated algorithmically without human discretion or personalized consultation. You must conduct your own research and due diligence before trading. Consider consulting a licensed financial advisor if needed.
                </p>
              </div>
            </section>

            {/* Section 4 */}
            <section className={styles.Tos__section}>
              <h2>4. Trading Risks & Disclaimers</h2>
              <div style={{ background: 'rgba(216, 59, 1, 0.15)', padding: '20px', borderRadius: '8px', border: '2px solid #d83b01' }}>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold', fontSize: '1.2em' }}>
                  ⚠️ WARNING: Trading forex, CFDs, and leveraged financial instruments carries substantial risk:
                </p>
                <ul style={{ color: '#d4d4d4' }}>
                  <li>You can lose MORE than your initial investment due to leverage</li>
                  <li>Past performance does NOT guarantee future results</li>
                  <li>Markets are volatile and unpredictable</li>
                  <li>Our AI predictions may be incorrect</li>
                  <li>Technical failures can occur causing losses</li>
                  <li>Slippage and execution delays may impact results</li>
                  <li>Your broker's terms and fees apply</li>
                </ul>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>By using StarTrade, you acknowledge that:</p>
                <ul style={{ color: '#d4d4d4' }}>
                  <li>You understand the risks of leveraged trading</li>
                  <li>You have sufficient financial knowledge and experience</li>
                  <li>You can afford to lose your entire trading capital</li>
                  <li>You will not trade with money you cannot afford to lose</li>
                  <li>You accept full responsibility for all trading losses</li>
                </ul>
                <p style={{ color: '#d4d4d4', fontSize: '1.1em', fontWeight: 'bold' }}>
                  If you do not understand these risks, DO NOT use our Service.
                </p>
              </div>
            </section>

            {/* Section 5 */}
            <section className={styles.Tos__section}>
              <h2>5. Eligibility & User Obligations</h2>
              <p>To use StarTrade, you must:</p>
              <ul>
                <li>Be at least 18 years old (or legal age in your jurisdiction)</li>
                <li>Have legal capacity to enter binding contracts</li>
                <li>Comply with all applicable laws in your jurisdiction</li>
                <li>Not be located in a restricted jurisdiction (see Section 6)</li>
                <li>Provide accurate and truthful information</li>
                <li>Maintain the security of your account credentials</li>
                <li>Use the Service only for lawful purposes</li>
                <li>Not attempt to manipulate, hack, or exploit the Service</li>
              </ul>
              
              <h3>Prohibited Activities</h3>
              <p>You may NOT:</p>
              <ul>
                <li>Share your account with others</li>
                <li>Use the Service for money laundering or illegal activities</li>
                <li>Reverse engineer or copy our algorithms</li>
                <li>Resell or redistribute our signals without authorization</li>
                <li>Use automated scripts to overload our servers</li>
                <li>Violate any applicable securities or trading regulations</li>
              </ul>
            </section>

            {/* Section 6 */}
            <section className={styles.Tos__section}>
              <h2>6. Restricted Jurisdictions</h2>
              <p>
                StarTrade services may not be available or legal in all countries. You may NOT use our Service if you are located in or a resident of:
              </p>
              <ul>
                <li>United States of America</li>
                <li>Countries under UN/EU sanctions</li>
                <li>Jurisdictions where forex trading or automated trading is prohibited</li>
                <li>Any jurisdiction where our Service would violate local laws</li>
              </ul>
              <p>
                It is YOUR responsibility to ensure compliance with local laws. We reserve the right to restrict access from any jurisdiction at our discretion.
              </p>
            </section>

            {/* Section 7 */}
            <section className={styles.Tos__section}>
              <h2>7. Subscription & Payment Terms</h2>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`7.1 Pricing: Subscription fees are displayed on our website in Euros (€). Prices are subject to change with 30 days notice.

7.2 Billing: Subscriptions are billed on a recurring basis (weekly, monthly, or yearly) depending on your selected plan. Payment is due immediately upon subscription.

7.3 Auto-Renewal: All subscriptions automatically renew at the end of each billing cycle unless cancelled through the Stripe Customer Portal at least 24 hours before the next renewal date.

7.4 Payment Processing: All payments are processed securely through Stripe. We do not store your payment card details. Your payment provider's terms and conditions apply.

7.5 Subscription Management: You can manage your subscription (cancel, update payment method, view invoices) through the Stripe Customer Portal accessible from your dashboard.

7.6 Cancellation: You may cancel your subscription at any time through the Customer Portal. Upon cancellation, you will retain access until the end of your current billing period. No refunds are provided for partial billing periods.

7.7 Plan Upgrades & Downgrades: 

Upgrades: When you upgrade to a higher-tier plan (e.g., from Professional to Enterprise), your new plan takes effect immediately and you start a fresh billing cycle. Any remaining time from your previous plan is NOT carried over or credited. Your previous subscription will be automatically cancelled immediately to avoid duplicate charges.

Downgrades: When you downgrade to a lower-tier plan (e.g., from Enterprise to Professional), your current plan remains active until its expiration date. The new lower-tier plan will automatically activate when your current plan expires. Your current subscription will be set to cancel at the end of its billing period.

Renewals: When you renew the same plan, additional time is added to your existing subscription period.

7.8 Starter Plan Limitation: The Starter plan is a one-time purchase available only to new users. Once purchased, it cannot be purchased again, and upgrading to a higher tier will make the Starter plan permanently unavailable to you.

7.9 Taxes: All prices exclude VAT and other applicable taxes. You are responsible for any taxes in your jurisdiction.

7.10 Failed Payments: If a recurring payment fails, Stripe will retry the payment. After multiple failed attempts, your subscription will be automatically cancelled and your access suspended.

7.11 Currency: All prices are listed in Euros (€). Currency conversion is handled by your payment provider and their exchange rates apply.`}
              </p>
            </section>

            {/* Section 8 */}
            <section className={styles.Tos__section}>
              <h2>8. Free Trial Terms</h2>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`8.1 We may offer free trial periods at our discretion. Trial terms will be specified at sign-up.

8.2 Payment information is required to start a trial. You will be charged automatically when the trial ends unless you cancel.

8.3 Free trials are limited to ONE per user. We reserve the right to deny trials to prevent abuse.

8.4 All limitations of liability and disclaimers apply equally to free trial users.`}
              </p>
            </section>

            {/* Section 9 */}
            <section className={styles.Tos__section}>
              <h2>9. Cancellation & Refund Policy</h2>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`9.1 Cancellation: You may cancel your subscription at any time from your account settings. Cancellation takes effect at the end of your current billing period.

9.2 No Pro-Rated Refunds: Subscriptions are non-refundable. If you cancel mid-period, you retain access until period end but NO refund is provided.

9.3 Right of Withdrawal (EU Consumers): EU consumers have a 14-day statutory right of withdrawal under German Civil Code (BGB § 355). However, this right expires if you actively use the Service during this period with your express consent (BGB § 356 Para. 4).

9.4 Exceptional Refunds: We may issue discretionary refunds only for:
• Technical failures preventing Service access for >72 consecutive hours
• Duplicate charges or billing errors
• Cancellation within 48 hours of subscription AND no Service usage

9.5 Refund Process: Refund requests must be submitted to support@startrade.app with detailed reasoning. We respond within 5-7 business days.

9.6 Chargebacks: Unauthorized chargebacks will result in immediate account termination and potential legal action.`}
              </p>
            </section>

            {/* Section 10 */}
            <section className={styles.Tos__section}>
              <h2>10. Intellectual Property Rights</h2>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`10.1 Ownership: All content, software, algorithms, trademarks, and materials provided through StarTrade are our exclusive property or licensed to us.

10.2 Limited License: We grant you a limited, non-exclusive, non-transferable license to access and use the Service for personal trading purposes only.

10.3 Restrictions: You may NOT:
• Copy, modify, or create derivative works
• Reverse engineer our AI algorithms
• Remove proprietary notices or labels
• Use our trademark or branding without permission
• Resell or redistribute signals or data

10.4 User Data: You retain ownership of your account data and trading history. By using our Service, you grant us a license to use this data to improve our algorithms (anonymized).`}
              </p>
            </section>

            {/* Section 11 */}
            <section className={styles.Tos__section}>
              <h2>11. Data Protection & Privacy (GDPR Compliance)</h2>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`11.1 We process personal data in accordance with the EU General Data Protection Regulation (GDPR) and German Federal Data Protection Act (BDSG).

11.2 See our Privacy Policy for detailed information on data collection, processing, storage, and your rights.

11.3 By using StarTrade, you consent to our data practices as described in the Privacy Policy.

11.4 Your broker and trading account data is accessed only with your explicit consent and solely for executing trades. We do NOT have direct access to your funds.`}
              </p>
            </section>

            {/* Section 12 */}
            <section className={styles.Tos__section}>
              <h2>12. Limitation of Liability</h2>
              <div style={{ background: 'rgba(38, 38, 38, 0.6)', padding: '20px', borderRadius: '8px', border: '1px solid #404040' }}>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>
                  12.1 Service Provided 'AS IS': StarTrade is provided 'as is' without warranties of any kind, express or implied. We do NOT guarantee:
                </p>
                <ul style={{ color: '#d4d4d4' }}>
                  <li>Profit or trading success</li>
                  <li>Accuracy of signals or predictions</li>
                  <li>Uninterrupted or error-free service</li>
                  <li>Compatibility with all brokers or platforms</li>
                </ul>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>
                  12.2 Maximum Liability: Our total liability to you for any claims arising from use of StarTrade is strictly limited to the fees you paid in the 3 months preceding the claim.
                </p>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>12.3 Excluded Damages: We are NOT liable for:</p>
                <ul style={{ color: '#d4d4d4' }}>
                  <li>Trading losses or lost profits</li>
                  <li>Indirect, consequential, or punitive damages</li>
                  <li>Data loss or corruption</li>
                  <li>Third-party actions (brokers, exchanges, etc.)</li>
                  <li>Force majeure events</li>
                </ul>
                <p style={{ color: '#d4d4d4' }}>
                  12.4 Statutory Exceptions: Nothing in these Terms excludes liability for death, personal injury caused by our negligence, fraud, or liability that cannot be excluded under German law.
                </p>
              </div>
            </section>

            {/* Section 13 */}
            <section className={styles.Tos__section}>
              <h2>13. Indemnification</h2>
              <p>
                You agree to indemnify, defend, and hold harmless StarTrade, its officers, employees, and affiliates from any claims, damages, losses, or expenses (including legal fees) arising from:
              </p>
              <ul>
                <li>Your use or misuse of the Service</li>
                <li>Your trading activities and losses</li>
                <li>Violation of these Terms</li>
                <li>Violation of any applicable laws or regulations</li>
                <li>Infringement of third-party rights</li>
                <li>Unauthorized access using your account credentials</li>
              </ul>
              <p>This indemnification survives termination of your account.</p>
            </section>

            {/* Section 14 */}
            <section className={styles.Tos__section}>
              <h2>14. Termination & Suspension</h2>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`14.1 Termination by You: You may terminate your account at any time by cancelling your subscription. No refunds are provided.

14.2 Termination by Us: We may suspend or terminate your access immediately without notice if:
• You breach these Terms
• You engage in fraudulent or illegal activity
• Your payment fails or is reversed
• Required by law or regulatory authorities
• We cease operations

14.3 Effect of Termination:
• All licenses granted to you terminate immediately
• You must cease all use of the Service
• We may delete your account data after 30 days
• Sections 3, 4, 12, 13, 16, and 17 survive termination

14.4 No Liability: We are not liable for any damages resulting from termination or suspension of your account.`}
              </p>
            </section>

            {/* Section 15 */}
            <section className={styles.Tos__section}>
              <h2>15. Force Majeure</h2>
              <p>
                We are not liable for failure or delay in performance caused by circumstances beyond our reasonable control, including natural disasters, wars, government actions, internet failures, cyber attacks, broker outages, or acts of God. During force majeure events, our obligations are suspended.
              </p>
            </section>

            {/* Section 16 */}
            <section className={styles.Tos__section}>
              <h2>16. Governing Law & Jurisdiction</h2>
              <div style={{ background: 'rgba(38, 38, 38, 0.6)', padding: '20px', borderRadius: '8px', border: '1px solid #404040' }}>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>
                  16.1 Applicable Law: These Terms are governed by and construed in accordance with the laws of the Federal Republic of Germany, excluding conflict of law principles.
                </p>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>
                  16.2 Jurisdiction: Any disputes arising from these Terms or your use of StarTrade shall be subject to the exclusive jurisdiction of the courts in Ludwigsburg, Germany.
                </p>
                <p style={{ color: '#d4d4d4' }}>
                  16.3 Consumer Rights: If you are a consumer under EU law, you retain any mandatory consumer protection rights in your country of residence.
                </p>
                <p style={{ color: '#d4d4d4' }}>
                  16.4 Language: These Terms are provided in English. If translated, the English version prevails in case of conflict.
                </p>
              </div>
            </section>

            {/* Section 17 */}
            <section className={styles.Tos__section}>
              <h2>17. Dispute Resolution</h2>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`17.1 Informal Resolution: Before filing any legal claim, you agree to contact us at support@startrade.app to attempt informal resolution.

17.2 EU Online Dispute Resolution: The European Commission provides an online dispute resolution platform at https://ec.europa.eu/consumers/odr. We are not obligated to participate in alternative dispute resolution proceedings.

17.3 Class Action Waiver: You agree to resolve disputes individually. You waive any right to participate in class actions (to the extent permitted by law).`}
              </p>
            </section>

            {/* Section 18 */}
            <section className={styles.Tos__section}>
              <h2>18. Modifications to Terms</h2>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`18.1 Right to Modify: We reserve the right to modify these Terms at any time. Changes will be effective immediately upon posting on our website.

18.2 Notification: Material changes will be communicated via email and/or prominent notice on our platform.

18.3 Continued Use: Your continued use of StarTrade after changes constitutes acceptance of the modified Terms.

18.4 Rejection: If you do not agree to modified Terms, you must cancel your subscription and stop using the Service.`}
              </p>
            </section>

            {/* Section 19 */}
            <section className={styles.Tos__section}>
              <h2>19. Miscellaneous Provisions</h2>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`19.1 Entire Agreement: These Terms, together with our Privacy Policy and Refund Policy, constitute the entire agreement between you and StarTrade.

19.2 Severability: If any provision is found invalid or unenforceable, the remaining provisions remain in full effect.

19.3 No Waiver: Our failure to enforce any right or provision does not constitute a waiver of that right.

19.4 Assignment: You may not assign or transfer these Terms. We may assign these Terms without restriction.

19.5 Contact: All legal notices must be sent in writing to: legal@startrade.app`}
              </p>
            </section>

            {/* Section 20 - Contact */}
            <section className={styles.Tos__section}>
              <h2>20. Contact Information</h2>
              <p>For questions, concerns, or notices regarding these Terms:</p>
              <div className={styles.Tos__contact}>
                <p><strong>StarTrade</strong></p>
                <p>Kastanienallee 17</p>
                <p>71638 Ludwigsburg, Germany</p>
                <p><strong>Email:</strong> support@startrade.app</p>
                <p><strong>Legal:</strong> legal@startrade.app</p>
                <p><strong>Phone:</strong> +49 152 21549784</p>
              </div>
            </section>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TosStarTrade;

