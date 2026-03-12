import styles from "./PriceCard.module.scss";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faCheck } from "@fortawesome/free-solid-svg-icons";
import Button from "../button/Button";
import { useParams } from "react-router-dom";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";

const PriceCard = ({ title, price, priceType, description, bullets, projectType, budgetRange }) => {
    const { t, i18n } = useTranslation();
    const { lang } = useParams();
    const currentLang = lang || i18n.language || 'en';
    const navigate = useNavigate();
    
    const handleGetStarted = () => {
        const params = new URLSearchParams();
        if (projectType) params.append('projectType', projectType);
        if (budgetRange) params.append('budgetRange', budgetRange);
        navigate(`/${currentLang}/quote?${params.toString()}`);
    };
    
    return (
        <div className={styles.PriceCard}>
            <div className={styles.PriceCard__background}>
                <div className={styles.PriceCard__title}>
                    <span>{title}</span>
                </div>
                <div className={styles.PriceCard__price}>
                    <span>{price}</span>
                    <span>{priceType}</span>
                </div>
                <div className={styles.PriceCard__description}>
                    <span>{description}</span>
                </div>
                <div className={styles.PriceCard__bullets}>
                    <ul className={styles.PriceCard__bullets__list}>
                        <li className={styles.PriceCard__bullets__list__item}>
                            <FontAwesomeIcon icon={faCheck} className={styles.PriceCard__bullets__icon} />
                            <span>{bullets[0]}</span>
                        </li>
                        <li className={styles.PriceCard__bullets__list__item}>
                            <FontAwesomeIcon icon={faCheck} className={styles.PriceCard__bullets__icon} />
                            <span>{bullets[1]}</span>
                        </li >
                        <li className={styles.PriceCard__bullets__list__item}>
                            <FontAwesomeIcon icon={faCheck} className={styles.PriceCard__bullets__icon} />
                            <span>{bullets[2]}</span>
                        </li >
                        <li className={styles.PriceCard__bullets__list__item}>
                            <FontAwesomeIcon icon={faCheck} className={styles.PriceCard__bullets__icon} />
                            <span>{bullets[3]}</span>
                        </li>
                        <li className={styles.PriceCard__bullets__list__item}>
                            <FontAwesomeIcon icon={faCheck} className={styles.PriceCard__bullets__icon} />
                            <span>{bullets[4]}</span>
                        </li>
                        <li className={styles.PriceCard__bullets__list__item}>
                            <FontAwesomeIcon icon={faCheck} className={styles.PriceCard__bullets__icon} />
                            <span>{bullets[5]}</span>
                        </li>
                        <li className={styles.PriceCard__bullets__list__item}>
                            <FontAwesomeIcon icon={faCheck} className={styles.PriceCard__bullets__icon} />
                            <span>{bullets[6]}</span>
                        </li>
                    </ul>
                </div>
                <Button variant="secondary" label={t('priceCard.cta')} onClick={handleGetStarted} />
            </div>
        </div>
    );
};

export default PriceCard;