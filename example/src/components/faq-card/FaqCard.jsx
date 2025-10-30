import styles from "./FaqCard.module.scss";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faChevronDown } from "@fortawesome/free-solid-svg-icons";

const FaqCard = ({ question, answer, isActive, onToggle }) => {

    return (
        <div className={`${styles.FaqCard} ${isActive ? styles.active : ''}`}>
            <div className={styles.FaqCard__title} onClick={onToggle}>
                <span>{question}</span>
                <FontAwesomeIcon icon={faChevronDown} className={`${styles.FaqCard__title__icon} ${isActive ? styles.active : ''}`} />
            </div>
            <div className={`${styles.FaqCard__answer} ${isActive ? styles.active : ''}`}>
                <span className={`${styles.FaqCard__answer__text} ${isActive ? styles.active : ''}`}>{answer}</span>
            </div>
        </div>
    );
};

export default FaqCard;