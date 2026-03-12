import styles from './RefundPolicy.module.scss';
import CleanBackground from '../../components/background-gradient/CleanBackground';

const RefundPolicyStarTrade = () => {
  return (
    <div className={styles.RefundPolicyPage}>
      <div className={styles.RefundPolicy}>
        <CleanBackground />
        <div className={styles.RefundPolicy__container}>
          <div className={styles.RefundPolicy__header}>
            <h1>Refund & Cancellation Policy</h1>
            <p className={styles.RefundPolicy__lastUpdated}>Last Updated: November 2025</p>
          </div>
          
          <div className={styles.RefundPolicy__content}>
            {/* Overview */}
            <section className={styles.RefundPolicy__section}>
              <h2>1. Overview & Commitment</h2>
              <p>
                StarTrade is committed to providing high-quality AI trading signals and bot automation services. This Refund Policy explains our terms regarding subscription cancellations, refunds, and your consumer rights under German law.
              </p>
              <p>
                By subscribing to StarTrade, you acknowledge and agree to the terms outlined in this policy.
              </p>
            </section>

            {/* No Refund Policy */}
            <section className={styles.RefundPolicy__section}>
              <h2>2. No Refund Policy for Active Subscriptions</h2>
              <div style={{ background: 'rgba(38, 38, 38, 0.6)', padding: '20px', borderRadius: '8px', border: '1px solid #404040' }}>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>
                  Due to the nature of our digital service and immediate access to AI trading signals, we operate a strict no-refund policy once you have actively used the service.
                </p>
              </div>
              
              <h3 style={{ marginTop: '20px' }}>Refunds are NOT provided for:</h3>
              <ul>
                <li>Trading losses or unprofitable signals (performance is not guaranteed)</li>
                <li>Change of mind after subscribing</li>
                <li>Unused portion of your subscription period</li>
                <li>Dissatisfaction with signal accuracy or trading results</li>
                <li>Partial months of service</li>
                <li>Subscription renewals (if not cancelled in time)</li>
                <li>Free trial conversions to paid subscriptions</li>
              </ul>

              <h3>Why No Refunds?</h3>
              <p>Our service provides immediate access to:</p>
              <ul>
                <li>Real-time AI trading signals</li>
                <li>Automated bot execution capabilities</li>
                <li>Proprietary algorithms and market analysis</li>
                <li>Historical performance data and analytics</li>
              </ul>
              <p>
                Once accessed, these digital services cannot be 'returned'. All signals and data retain value even if individual trades are unsuccessful.
              </p>
            </section>

            {/* Exceptions */}
            <section className={styles.RefundPolicy__section}>
              <h2>3. Exceptions - When Refunds May Be Issued</h2>
              <p>We may issue full or partial refunds at our sole discretion in the following exceptional circumstances:</p>
              
              <div style={{ marginTop: '20px' }}>
                <h3>Technical Service Failure</h3>
                <p><strong>Condition:</strong> Platform is completely inaccessible for more than 72 consecutive hours due to our fault (excluding scheduled maintenance)</p>
                <p><strong>Refund:</strong> Pro-rated refund for downtime exceeding 72 hours</p>

                <h3>Duplicate Billing Error</h3>
                <p><strong>Condition:</strong> You were charged multiple times for the same subscription period due to our billing error</p>
                <p><strong>Refund:</strong> Full refund of duplicate charges</p>

                <h3>Immediate Cancellation</h3>
                <p><strong>Condition:</strong> You cancel within 48 hours of initial subscription AND have not used the service (no signals accessed, no bots activated)</p>
                <p><strong>Refund:</strong> Full refund minus payment processing fees (typically 3%)</p>

                <h3>Unauthorized Charges</h3>
                <p><strong>Condition:</strong> Charges were made after you properly cancelled your subscription, or your account was compromised</p>
                <p><strong>Refund:</strong> Full refund of unauthorized charges (after verification)</p>

                <h3>Service Not as Described</h3>
                <p><strong>Condition:</strong> We materially misrepresented core features (must provide evidence)</p>
                <p><strong>Refund:</strong> Evaluated case-by-case</p>
              </div>

              <p style={{ marginTop: '20px', fontStyle: 'italic', color: '#666' }}>
                Note: All refund requests under these exceptions must be submitted within 30 days of the charge. Requests beyond 30 days will not be considered.
              </p>
            </section>

            {/* EU Consumer Rights */}
            <section className={styles.RefundPolicy__section}>
              <h2>4. EU Consumer Right of Withdrawal (Widerrufsrecht)</h2>
              <div style={{ background: 'rgba(38, 38, 38, 0.6)', padding: '20px', borderRadius: '8px', border: '1px solid #404040' }}>
                <p style={{ color: '#d4d4d4' }}>
                  As a consumer in the European Union, you have a statutory 14-day right of withdrawal under German Civil Code (BGB § 355).
                </p>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>However, this right expires prematurely if:</p>
                <ul style={{ color: '#d4d4d4' }}>
                  <li>You expressly consent to us beginning service delivery during the withdrawal period</li>
                  <li>You acknowledge that you lose your right of withdrawal once service has commenced</li>
                  <li>The service has been fully performed (continuous access to signals and platform)</li>
                </ul>
                <p style={{ color: '#d4d4d4', fontSize: '0.9em', marginTop: '15px' }}>
                  <strong>Legal Reference:</strong> This is in accordance with BGB § 356 Para. 4 - Right of withdrawal does not apply to digital content delivered immediately with consumer's express consent.
                </p>
              </div>

              <h3 style={{ marginTop: '20px' }}>In Practice</h3>
              <p>When you subscribe to StarTrade:</p>
              <ol>
                <li>You are shown our Terms and this Refund Policy</li>
                <li>You must explicitly consent to immediate service access</li>
                <li>You acknowledge withdrawal right expiration</li>
                <li>You gain instant access to signals and platform</li>
                <li>Your 14-day withdrawal right is forfeited</li>
              </ol>
              <p style={{ fontWeight: 'bold' }}>
                If you do NOT access the service within 14 days, you may be eligible for a full refund under EU consumer protection law.
              </p>
            </section>

            {/* Free Trial */}
            <section className={styles.RefundPolicy__section}>
              <h2>5. Free Trial Terms</h2>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`5.1 Trial Period: Free trials (when offered) typically last 7-14 days as specified at signup.

5.2 Payment Required: You must provide payment information to start a trial. You will NOT be charged during the trial.

5.3 Auto-Conversion: Trials automatically convert to paid subscriptions at the end of the trial period UNLESS you cancel before expiration.

5.4 Cancellation: Cancel anytime during the trial via Account Settings > Subscription > Cancel. No charges will apply.

5.5 One Per User: Free trials are limited to ONE per user/email/payment method. Creating multiple accounts to abuse free trials violates our Terms and will result in immediate account termination.

5.6 No Refund After Trial: Once a trial converts to a paid subscription, our standard no-refund policy applies.`}
              </p>
            </section>

            {/* Refund Process */}
            <section className={styles.RefundPolicy__section}>
              <h2>6. How to Request a Refund</h2>
              <p>If you believe you qualify for a refund under Section 3 (Exceptions), follow these steps:</p>
              <ol>
                <li>Email support@startrade.app with subject line: 'Refund Request - [Your Name]'</li>
                <li>Include your registered email address and subscription details</li>
                <li>Clearly state the reason for your refund request and which exception applies</li>
                <li>Provide supporting evidence (screenshots, error messages, timestamps, etc.)</li>
                <li>Include your preferred refund method (original payment method or account credit)</li>
              </ol>

              <h3>Processing Timeline</h3>
              <ul>
                <li>We respond to refund requests within 5-7 business days</li>
                <li>If approved, refunds are processed within 10 business days</li>
                <li>Refunds appear in your account within 5-10 business days depending on your bank/card issuer</li>
                <li>You will receive email confirmation once refund is processed</li>
              </ul>

              <p style={{ fontStyle: 'italic', color: '#666' }}>
                Note: Refund decisions are final and at our sole discretion. Appeals will not be considered.
              </p>
            </section>

            {/* Chargebacks */}
            <section className={styles.RefundPolicy__section}>
              <h2>7. Chargebacks & Disputes</h2>
              <div style={{ background: 'rgba(216, 59, 1, 0.15)', padding: '20px', borderRadius: '8px', border: '2px solid #d83b01' }}>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>
                  ⚠️ Before initiating a chargeback with your bank/card issuer, please contact us at support@startrade.app. Most issues can be resolved amicably.
                </p>
                <p style={{ color: '#d4d4d4', fontWeight: 'bold' }}>Filing an unauthorized or fraudulent chargeback will result in:</p>
                <ul style={{ color: '#d4d4d4' }}>
                  <li>Immediate termination of your StarTrade account</li>
                  <li>Loss of access to all services and data</li>
                  <li>Blacklisting of your email and payment method</li>
                  <li>Potential legal action for fraud</li>
                  <li>Collection efforts for owed amounts plus fees</li>
                </ul>
              </div>

              <p style={{ marginTop: '20px' }}>
                <strong>Legitimate Disputes:</strong> If you have a legitimate dispute (e.g., unauthorized charge, service not received), we will cooperate fully. Provide evidence and we will investigate.
              </p>
              <p>
                <strong>Chargeback Fees:</strong> If you initiate a chargeback and we successfully dispute it, you will be liable for chargeback fees ($25-50 USD) plus any outstanding subscription fees.
              </p>
            </section>

            {/* Cancellation Policy */}
            <section className={styles.RefundPolicy__section}>
              <h2>8. Subscription Cancellation Policy</h2>
              
              <h3>How to Cancel Your Subscription</h3>
              <p>You can cancel your StarTrade subscription at any time through your account:</p>
              <ol>
                <li>Log in to your StarTrade account</li>
                <li>Navigate to Settings → Subscription → Manage</li>
                <li>Click 'Cancel Subscription' button</li>
                <li>Confirm cancellation when prompted</li>
                <li>You will receive email confirmation</li>
              </ol>
              <p>Alternatively, email support@startrade.app with 'Cancellation Request' in the subject line.</p>

              <h3 style={{ marginTop: '25px' }}>Cancellation Effective Date</h3>
              <p style={{ whiteSpace: 'pre-line' }}>
                {`• Access Retained: When you cancel, your subscription remains active until the end of your current billing period. You retain full access to all features until then.

• No Pro-Rated Refunds: You will NOT receive a refund for the unused portion of your billing period. If you cancel mid-month, you still have access until month-end.

• No Auto-Renewal: Your subscription will NOT automatically renew. You will not be charged again.

• Reactivation: You can reactivate your subscription anytime before it expires to continue service without interruption.`}
              </p>

              <h3 style={{ marginTop: '25px' }}>Monthly vs Annual Subscriptions</h3>
              
              <div style={{ marginTop: '15px' }}>
                <h4>Monthly Subscriptions</h4>
                <ul>
                  <li>Billed monthly in advance</li>
                  <li>Cancel anytime - effective at end of current month</li>
                  <li>No refund for current month</li>
                  <li>No cancellation fees</li>
                </ul>

                <h4>Annual Subscriptions</h4>
                <ul>
                  <li>Billed annually in advance (typically with discount)</li>
                  <li>Cancel anytime - effective at end of 12-month period</li>
                  <li>NO REFUND for remaining months</li>
                  <li>Early cancellation forfeits annual discount benefit</li>
                </ul>

                <div style={{ background: 'rgba(38, 38, 38, 0.6)', padding: '15px', borderRadius: '8px', marginTop: '15px' }}>
                  <p style={{ color: '#d4d4d4', margin: 0 }}>
                    <strong>Example:</strong> You subscribe annually on Jan 1 for €600 (instead of €60/month = €720). You cancel on March 1. You retain access until Dec 31 but receive NO refund for the remaining 10 months. This is clearly disclosed at purchase.
                  </p>
                </div>
              </div>

              <h3 style={{ marginTop: '25px' }}>What Happens After Cancellation</h3>
              <p>Once your subscription expires:</p>
              <ul>
                <li>You lose access to AI trading signals</li>
                <li>Automated bots are immediately disabled</li>
                <li>Your account data is retained for 30 days (for potential reactivation)</li>
                <li>After 30 days, account data is permanently deleted (GDPR compliance)</li>
                <li>Historical trading data may be retained anonymized for analytics</li>
                <li>You can reactivate within 30 days to restore full access</li>
                <li>After 30 days, you must create a new account and start fresh</li>
              </ul>
            </section>

            {/* Contact */}
            <section className={styles.RefundPolicy__section}>
              <h2>Contact for Refund/Cancellation Questions</h2>
              <p>If you have questions about refunds or cancellations:</p>
              <div className={styles.RefundPolicy__contact}>
                <p><strong>Email:</strong> support@startrade.app</p>
                <p><strong>Billing:</strong> billing@startrade.app</p>
                <p><strong>Phone:</strong> +49 152 21549784</p>
                <p><strong>Hours:</strong> Monday-Friday, 9:00-18:00 CET</p>
                <p><strong>Response Time:</strong> We aim to respond within 24-48 hours (business days)</p>
              </div>
            </section>
          </div>
        </div>
      </div>
    </div>
  );
};

export default RefundPolicyStarTrade;

