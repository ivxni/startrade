import styles from "./Accordion.module.scss";

const Accordion = ({ number, title, description, color, isActive, onClick }) => {
    return (
        <li 
            className={`${styles.Accordion} ${isActive ? styles.active : ''}`}
            onClick={onClick}
        >
            <div style={{ backgroundColor: color }} className={styles.Accordion__number}>
                <span>{number}</span>
            </div>
            <div className={styles.Accordion__content}>
                <span className={styles.Accordion__content__title}>{title}</span>
                <p className={styles.Accordion__content__description}>
                    {description}
                </p>
            </div>
        </li>
    );
};

export default Accordion;