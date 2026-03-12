import styles from "./AccordionCard.module.scss";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faCheck } from "@fortawesome/free-solid-svg-icons";

const AccordionCard = ({ icon, title, description, bullets, color }) => {
    return (
        <div className={styles.AccordionCard}>
            <div className={styles.AccordionCard__background}>
                <div style={{ backgroundColor: color }} className={styles.AccordionCard__icon__container}>
                    <FontAwesomeIcon icon={icon} className={styles.AccordionCard__icon} />
                </div>
                <div className={styles.AccordionCard__title}>
                    <span>{title}</span>
                </div>
                <div className={styles.AccordionCard__description}>
                    <span>{description}</span>
                </div>
                <div className={styles.AccordionCard__bullets}>
                    <ul>
                        <div className={styles.AccordionCard__bullets__phase}>
                            <span>What happens in this phase?</span>
                        </div>
                        <li>
                            <FontAwesomeIcon icon={faCheck} className={styles.AccordionCard__bullets__icon} />
                            <span>{bullets[0]}</span>
                        </li>
                        <li>
                            <FontAwesomeIcon icon={faCheck} className={styles.AccordionCard__bullets__icon} />
                            <span>{bullets[1]}</span>
                        </li>
                        <li>
                            <FontAwesomeIcon icon={faCheck} className={styles.AccordionCard__bullets__icon} />
                            <span>{bullets[2]}</span>
                        </li>
                        <li>
                            <FontAwesomeIcon icon={faCheck} className={styles.AccordionCard__bullets__icon} />
                            <span>{bullets[3]}</span>
                        </li>
                        <li>
                            <FontAwesomeIcon icon={faCheck} className={styles.AccordionCard__bullets__icon} />
                            <span>{bullets[4]}</span>
                        </li>
                    </ul>
                </div>
            </div>
        </div>

    );
};

export default AccordionCard;