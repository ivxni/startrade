import { motion } from "framer-motion";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import {
  faDownload,
  faBook,
  faPlay,
  faGear,
  faCheckCircle,
  faLightbulb,
  faExternalLink,
  faRobot,
  faChartLine,
  faKey,
  faCircleCheck
} from "@fortawesome/free-solid-svg-icons";
import styles from "./Documentation.module.scss";
import CleanBackground from "../../components/CleanBackground/CleanBackground";
import SEO from "../../components/seo/SEO";

const Documentation = () => {
  const sections = [
    {
      id: "requirements",
      title: "Requirements",
      icon: faCheckCircle,
      content: [
        {
          title: "System Requirements",
          items: [
            "Windows 10/11 (64-bit)",
            "4GB RAM minimum (8GB recommended)",
            "Stable internet connection",
            "MetaTrader 5 platform"
          ]
        },
        {
          title: "What You'll Need",
          items: [
            "Active StarTrade license key",
            "MT5 account (Demo or Live)",
            "Basic understanding of forex trading"
          ]
        }
      ]
    },
    {
      id: "mt5-setup",
      title: "MetaTrader 5 Setup",
      icon: faDownload,
      steps: [
        {
          title: "1. Download MetaTrader 5",
          description: "Download and install the official MetaTrader 5 platform from MetaQuotes.",
          action: {
            text: "Download MT5",
            url: "https://www.metatrader5.com/en/download"
          }
        },
        {
          title: "2. Create or Login to Account",
          description: "Open MT5 and either create a new demo account or login with your existing broker account credentials."
        },
        {
          title: "3. Enable Auto-Trading",
          description: "This is crucial for StarTrade AI to work:",
          substeps: [
            "Open MT5 and go to Tools → Options",
            "Select the 'Expert Advisors' tab",
            "Check 'Allow automated trading'",
            "Check 'Allow DLL imports'",
            "Click OK to save"
          ]
        }
      ]
    },
    {
      id: "startrade-setup",
      title: "StarTrade AI Installation",
      icon: faRobot,
      steps: [
        {
          title: "1. Download StarTrade AI",
          description: "Download the latest version of StarTrade AI from your dashboard.",
          highlight: "Make sure MetaTrader 5 is closed before installing!"
        },
        {
          title: "2. Install the Software",
          description: "Run the installer and follow the setup wizard. The software will automatically detect your MT5 installation."
        },
        {
          title: "3. Activate Your License",
          description: "Launch StarTrade AI and enter your license key when prompted. You can find your license key in the dashboard."
        }
      ]
    },
    {
      id: "configuration",
      title: "Configuration & Connection",
      icon: faGear,
      steps: [
        {
          title: "1. Connect MT5 Account",
          description: "In StarTrade AI:",
          substeps: [
            "Click on 'Settings' or 'Account Connection'",
            "Enter your MT5 account number",
            "Enter your MT5 account password",
            "Select your broker server from the dropdown",
            "Click 'Connect' to establish connection"
          ]
        },
        {
          title: "2. Configure Trading Pairs",
          description: "Select which currency pairs you want to trade based on your license:",
          substeps: [
            "Starter: EUR/USD, GBP/USD, USD/JPY (3 pairs)",
            "Professional: All 7 major pairs available",
            "Enterprise: All pairs + custom strategies"
          ]
        },
        {
          title: "3. Set Risk Management",
          description: "Configure your risk parameters:",
          substeps: [
            "Set maximum trade size (lot size)",
            "Define stop-loss distance",
            "Set maximum daily loss limit",
            "Configure position sizing strategy"
          ],
          highlight: "Professional & Enterprise plans allow custom risk settings. Starter uses default settings."
        }
      ]
    },
    {
      id: "trading",
      title: "Start Auto-Trading",
      icon: faPlay,
      steps: [
        {
          title: "1. Verify Connection",
          description: "Make sure StarTrade AI shows 'Connected' status and MT5 is running with auto-trading enabled (green 'AutoTrading' button in MT5)."
        },
        {
          title: "2. Start Trading Bot",
          description: "Click the 'Start Trading' button in StarTrade AI. The bot will begin analyzing markets and executing trades automatically."
        },
        {
          title: "3. Monitor Performance",
          description: "Use the dashboard to:",
          substeps: [
            "View active trades in real-time",
            "Check performance metrics",
            "Monitor profit/loss",
            "Review trade history",
            "Analyze AI predictions"
          ]
        }
      ]
    },
    {
      id: "tips",
      title: "Best Practices & Tips",
      icon: faLightbulb,
      tips: [
        {
          title: "Start with Demo Account",
          description: "Test the bot with a demo account first to understand its behavior before going live."
        },
        {
          title: "Keep MT5 Running",
          description: "StarTrade AI requires MT5 to be open and connected to execute trades."
        },
        {
          title: "Stable Internet",
          description: "Ensure your computer has a stable internet connection to avoid missed opportunities."
        },
        {
          title: "Monitor Regularly",
          description: "Check the dashboard regularly to review performance and adjust settings if needed."
        },
        {
          title: "Use Stop-Loss",
          description: "Always keep stop-loss settings enabled to protect your capital."
        },
        {
          title: "Start Conservative",
          description: "Begin with smaller lot sizes and conservative risk settings until you're comfortable."
        }
      ]
    }
  ];

  return (
    <div className={styles.docsPage}>
      <CleanBackground />
      <SEO
        title="Documentation - StarTrade AI"
        description="Complete guide to setting up and using StarTrade AI with MetaTrader 5. Learn how to install, configure, and start automated forex trading."
        keywords="startrade documentation, mt5 setup, forex bot guide, automated trading setup"
      />

      <div className={styles.docsContainer}>
        {/* Header */}
        <motion.div
          className={styles.docsHeader}
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
        >
          <div className={styles.headerIcon}>
            <FontAwesomeIcon icon={faBook} />
          </div>
          <h1>Documentation</h1>
          <p>Everything you need to know to get started with StarTrade AI</p>
        </motion.div>

        {/* Table of Contents */}
        <motion.nav
          className={styles.tableOfContents}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <h3>Quick Navigation</h3>
          <div className={styles.tocGrid}>
            {sections.map((section) => (
              <a key={section.id} href={`#${section.id}`} className={styles.tocItem}>
                <FontAwesomeIcon icon={section.icon} />
                <span>{section.title}</span>
              </a>
            ))}
          </div>
        </motion.nav>

        {/* Content Sections */}
        <div className={styles.docsContent}>
          {sections.map((section, index) => (
            <motion.section
              key={section.id}
              id={section.id}
              className={styles.docsSection}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.15 + index * 0.05 }}
            >
              <div className={styles.sectionHeader}>
                <FontAwesomeIcon icon={section.icon} />
                <h2>{section.title}</h2>
              </div>

              {/* Requirements Section */}
              {section.content && (
                <div className={styles.requirementsGrid}>
                  {section.content.map((item, idx) => (
                    <div key={idx} className={styles.requirementCard}>
                      <h4>{item.title}</h4>
                      <ul>
                        {item.items.map((req, i) => (
                          <li key={i}>
                            <FontAwesomeIcon icon={faCircleCheck} />
                            <span>{req}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              )}

              {/* Steps Section */}
              {section.steps && (
                <div className={styles.stepsContainer}>
                  {section.steps.map((step, idx) => (
                    <div key={idx} className={styles.step}>
                      <h3>{step.title}</h3>
                      <p>{step.description}</p>
                      
                      {step.substeps && (
                        <ul className={styles.substeps}>
                          {step.substeps.map((substep, i) => (
                            <li key={i}>{substep}</li>
                          ))}
                        </ul>
                      )}
                      
                      {step.highlight && (
                        <div className={styles.highlight}>
                          <FontAwesomeIcon icon={faLightbulb} />
                          <span>{step.highlight}</span>
                        </div>
                      )}
                      
                      {step.action && (
                        <a
                          href={step.action.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className={styles.actionButton}
                        >
                          <FontAwesomeIcon icon={faExternalLink} />
                          {step.action.text}
                        </a>
                      )}
                    </div>
                  ))}
                </div>
              )}

              {/* Tips Section */}
              {section.tips && (
                <div className={styles.tipsGrid}>
                  {section.tips.map((tip, idx) => (
                    <div key={idx} className={styles.tipCard}>
                      <h4>{tip.title}</h4>
                      <p>{tip.description}</p>
                    </div>
                  ))}
                </div>
              )}
            </motion.section>
          ))}
        </div>

        {/* Support Section */}
        <motion.div
          className={styles.supportSection}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
        >
          <h3>Need Help?</h3>
          <p>
            If you have any questions or need assistance, our support team is here to help.
          </p>
          <a href="mailto:support@startrade.app" className={styles.supportButton}>
            Contact Support
          </a>
        </motion.div>
      </div>
    </div>
  );
};

export default Documentation;

