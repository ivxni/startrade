import styles from "./Card.module.scss";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faCircleCheck } from "@fortawesome/free-regular-svg-icons";
import { BackgroundGradient } from "../background-gradient/BackgroundGradient";

const Card = ({ icon, title, description, bullets }) => {
    return (
        <BackgroundGradient animate={true}>
            <div className={styles.Card}>
                <div className={styles.Card__background}>
                    <div className={styles.Card__icon__container}>
                        <FontAwesomeIcon icon={icon} className={styles.Card__icon} />
                    </div>
                    <div className={styles.Card__title}>
                        <span>{title}</span>
                    </div>
                    <div className={styles.Card__description}>
                        <span>{description}</span>
                    </div>
                    <div className={styles.Card__bullets}>
                        <ul>
                            <li>
                                <FontAwesomeIcon icon={faCircleCheck} className={styles.Card__bullets__icon} />
                                <span>{bullets[0]}</span>
                            </li>
                            <li>
                                <FontAwesomeIcon icon={faCircleCheck} className={styles.Card__bullets__icon} />
                                <span>{bullets[1]}</span>
                            </li>
                            <li>
                                <FontAwesomeIcon icon={faCircleCheck} className={styles.Card__bullets__icon} />
                                <span>{bullets[2]}</span>
                            </li>
                        </ul>
                    </div>
                </div>
            </div>
        </BackgroundGradient>
    );
};

export default Card;