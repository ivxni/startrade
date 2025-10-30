import styles from "./TestimonialCard.module.scss";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faStar } from "@fortawesome/free-solid-svg-icons";
import ndaLogo from "../../assets/clients/shield-solid-full.svg";

const TestimonialCard = ({ image, name, company, role, nda, testimonial, ratingReason }) => {
    return (
        <div className={styles.TestimonialCard}>
            <div className={styles.TestimonialCard__header}>
                {!nda && (
                    <div className={styles.TestimonialCard__header__image}>
                        <img src={image} alt={name} loading="lazy" />
                    </div>
                )}
                {nda && (
                    <div className={styles.TestimonialCard__header__image_nda}>
                        <img src={ndaLogo} alt="NDA" loading="lazy" />
                    </div>
                )}
                <div className={styles.TestimonialCard__header__info}>
                    <span>{company}</span>
                    <span>{role}</span>
                </div>
                {nda && (
                    <div className={styles.TestimonialCard__header__nda}>
                        <span>NDA</span>
                    </div>
                )}
            </div>
            <div className={styles.TestimonialCard__body}>
                <span>{testimonial}</span>
            </div>
            <div className={styles.TestimonialCard__footer}>
                <div className={styles.TestimonialCard__footer__rating}>
                    <FontAwesomeIcon icon={faStar} className={styles.TestimonialCard__footer__icon} />
                    <FontAwesomeIcon icon={faStar} className={styles.TestimonialCard__footer__icon} />
                    <FontAwesomeIcon icon={faStar} className={styles.TestimonialCard__footer__icon} />
                    <FontAwesomeIcon icon={faStar} className={styles.TestimonialCard__footer__icon} />
                    <FontAwesomeIcon icon={faStar} className={styles.TestimonialCard__footer__icon} />
                </div>
                <span>{ratingReason}</span>
            </div>
        </div>
    );
};

export default TestimonialCard;